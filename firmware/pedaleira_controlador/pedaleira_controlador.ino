// =====================================================================
//  Pedaleira MIDI ESP32 -> M-Vave Blackbox (BLE-MIDI) + Computador (USB)
//
//  SW1..SW4 (baixo) : presets 1..4 do banco atual
//  SW5..SW8 (cima)  : FX | MOD | DELAY | REVERB
//
//  SAÍDAS MIDI (as duas funcionam ao mesmo tempo no modo Blackbox):
//    Bluetooth -> Blackbox : PC 0..79 | blocos CC 0/2/3/4 em pulso (127+0)
//    USB       -> PC       : PC 0..79 | blocos CC 80/81/82/83 (127 liga / 0 desliga)
//    No PC a USB aparece como porta serial: use uma ponte serial->MIDI
//    (Linux: ttymidi | Windows/Mac: Hairless MIDI<->Serial) a 115200 baud.
//
//  Combinações (apertar os dois juntos):
//    SW1 + SW5 : página de bancos 1–8   (cada pedal SW1..SW8 escolhe um banco)
//    SW2 + SW6 : página de bancos 9–16
//    SW3 + SW7 : página de bancos 17–20 (SW1..SW4)
//    SW4 + SW8 : pula 5 bancos (1 -> 6 -> 11 -> 16 -> 1)
//  Escolhido o banco, SW1..SW4 piscam na cor dele: pise no preset para carregar.
//  O som só muda ao pisar no preset. Sem ação por 5 s, tudo é cancelado.
//
//  Segurar o preset ATIVO por 3 s : salva o estado dos LEDs dos blocos
//  Toque curto no preset ATIVO    : recarrega o preset na Blackbox
//
//  MODOS AO LIGAR:
//    normal            : modo Blackbox (Bluetooth + USB)
//    segurando o SW4   : MODO PC (Bluetooth desligado, só USB; presets salvos à parte)
//    segurando o SW1   : MODO UPDATE (atualização sem fio)
//
//  PROGRAMA "Pedaleira MIDI" (Windows/Linux/Mac): ponte MIDI + editor.
//    Nomes dos presets, cores, brilho, CCs e blocos são configurados por ele
//    (mensagens SysEx na USB, ver docs/PROTOCOLO.md) e gravados na pedaleira.
//
//  ATUALIZAÇÃO SEM FIO: ligue a pedaleira SEGURANDO o SW1.
//    Rede Wi-Fi "Pedaleira-Update" (senha 12345678) -> abra 192.168.4.1
//    e envie o .bin (Arduino IDE: Sketch > Exportar binário compilado).
//  PARTIÇÃO: Ferramentas > Partition Scheme > "Minimal SPIFFS (1.9MB APP with OTA)"
// =====================================================================

#include <Arduino.h>
#include <Wire.h>
#include <U8g2lib.h>
#include <Adafruit_NeoPixel.h>
#include <BLEDevice.h>
#include <BLEUtils.h>
#include <BLEScan.h>
#include <BLEAdvertisedDevice.h>
#include <Preferences.h>
#include <WiFi.h>
#include <WebServer.h>
#include <Update.h>

#define FW_VERSAO_MAIOR 1
#define FW_VERSAO_MENOR 0
#define PROTO_VERSAO    1

// ==================== DEPURAÇÃO ====================
// 0 = Serial envia MIDI cru (115200) | 1 = Serial envia texto de debug
#define DEBUG_SERIAL 0
#if DEBUG_SERIAL
  #define DBG(...) Serial.printf(__VA_ARGS__)
#else
  #define DBG(...)
#endif

// 1 = conecta só em dispositivos com "blackbox"/"m-vave"/"mvave" no nome
#define FILTRO_SO_BLACKBOX 1

// ==================== HARDWARE ====================
U8G2_SSD1306_128X64_NONAME_F_HW_I2C u8g2(U8G2_R0, U8X8_PIN_NONE);

#define LED_PIN    4
#define NUM_LEDS   8
#define LED_BRILHO 60          // padrão de fábrica; o programa pode mudar (salvo na memória)
Adafruit_NeoPixel strip(NUM_LEDS, LED_PIN, NEO_GRB + NEO_KHZ800);

const int btnPins[8] = {13, 14, 27, 26, 25, 33, 32, 18};
const int ledMap[8]  = {7, 6, 5, 4, 0, 1, 2, 3};

// ==================== MIDI / BLACKBOX ====================
#define MIDI_CHANNEL 1

// Mapa real da Blackbox v23: CC0=FX CC1=AMP CC2=MOD CC3=DELAY CC4=REVERB CC5=CAB
// (CC 20 derruba o BLE da Blackbox — não usar)
const char*   stompNames[4] = {"FX", "MOD", "DELAY", "REVERB"};
const char    stompLetra[4] = {'F', 'M', 'D', 'R'};
uint8_t stompCC[4]          = {0, 2, 3, 4};      // Bluetooth/Blackbox (configurável)

// Blackbox: alterna o bloco ao receber o valor 0; então cada toque envia 127 + 0.
#define CC_MODO_PULSO 1

// USB/computador: CCs de uso livre (evita o CC 0, que DAWs tratam como Bank Select).
// Formato padrão: 127 = liga, 0 = desliga (funciona com MIDI Learn de plugins/DAWs).
uint8_t stompCC_USB[4]      = {80, 81, 82, 83};  // USB/computador (configurável)

// ==================== BANCOS ====================
#define NUM_PRESETS_BLACKBOX  80      // 40 de fábrica + 40 do usuário
#define PRESETS_POR_BANCO     4
#define NUM_BANCOS            (NUM_PRESETS_BLACKBOX / PRESETS_POR_BANCO)   // 20

#define JANELA_COMBO_MS   100   // padrão: tempo para "juntar" dois botões numa combinação
#define TIMEOUT_BANCO_MS  5000  // modo página/banco em espera é cancelado após esse tempo
#define SALTO_BANCOS      5     // SW4+SW8 pula esta quantidade de bancos
#define BANCOS_POR_PAGINA 8
#define TEMPO_SALVAR_MS   3000  // segurar o preset ativo para salvar os LEDs
#define SINCRONIZAR_AO_CONECTAR 1

// Índices dos botões (0 = SW1 ... 7 = SW8)
enum { SW1, SW2, SW3, SW4, SW5, SW6, SW7, SW8 };

// Combinações: parceiro de cada botão (pares verticais SW1+SW5 ... SW4+SW8)
const int parceiro[8] = { SW5, SW6, SW7, SW8, SW1, SW2, SW3, SW4 };

// Cor de cada banco (repete a cada 8 bancos; o OLED sempre mostra o número)
// Verde fica de fora porque é a cor dos blocos de efeito.
uint8_t paletaBancos[8][3] = {     // configurável pelo programa
  {  0, 140, 255},   // 1  ciano
  {255, 170,   0},   // 2  amarelo
  {150,   0, 255},   // 3  roxo
  {255,  60,   0},   // 4  laranja
  {255,   0, 120},   // 5  rosa
  {  0,   0, 255},   // 6  azul
  {255,   0,   0},   // 7  vermelho
  {255, 140,  60},   // 8  branco quente
};
const uint32_t COR_BLOCO = Adafruit_NeoPixel::Color(0, 255, 50);

// Estado inicial dos blocos dos 4 primeiros presets (só usado se a memória estiver vazia)
const bool stompPadrao[4][4] = {{false, false, false, true },
                                {false, false, false, true },
                                {false, false, true,  true },
                                {false, true,  true,  true }};

Preferences memoria;

// Configurações editáveis pelo programa (carregadas da memória no boot)
uint8_t  cfgBrilho = LED_BRILHO;
uint16_t cfgJanelaCombo = JANELA_COMBO_MS;

// Nomes dos presets: [conjunto 0=Blackbox 1=PC][preset][16 letras + fim]
#define NOME_MAX 16
char nomes[2][NUM_PRESETS_BLACKBOX][NOME_MAX + 1];
bool nomesSujos[2] = {false, false};
unsigned long ultimaEdicaoNomes = 0;

// ==================== ATUALIZAÇÃO SEM FIO (OTA) ====================
#define OTA_SSID  "Pedaleira-Update"
#define OTA_SENHA "12345678"          // mínimo 8 caracteres (exigência do Wi-Fi)
WebServer servidor(80);
bool   modoUpdate = false;
bool   modoPC     = false;   // ligou segurando o SW4: só USB, sem Bluetooth
size_t otaTamanho = 0, otaRecebido = 0;

// ==================== BLE-MIDI ====================
static BLEUUID MIDI_SERVICE_UUID("03B80E5A-EDE8-4B33-A751-6CE34EC4C700");
static BLEUUID MIDI_CHAR_UUID("7772E5DB-3868-4112-A1A9-F2669D106BF3");

BLEAdvertisedDevice* blackboxDevice = nullptr;
BLEClient* pClient = nullptr;
BLERemoteCharacteristic* volatile pMidiCharacteristic = nullptr;
volatile bool doConnect    = false;
volatile bool bleConectado = false;

// ==================== ESTADO ====================
int  bancoAtual    = 0;      // 0..NUM_BANCOS-1
int  slotAtual     = 0;      // 0..3 (qual dos 4 presets do banco)
// Modos da navegação de bancos
enum Modo { MODO_NORMAL, MODO_PAGINA, MODO_ESPERA };
Modo modo = MODO_NORMAL;
int  paginaAtual   = 0;      // 0 = bancos 1-8, 1 = 9-16, 2 = 17-20
int  bancoPendente = -1;     // banco escolhido, aguardando o preset
unsigned long inicioModo = 0;

bool stompState[4] = {false, false, false, false};

bool lastBtnState[8] = {HIGH, HIGH, HIGH, HIGH, HIGH, HIGH, HIGH, HIGH};
bool stableState[8]  = {HIGH, HIGH, HIGH, HIGH, HIGH, HIGH, HIGH, HIGH};
unsigned long lastDebounceTime[8] = {0};
const unsigned long debounceDelay = 30;

bool aguardandoCombo[8] = {false};   // apertado, esperando para ver se vem o parceiro
bool consumido[8]       = {false};   // usado numa combinação: ignora a soltura
unsigned long tAperto[8] = {0};

int  presetSegurado = -1;            // preset ativo sendo segurado (salvar x recarregar)
unsigned long inicioSegurar = 0;
bool jaSalvou = false;

char ultimaAcao[24] = "Pronto";

int indicePreset() { return bancoAtual * PRESETS_POR_BANCO + slotAtual; }
void atualizarOLED();
void atualizarLEDs();

// ==================== CALLBACKS BLE ====================
class MyClientCallback : public BLEClientCallbacks {
  void onConnect(BLEClient*) {}
  void onDisconnect(BLEClient*) {
    bleConectado = false;
    pMidiCharacteristic = nullptr;
    DBG("[BLE] Desconectado\n");
  }
};

class MyAdvertisedDeviceCallbacks : public BLEAdvertisedDeviceCallbacks {
  void onResult(BLEAdvertisedDevice dev) {
    String nome = dev.getName().c_str();
    nome.toLowerCase();
    bool ehBlackbox = nome.indexOf("blackbox") >= 0 || nome.indexOf("m-vave") >= 0 || nome.indexOf("mvave") >= 0;
    bool temMidi = dev.haveServiceUUID() && dev.isAdvertisingService(MIDI_SERVICE_UUID);
#if FILTRO_SO_BLACKBOX
    bool aceitar = ehBlackbox;
#else
    bool aceitar = ehBlackbox || temMidi;
#endif
    if (aceitar && !doConnect) {
      BLEDevice::getScan()->stop();
      if (blackboxDevice) delete blackboxDevice;
      blackboxDevice = new BLEAdvertisedDevice(dev);
      doConnect = true;
    }
  }
};

static void notifyCallback(BLERemoteCharacteristic*, uint8_t*, size_t, bool) {
  // A Blackbox não envia estado; a assinatura só serve para destravar o canal BLE-MIDI.
}

bool conectarNaBlackbox() {
  if (!blackboxDevice) return false;
  if (!pClient) {
    pClient = BLEDevice::createClient();
    pClient->setClientCallbacks(new MyClientCallback());
  }
  if (!pClient->connect(blackboxDevice)) return false;

  vTaskDelay(pdMS_TO_TICKS(250));
  BLERemoteService* svc = pClient->getService(MIDI_SERVICE_UUID);
  if (!svc) { pClient->disconnect(); return false; }
  BLERemoteCharacteristic* chr = svc->getCharacteristic(MIDI_CHAR_UUID);
  if (!chr) { pClient->disconnect(); return false; }
  if (chr->canNotify()) chr->registerForNotify(notifyCallback);

  vTaskDelay(pdMS_TO_TICKS(100));
  pMidiCharacteristic = chr;
  bleConectado = true;
  DBG("[BLE] Conectado\n");
  return true;
}

void taskBLE(void*) {
  BLEScan* scan = BLEDevice::getScan();
  for (;;) {
    if (doConnect) {
      conectarNaBlackbox();
      doConnect = false;
    } else if (!bleConectado) {
      scan->start(2, false);
      scan->clearResults();
      if (!doConnect) vTaskDelay(pdMS_TO_TICKS(1000));
    } else {
      vTaskDelay(pdMS_TO_TICKS(200));
    }
  }
}

// ==================== ENVIO MIDI ====================
void enviarPacoteBLEMidi(const uint8_t* dados, size_t tam) {
  BLERemoteCharacteristic* chr = pMidiCharacteristic;
  if (!bleConectado || !chr || !pClient || !pClient->isConnected() || tam > 3) return;
  uint16_t ts = millis() & 0x1FFF;
  uint8_t pkt[5] = {(uint8_t)(0x80 | ((ts >> 7) & 0x3F)), (uint8_t)(0x80 | (ts & 0x7F))};
  memcpy(&pkt[2], dados, tam);
  chr->writeValue(pkt, 2 + tam, !chr->canWriteNoResponse());
}

void enviarSerialMidi(const uint8_t* d, size_t n) {
#if !DEBUG_SERIAL
  Serial.write(d, n);
#endif
}

// Program Change: vai para as duas saídas (o Bluetooth só se estiver conectado)
void enviarProgramChange(uint8_t p) {
  uint8_t m[2] = {(uint8_t)(0xC0 | ((MIDI_CHANNEL - 1) & 0x0F)), (uint8_t)(p & 0x7F)};
  if (!modoPC) enviarPacoteBLEMidi(m, 2);
  enviarSerialMidi(m, 2);
  DBG("[TX] PC %u\n", p);
}

// Control Change só pelo Bluetooth (Blackbox)
void enviarCC_BLE(uint8_t cc, uint8_t v) {
  if (modoPC) return;
  uint8_t m[3] = {(uint8_t)(0xB0 | ((MIDI_CHANNEL - 1) & 0x0F)), (uint8_t)(cc & 0x7F), (uint8_t)(v & 0x7F)};
  enviarPacoteBLEMidi(m, 3);
  DBG("[TX-BLE] CC %u = %u\n", cc, v);
}

// Control Change só pela USB (computador)
void enviarCC_USB(uint8_t cc, uint8_t v) {
  uint8_t m[3] = {(uint8_t)(0xB0 | ((MIDI_CHANNEL - 1) & 0x0F)), (uint8_t)(cc & 0x7F), (uint8_t)(v & 0x7F)};
  enviarSerialMidi(m, 3);
  DBG("[TX-USB] CC %u = %u\n", cc, v);
}

// ==================== MEMÓRIA ====================
// Blocos de cada preset: chaves "p<n>" (Blackbox) e "c<n>" (PC), máscara de 4 bits
int lerMascara(int conj, int idx) {
  char k[6]; snprintf(k, sizeof(k), "%c%d", conj ? 'c' : 'p', idx);
  return memoria.getInt(k, -1);                     // -1 = nunca salvo
}

void gravarMascara(int conj, int idx, uint8_t m) {
  char k[6]; snprintf(k, sizeof(k), "%c%d", conj ? 'c' : 'p', idx);
  memoria.putInt(k, m & 0x0F);
}

int conjAtual() { return modoPC ? 1 : 0; }

void carregarBlocos(int idx) {
  int m = lerMascara(conjAtual(), idx);
  for (int s = 0; s < 4; s++) {
    if (m >= 0)                  stompState[s] = (m >> s) & 1;
    else if (idx < 4 && !modoPC) stompState[s] = stompPadrao[idx][s];
    else                         stompState[s] = false;
  }
}

uint8_t mascaraAtual() {
  uint8_t m = 0;
  for (int s = 0; s < 4; s++) if (stompState[s]) m |= (1 << s);
  return m;
}

void salvarBlocos(int idx) {
  gravarMascara(conjAtual(), idx, mascaraAtual());
  DBG("[MEM] Preset %d salvo: 0x%02X\n", idx, mascaraAtual());
}

// Nomes: um bloco de memória por conjunto ("nomesP" / "nomesC")
void carregarNomes() {
  memset(nomes, 0, sizeof(nomes));
  memoria.getBytes("nomesP", nomes[0], sizeof(nomes[0]));
  memoria.getBytes("nomesC", nomes[1], sizeof(nomes[1]));
  for (int c = 0; c < 2; c++)
    for (int i = 0; i < NUM_PRESETS_BLACKBOX; i++) nomes[c][i][NOME_MAX] = 0;
}

void gravarNomesPendentes() {
  for (int c = 0; c < 2; c++) {
    if (!nomesSujos[c]) continue;
    memoria.putBytes(c ? "nomesC" : "nomesP", nomes[c], sizeof(nomes[c]));
    nomesSujos[c] = false;
  }
}

// Configurações: um bloco "cfg" com versão + valores
struct CfgSalva {
  uint8_t versao, brilho, janela10, ccUsb[4], ccBle[4], cores[8][3];
};

void carregarConfig() {
  CfgSalva c;
  if (memoria.getBytesLength("cfg") != sizeof(c)) return;   // nunca salvo: padrões
  memoria.getBytes("cfg", &c, sizeof(c));
  if (c.versao != 1) return;
  cfgBrilho = c.brilho;
  cfgJanelaCombo = c.janela10 * 10;
  memcpy(stompCC_USB, c.ccUsb, 4);
  memcpy(stompCC, c.ccBle, 4);
  memcpy(paletaBancos, c.cores, sizeof(c.cores));
}

void gravarConfig() {
  CfgSalva c;
  c.versao = 1; c.brilho = cfgBrilho; c.janela10 = cfgJanelaCombo / 10;
  memcpy(c.ccUsb, stompCC_USB, 4);
  memcpy(c.ccBle, stompCC, 4);
  memcpy(c.cores, paletaBancos, sizeof(c.cores));
  memoria.putBytes("cfg", &c, sizeof(c));
}

// ==================== LEDS ====================
uint32_t corBanco(int b, uint8_t divisor = 1) {
  const uint8_t* c = paletaBancos[b % 8];
  return strip.Color(c[0] / divisor, c[1] / divisor, c[2] / divisor);
}

void atualizarLEDs() {
  bool piscaOn = (millis() / 250) % 2 == 0;
  strip.clear();

  if (modo == MODO_PAGINA) {
    // Cada um dos 8 pedais acende na cor do seu banco; o banco atual pisca
    for (int k = 0; k < 8; k++) {
      int b = paginaAtual * BANCOS_POR_PAGINA + k;
      if (b >= NUM_BANCOS) continue;
      if (b == bancoAtual && !piscaOn) continue;
      strip.setPixelColor(ledMap[k], corBanco(b));
    }
    strip.show();
    return;
  }

  if (modo == MODO_ESPERA) {
    // SW1..SW4 piscam na cor do banco escolhido
    if (piscaOn)
      for (int s = 0; s < 4; s++) strip.setPixelColor(ledMap[s], corBanco(bancoPendente));
  } else {
    // Normal: só o preset ativo aceso, na cor do banco
    strip.setPixelColor(ledMap[slotAtual], corBanco(bancoAtual));
  }
  for (int s = 0; s < 4; s++)
    if (stompState[s]) strip.setPixelColor(ledMap[s + 4], COR_BLOCO);
  strip.show();
}

void piscarSalvo() {
  int led = ledMap[slotAtual];
  for (int k = 0; k < 3; k++) {
    strip.setPixelColor(led, strip.Color(255, 255, 255)); strip.show(); delay(120);
    strip.setPixelColor(led, 0);                          strip.show(); delay(120);
  }
  atualizarLEDs();
}

// Reenvia o estado dos LEDs a cada 100 ms (autocorreção + animação de piscar)
void refrescarLEDs() {
  static unsigned long ultimo = 0;
  if (millis() - ultimo >= 100) { ultimo = millis(); atualizarLEDs(); }
}

// ==================== OLED ====================
void enviarStatus();

void atualizarOLED() {
  enviarStatus();                      // o programa no PC acompanha ao vivo
  char buf[32];
  u8g2.clearBuffer();

  u8g2.setFont(u8g2_font_6x10_tr);
  u8g2.drawStr(0, 10, modoPC ? "MODO PC" : (bleConectado ? "BLE: ON" : "BLE: --"));
  snprintf(buf, sizeof(buf), "B%02d-P%d  %02d/%d", bancoAtual + 1, slotAtual + 1, indicePreset() + 1, NUM_PRESETS_BLACKBOX);
  u8g2.drawStr(128 - u8g2.getStrWidth(buf), 10, buf);
  u8g2.drawHLine(0, 13, 128);

  u8g2.setFont(u8g2_font_ncenB14_tr);
  if (modo == MODO_PAGINA) {
    int ini = paginaAtual * BANCOS_POR_PAGINA + 1;
    int fim = ini + BANCOS_POR_PAGINA - 1;
    if (fim > NUM_BANCOS) fim = NUM_BANCOS;
    snprintf(buf, sizeof(buf), "B%02d - B%02d", ini, fim);
  } else if (modo == MODO_ESPERA) {
    snprintf(buf, sizeof(buf), "> B%02d <", bancoPendente + 1);
  } else {
    const char* nome = nomes[conjAtual()][indicePreset()];
    if (nome[0]) {
      // Nome do preset: fonte grande se couber, senão uma menor
      if (u8g2.getStrWidth(nome) > 128) u8g2.setFont(u8g2_font_7x13B_tr);
      snprintf(buf, sizeof(buf), "%s", nome);
    } else {
      snprintf(buf, sizeof(buf), "B%02d - P%d", bancoAtual + 1, slotAtual + 1);
    }
  }
  u8g2.drawStr(0, 34, buf);

  u8g2.setFont(u8g2_font_6x12_tr);
  snprintf(buf, sizeof(buf), "[%c] [%c] [%c] [%c]",
           stompState[0] ? stompLetra[0] : '-', stompState[1] ? stompLetra[1] : '-',
           stompState[2] ? stompLetra[2] : '-', stompState[3] ? stompLetra[3] : '-');
  u8g2.drawStr(0, 50, buf);

  u8g2.setFont(u8g2_font_6x10_tr);
  u8g2.drawStr(0, 63, modo == MODO_PAGINA ? "Escolha o banco" :
                      modo == MODO_ESPERA ? "Escolha o preset" : ultimaAcao);

  u8g2.sendBuffer();
}

// ==================== AÇÕES ====================
void selecionarPreset(int banco, int slot) {
  bancoAtual = banco;
  slotAtual  = slot;
  bancoPendente = -1;
  modo = MODO_NORMAL;
  int idx = indicePreset();
  carregarBlocos(idx);
  memoria.putInt(modoPC ? "ultimoPC" : "ultimo", idx);
  enviarProgramChange(idx);
  snprintf(ultimaAcao, sizeof(ultimaAcao), "PC %d", idx);
}

void recarregarPresetAtivo() {
  carregarBlocos(indicePreset());
  enviarProgramChange(indicePreset());
  snprintf(ultimaAcao, sizeof(ultimaAcao), "Recarregado");
}

void alternarBloco(int s) {
  stompState[s] = !stompState[s];
  snprintf(ultimaAcao, sizeof(ultimaAcao), "%s %s", stompNames[s], stompState[s] ? "ON" : "OFF");
  // USB (computador): liga/desliga padrão
  enviarCC_USB(stompCC_USB[s], stompState[s] ? 127 : 0);
  // Bluetooth (Blackbox): pulso
  if (!modoPC) {
#if CC_MODO_PULSO
    enviarCC_BLE(stompCC[s], 127);
    delay(30);
    enviarCC_BLE(stompCC[s], 0);
#else
    enviarCC_BLE(stompCC[s], stompState[s] ? 127 : 0);
#endif
  }
}

// Combinação detectada (a e b são sempre um par vertical)
void acaoCombo(int a, int b) {
  int col = (a < b) ? a : b;                   // 0..3 = coluna do par (SW1+SW5 ... SW4+SW8)
  presetSegurado = -1;
  inicioModo = millis();

  if (col < 3) {
    // SW1+SW5 / SW2+SW6 / SW3+SW7: abre a página de bancos
    modo = MODO_PAGINA;
    paginaAtual = col;
    bancoPendente = -1;
    DBG("[BANCO] pagina %d\n", paginaAtual + 1);
  } else {
    // SW4+SW8: pula 5 bancos a partir do banco em espera (ou do atual)
    int base = (modo == MODO_ESPERA) ? bancoPendente : bancoAtual;
    int novo = base + SALTO_BANCOS;
    if (novo >= NUM_BANCOS) novo = 0;     // passou do fim: volta ao banco 1
    modo = MODO_ESPERA;
    bancoPendente = novo;
    DBG("[BANCO] salto -> %d\n", bancoPendente + 1);
  }
  atualizarLEDs();
  atualizarOLED();
}

// Ação normal de "apertar" (já sabendo que não é combinação)
void acaoAperto(int i) {
  if (modo == MODO_PAGINA) {
    int b = paginaAtual * BANCOS_POR_PAGINA + i;   // cada pedal = um banco
    if (b >= NUM_BANCOS) return;                    // pedal sem banco nesta página
    modo = MODO_ESPERA;
    bancoPendente = b;
    inicioModo = millis();
  } else if (modo == MODO_ESPERA) {
    if (i <= SW4) selecionarPreset(bancoPendente, i);   // confirma: agora o som muda
    else          alternarBloco(i - SW5);               // blocos continuam funcionando
  } else if (i <= SW4) {
    if (i == slotAtual) {
      presetSegurado = i; inicioSegurar = millis(); jaSalvou = false;   // decide na soltura/3 s
      return;
    }
    selecionarPreset(bancoAtual, i);
  } else {
    alternarBloco(i - SW5);
  }
  atualizarLEDs();
  atualizarOLED();
}

// Ação de "soltar"
void acaoSoltar(int i) {
  if (i == presetSegurado) {
    if (!jaSalvou) {                 // toque curto no preset ativo: recarrega
      recarregarPresetAtivo();
      atualizarLEDs();
      atualizarOLED();
    }
    presetSegurado = -1;
  }
}

// ==================== PROTOCOLO COM O PROGRAMA (SysEx) ====================
// F0 7D 50 <cmd> <dados 7 bits> F7  — ver docs/PROTOCOLO.md
#define SX_INFO       0x01
#define SX_STATUS     0x02
#define SX_PRESET     0x10
#define SX_SET_PRESET 0x11
#define SX_COMMIT     0x12
#define SX_CONFIG     0x20
#define SX_SET_CONFIG 0x21
#define SX_ACK        0x7E
#define SX_NAK        0x7F

void sxEnviar(uint8_t cmd, const uint8_t* dados, size_t n) {
#if !DEBUG_SERIAL
  uint8_t cab[4] = {0xF0, 0x7D, 0x50, cmd};
  Serial.write(cab, 4);
  if (n) Serial.write(dados, n);
  uint8_t fim = 0xF7;
  Serial.write(&fim, 1);
#endif
}

void sxAck(uint8_t cmd)              { sxEnviar(SX_ACK, &cmd, 1); }
void sxNak(uint8_t cmd, uint8_t err) { uint8_t d[2] = {cmd, err}; sxEnviar(SX_NAK, d, 2); }

void enviarStatus() {
  uint8_t d[7] = {
    (uint8_t)bancoAtual, (uint8_t)slotAtual, mascaraAtual(), (uint8_t)modo,
    (uint8_t)(bleConectado ? 1 : 0), (uint8_t)(modoPC ? 1 : 0),
    (uint8_t)(bancoPendente >= 0 ? bancoPendente : 127)};
  sxEnviar(SX_STATUS, d, 7);
}

void enviarPreset(int conj, int idx) {
  uint8_t d[3 + NOME_MAX];
  int m = lerMascara(conj, idx);
  if (m < 0) m = (conj == 0 && idx < 4)
                 ? (stompPadrao[idx][0] | stompPadrao[idx][1] << 1 | stompPadrao[idx][2] << 2 | stompPadrao[idx][3] << 3)
                 : 0;
  d[0] = conj; d[1] = idx; d[2] = m & 0x0F;
  size_t n = strnlen(nomes[conj][idx], NOME_MAX);
  for (size_t k = 0; k < n; k++) d[3 + k] = nomes[conj][idx][k] & 0x7F;
  sxEnviar(SX_PRESET, d, 3 + n);
}

void enviarConfig() {
  uint8_t d[59];
  d[0] = cfgBrilho >> 4; d[1] = cfgBrilho & 0x0F;
  d[2] = constrain(cfgJanelaCombo / 10, 1, 127);
  for (int k = 0; k < 4; k++) { d[3 + k] = stompCC_USB[k] & 0x7F; d[7 + k] = stompCC[k] & 0x7F; }
  for (int b = 0; b < 8; b++)
    for (int c = 0; c < 3; c++) {
      d[11 + b * 6 + c * 2]     = paletaBancos[b][c] >> 4;
      d[11 + b * 6 + c * 2 + 1] = paletaBancos[b][c] & 0x0F;
    }
  sxEnviar(SX_CONFIG, d, sizeof(d));
}

void tratarSysex(const uint8_t* m, size_t n) {
  // m = F0 7D 50 cmd ... F7
  if (n < 5 || m[1] != 0x7D || m[2] != 0x50) return;        // não é nosso: ignora
  uint8_t cmd = m[3];
  const uint8_t* d = m + 4;
  size_t nd = n - 5;

  switch (cmd) {
    case SX_INFO: {
      uint8_t r[6] = {PROTO_VERSAO, FW_VERSAO_MAIOR, FW_VERSAO_MENOR, (uint8_t)(modoPC ? 1 : 0),
                      NUM_PRESETS_BLACKBOX, PRESETS_POR_BANCO};
      sxEnviar(SX_INFO, r, 6);
      break;
    }
    case SX_STATUS:
      enviarStatus();
      break;
    case SX_PRESET:
      if (nd < 2) { sxNak(cmd, 1); break; }
      if (d[0] > 1 || d[1] >= NUM_PRESETS_BLACKBOX) { sxNak(cmd, 2); break; }
      enviarPreset(d[0], d[1]);
      break;
    case SX_SET_PRESET: {
      if (nd < 3) { sxNak(cmd, 1); break; }
      int conj = d[0], idx = d[1];
      if (conj > 1 || idx >= NUM_PRESETS_BLACKBOX) { sxNak(cmd, 2); break; }
      gravarMascara(conj, idx, d[2]);
      size_t nn = nd - 3; if (nn > NOME_MAX) nn = NOME_MAX;
      if (strncmp(nomes[conj][idx], (const char*)(d + 3), NOME_MAX) != 0 || strlen(nomes[conj][idx]) != nn) {
        memset(nomes[conj][idx], 0, NOME_MAX + 1);
        memcpy(nomes[conj][idx], d + 3, nn);
        nomesSujos[conj] = true;
        ultimaEdicaoNomes = millis();
      }
      // Se for o preset tocando agora, atualiza LEDs/OLED na hora
      if (conj == conjAtual() && idx == indicePreset()) {
        carregarBlocos(idx);
        atualizarLEDs();
        atualizarOLED();
      }
      sxAck(cmd);
      break;
    }
    case SX_COMMIT:
      gravarNomesPendentes();
      sxAck(cmd);
      break;
    case SX_CONFIG:
      enviarConfig();
      break;
    case SX_SET_CONFIG: {
      if (nd < 59) { sxNak(cmd, 1); break; }
      cfgBrilho = (d[0] << 4) | d[1];
      cfgJanelaCombo = constrain(d[2], 3, 50) * 10;       // 30..500 ms
      for (int k = 0; k < 4; k++) { stompCC_USB[k] = d[3 + k]; stompCC[k] = d[7 + k]; }
      for (int b = 0; b < 8; b++)
        for (int c = 0; c < 3; c++)
          paletaBancos[b][c] = (d[11 + b * 6 + c * 2] << 4) | d[11 + b * 6 + c * 2 + 1];
      gravarConfig();
      strip.setBrightness(cfgBrilho);
      atualizarLEDs();
      sxAck(cmd);
      break;
    }
    default:
      sxNak(cmd, 3);
  }
}

// Lê a USB: junta bytes de SysEx e ignora o resto (o PC não manda MIDI normal)
void processarSerial() {
  static uint8_t buf[96];
  static size_t n = 0;
  static bool dentro = false;
  while (Serial.available()) {
    uint8_t b = Serial.read();
    if (b == 0xF0) { dentro = true; n = 0; buf[n++] = b; continue; }
    if (!dentro) continue;
    if (b == 0xF7) {
      if (n < sizeof(buf)) buf[n++] = b;
      tratarSysex(buf, n);
      dentro = false; n = 0;
      continue;
    }
    if (b & 0x80) { dentro = false; n = 0; continue; }     // status inesperado: descarta
    if (n < sizeof(buf) - 1) buf[n++] = b; else { dentro = false; n = 0; }
  }
}

// ==================== MODO UPDATE (OTA) ====================
const char PAGINA_UPDATE[] = R"HTML(<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pedaleira - Atualizar</title>
<style>
 body{font-family:system-ui,sans-serif;background:#0f1115;color:#e6e8ee;display:flex;justify-content:center;padding:24px}
 .c{background:#181b22;border:1px solid #2a2f3a;border-radius:12px;padding:24px;max-width:420px;width:100%}
 h1{font-size:20px;margin:0 0 6px} p{color:#8b93a5;font-size:14px}
 input{width:100%;margin:12px 0;color:#e6e8ee}
 button{width:100%;padding:14px;font-size:16px;font-weight:600;border:0;border-radius:8px;background:#22c3ff;color:#001018}
 button:disabled{opacity:.4}
 .bar{height:12px;background:#0b0d11;border-radius:6px;overflow:hidden;margin-top:16px}
 .bar div{height:100%;width:0;background:#2ee676;transition:width .2s}
 #st{margin-top:12px;font-size:15px;min-height:20px}
</style></head><body><div class="c">
<h1>&#127899; Atualizar pedaleira</h1>
<p>Escolha o arquivo <b>.bin</b> exportado pela Arduino IDE<br>(Sketch &rarr; Exportar binário compilado).</p>
<input type="file" id="f" accept=".bin">
<button id="b" onclick="enviar()">Enviar atualização</button>
<div class="bar"><div id="p"></div></div>
<div id="st"></div>
</div>
<script>
function enviar(){
 const f=document.getElementById('f').files[0], st=document.getElementById('st'), b=document.getElementById('b');
 if(!f){st.textContent='Escolha um arquivo primeiro.';return;}
 if(!f.name.toLowerCase().endsWith('.bin')){st.textContent='O arquivo precisa ser .bin';return;}
 if(f.name.includes('bootloader')||f.name.includes('partitions')||f.name.includes('merged')){
   st.textContent='Use o .bin principal (ex.: pedaleira.ino.bin), não bootloader/partitions/merged.';return;}
 b.disabled=true; st.textContent='Enviando...';
 const fd=new FormData(); fd.append('firmware',f);
 const x=new XMLHttpRequest();
 x.upload.onprogress=e=>{if(e.lengthComputable){const pc=Math.round(e.loaded*100/e.total);
   document.getElementById('p').style.width=pc+'%'; st.textContent='Enviando... '+pc+'%';}};
 x.onload=()=>{ if(x.responseText.startsWith('OK')){st.textContent='✔ Atualizado! A pedaleira está reiniciando.';}
               else {st.textContent='✘ Falhou: '+x.responseText; b.disabled=false;} };
 x.onerror=()=>{st.textContent='✘ Conexão perdida. Tente de novo.'; b.disabled=false;};
 x.open('POST','/update?size='+f.size); x.send(fd);
}
</script></body></html>)HTML";

void telaUpdate(const char* l1, const char* l2, const char* l3, const char* l4) {
  u8g2.clearBuffer();
  u8g2.setFont(u8g2_font_ncenB14_tr);
  u8g2.drawStr(0, 16, l1);
  u8g2.setFont(u8g2_font_6x10_tr);
  u8g2.drawStr(0, 34, l2);
  u8g2.drawStr(0, 48, l3);
  u8g2.drawStr(0, 62, l4);
  u8g2.sendBuffer();
}

void ledsProgresso(int pct) {
  strip.clear();
  int n = (pct * NUM_LEDS + 99) / 100;
  for (int k = 0; k < n && k < NUM_LEDS; k++) strip.setPixelColor(ledMap[k], strip.Color(150, 0, 255));
  if (n == 0) strip.setPixelColor(ledMap[0], strip.Color(150, 0, 255));   // 1 LED roxo = modo update
  strip.show();
}

void iniciarModoUpdate() {
  modoUpdate = true;
  WiFi.mode(WIFI_AP);
  WiFi.softAP(OTA_SSID, OTA_SENHA);
  char ip[24]; snprintf(ip, sizeof(ip), "Abra: %s", WiFi.softAPIP().toString().c_str());
  telaUpdate("MODO UPDATE", "Rede: " OTA_SSID, "Senha: " OTA_SENHA, ip);
  ledsProgresso(0);

  servidor.on("/", HTTP_GET, []() { servidor.send(200, "text/html", PAGINA_UPDATE); });

  servidor.on("/update", HTTP_POST,
    []() {                                   // resposta final
      bool ok = !Update.hasError();
      servidor.send(200, "text/plain", ok ? "OK" : Update.errorString());
      if (ok) {
        telaUpdate("SUCESSO!", "Firmware atualizado.", "Reiniciando...", "");
        delay(1500);
        ESP.restart();
      } else {
        telaUpdate("FALHOU", Update.errorString(), "Tente de novo ou", "use o cabo USB.");
      }
    },
    []() {                                   // recebimento do arquivo em partes
      HTTPUpload& up = servidor.upload();
      if (up.status == UPLOAD_FILE_START) {
        otaTamanho  = servidor.hasArg("size") ? servidor.arg("size").toInt() : 0;
        otaRecebido = 0;
        telaUpdate("RECEBENDO", "Nao desligue!", "0%", "");
        if (!Update.begin(otaTamanho > 0 ? otaTamanho : UPDATE_SIZE_UNKNOWN)) Update.printError(Serial);
      } else if (up.status == UPLOAD_FILE_WRITE) {
        if (Update.write(up.buf, up.currentSize) != up.currentSize) Update.printError(Serial);
        otaRecebido += up.currentSize;
        static int ultimoPct = -1;
        int pct = otaTamanho ? (int)(otaRecebido * 100 / otaTamanho) : 0;
        if (pct != ultimoPct) {
          ultimoPct = pct;
          char b[8]; snprintf(b, sizeof(b), "%d%%", pct);
          telaUpdate("RECEBENDO", "Nao desligue!", b, "");
          ledsProgresso(pct);
        }
      } else if (up.status == UPLOAD_FILE_END) {
        Update.end(true);
      } else if (up.status == UPLOAD_FILE_ABORTED) {
        Update.abort();
        telaUpdate("CANCELADO", "Envio interrompido.", "Tente de novo.", "");
      }
    });

  servidor.begin();
}

// ==================== SETUP ====================
void setup() {
  Serial.begin(115200);
  memoria.begin("pedaleira", false);
  carregarConfig();
  carregarNomes();
  u8g2.setBusClock(400000);
  u8g2.begin();

  strip.begin();
  strip.setBrightness(cfgBrilho);
  for (int i = 0; i < NUM_LEDS; i++) {
    strip.clear();
    strip.setPixelColor(ledMap[i], strip.Color(0, 150, 255));
    strip.show();
    delay(60);
  }

  for (int i = 0; i < 8; i++) pinMode(btnPins[i], INPUT_PULLUP);

  // Ligou segurando o SW1? -> modo atualização sem fio (Bluetooth fica desligado)
  delay(50);
  if (digitalRead(btnPins[SW1]) == LOW) {
    iniciarModoUpdate();
    return;
  }

  // Ligou segurando o SW4? -> MODO PC (só USB, Bluetooth desligado)
  if (digitalRead(btnPins[SW4]) == LOW) {
    modoPC = true;
    for (int k = 0; k < 2; k++) {                       // 2 piscadas laranja = modo PC
      for (int i = 0; i < NUM_LEDS; i++) strip.setPixelColor(i, strip.Color(255, 80, 0));
      strip.show(); delay(150);
      strip.clear(); strip.show(); delay(150);
    }
    u8g2.clearBuffer();
    u8g2.setFont(u8g2_font_ncenB14_tr);
    u8g2.drawStr(0, 30, "MODO PC");
    u8g2.setFont(u8g2_font_6x10_tr);
    u8g2.drawStr(0, 50, "MIDI via USB");
    u8g2.sendBuffer();
    delay(800);
  }

  // O botão segurado ao ligar não deve contar como toque
  for (int i = 0; i < 8; i++) { stableState[i] = lastBtnState[i] = digitalRead(btnPins[i]); }

  int ultimo = constrain(memoria.getInt(modoPC ? "ultimoPC" : "ultimo", 0), 0, NUM_PRESETS_BLACKBOX - 1);
  bancoAtual = ultimo / PRESETS_POR_BANCO;
  slotAtual  = ultimo % PRESETS_POR_BANCO;
  carregarBlocos(ultimo);
  atualizarLEDs();
  atualizarOLED();

  if (modoPC) return;                                   // modo PC: não liga o Bluetooth

  BLEDevice::init("Pedaleira ESP32");
  BLEScan* scan = BLEDevice::getScan();
  scan->setAdvertisedDeviceCallbacks(new MyAdvertisedDeviceCallbacks());
  scan->setActiveScan(true);
  scan->setInterval(100);
  scan->setWindow(99);
  xTaskCreatePinnedToCore(taskBLE, "taskBLE", 8192, nullptr, 1, nullptr, 0);
}

// ==================== LOOP ====================
void loop() {
  if (modoUpdate) {            // modo atualização: só atende a página web
    servidor.handleClient();
    return;
  }
  unsigned long agora = millis();

  // ---- Comandos do programa no PC ----
  processarSerial();
  if ((nomesSujos[0] || nomesSujos[1]) && agora - ultimaEdicaoNomes > 1500) gravarNomesPendentes();

  // ---- Mudança no estado do BLE ----
  static bool ultimoBLE = false;
  if (bleConectado != ultimoBLE) {
    ultimoBLE = bleConectado;
#if SINCRONIZAR_AO_CONECTAR
    if (bleConectado) {
      delay(300);
      enviarProgramChange(indicePreset());     // Blackbox carrega o mesmo preset dos LEDs
      carregarBlocos(indicePreset());
      snprintf(ultimaAcao, sizeof(ultimaAcao), "Sync PC %d", indicePreset());
      atualizarLEDs();
    }
#endif
    atualizarOLED();
  }

  // ---- Leitura dos botões ----
  for (int i = 0; i < 8; i++) {
    bool leitura = digitalRead(btnPins[i]);
    if (leitura != lastBtnState[i]) lastDebounceTime[i] = agora;
    lastBtnState[i] = leitura;
    if (agora - lastDebounceTime[i] <= debounceDelay || leitura == stableState[i]) continue;
    stableState[i] = leitura;

    if (leitura == LOW) {                                  // ---- APERTOU ----
      int p = parceiro[i];
      if (p < 0) {
        acaoAperto(i);                                     // SW2/SW6: instantâneo
      } else if (aguardandoCombo[p] || (stableState[p] == LOW && !consumido[p] && agora - tAperto[p] <= cfgJanelaCombo)) {
        aguardandoCombo[p] = false;                        // parceiro apertado há pouco: COMBINAÇÃO
        consumido[p] = consumido[i] = true;
        acaoCombo(p, i);
      } else {
        aguardandoCombo[i] = true;                         // espera um pouco pelo parceiro
        consumido[i] = false;
        tAperto[i] = agora;
      }
    } else {                                               // ---- SOLTOU ----
      if (aguardandoCombo[i]) {                            // toque mais curto que a janela
        aguardandoCombo[i] = false;
        acaoAperto(i);
        acaoSoltar(i);
      } else if (consumido[i]) {
        consumido[i] = false;                              // fez parte de combinação: ignora
      } else {
        acaoSoltar(i);
      }
    }
  }

  // ---- Janela de combinação expirou: vira toque normal ----
  for (int i = 0; i < 8; i++) {
    if (aguardandoCombo[i] && agora - tAperto[i] > cfgJanelaCombo) {
      aguardandoCombo[i] = false;
      acaoAperto(i);
    }
  }

  // ---- Segurar o preset ativo 3 s: salvar ----
  if (presetSegurado >= 0 && !jaSalvou && agora - inicioSegurar >= TEMPO_SALVAR_MS) {
    jaSalvou = true;
    salvarBlocos(indicePreset());
    delay(20);
    snprintf(ultimaAcao, sizeof(ultimaAcao), "SALVO B%02d-P%d", bancoAtual + 1, slotAtual + 1);
    piscarSalvo();
    atualizarOLED();
  }

  // ---- Página/banco em espera sem ação: cancela ----
  if (modo != MODO_NORMAL && agora - inicioModo > TIMEOUT_BANCO_MS) {
    modo = MODO_NORMAL;
    bancoPendente = -1;
    snprintf(ultimaAcao, sizeof(ultimaAcao), "Cancelado");
    atualizarLEDs();
    atualizarOLED();
  }

  refrescarLEDs();
}
