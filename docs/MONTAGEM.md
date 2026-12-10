# Guia de montagem

🇬🇧 [English version](en/ASSEMBLY.md)

## Lista de materiais

| Qtd | Componente | Observações |
|---|---|---|
| 1 | **ESP32 Dev Module** (ESP32-WROOM-32, 30 ou 38 pinos) | é preciso o ESP32 "clássico", com Bluetooth BLE |
| 1 | **Expansion board** para ESP32 (opcional) | facilita as ligações sem solda no ESP32 |
| 8 | **Footswitch momentâneo** (SPST, "soft touch") | precisa ser **momentâneo** (não de trava) |
| 8 | **LED endereçável WS2812B** | pedaços de fita (60 LEDs/m) ou módulos individuais |
| 1 | **Display OLED SSD1306 0,96" 128×64 I2C** | versão de 4 pinos (VCC, GND, SCL, SDA) |
| 1 | **Resistor de 330 a 470 Ω** (1/4 W) | em série no fio de dados dos LEDs |
| 1 | **Capacitor eletrolítico de 470 a 1000 µF**, 6,3 V ou mais | entre +5V e GND, junto do primeiro LED |
| 8 | Capacitor cerâmico de 100 nF ("104") — opcional | um por LED, se os LEDs forem cortados da fita |
| — | Fio flexível (cabinho 24–26 AWG) | cores diferentes para 5V, GND e dados ajudam muito |
| 1 | Caixa | impressa em 3D (PLA) ou de alumínio |
| 1 | Cabo USB (micro-USB ou USB-C, conforme a placa) | alimentação, gravação e modo PC |

**Opcional — pedal de expressão (futuro):** 1 conector P10 estéreo (TRS), 1 resistor de 100 kΩ e 1 capacitor de 100 nF.

**Ferramentas:** ferro de solda, estanho, multímetro, alicate de corte, cola quente, fita isolante ou termorretrátil.

## Ligações

![Diagrama de ligações](img/ligacoes.svg)

| Componente | Pino do componente | ESP32 |
|---|---|---|
| SW1 … SW4 (presets) | um terminal | GPIO 13, 14, 27, 26 |
| SW5 … SW8 (blocos) | um terminal | GPIO 25, 33, 32, 18 |
| Todos os footswitches | outro terminal | GND |
| OLED | VCC / GND / SDA / SCL | 3V3 / GND / GPIO 21 / GPIO 22 |
| LED 1 | DIN | GPIO 4, **pelo resistor de 330–470 Ω** |
| Todos os LEDs | +5V / GND | 5V / GND |
| LED n | DOUT | DIN do LED n+1 |

Os footswitches **não precisam de resistor**: o firmware usa o resistor interno do ESP32 (`INPUT_PULLUP`).

## Passo a passo

1. **Teste tudo fora da caixa primeiro.** Monte as ligações, grave o firmware e confira que os 8 pedais, os LEDs e o OLED funcionam. Só então feche a caixa.
2. **LEDs:** ligue em corrente (DOUT de um no DIN do próximo). Respeite a seta impressa no LED: ela aponta de DIN para DOUT.
3. **Capacitor:** solde junto ao **primeiro** LED, com a faixa "−" no GND. Invertido, ele esquenta e pode estufar.
4. **Resistor:** no fio de dados, o mais perto possível do ESP32.
5. **Ordem dos LEDs:** se as luzes acenderem no pedal errado, ajuste `ledMap` no início do firmware.
6. **Fixação:** prenda os fios com cola quente perto das soldas e deixe folga, para nada ficar esticado com a caixa fechada.

## Lições aprendidas (leia antes de montar)

* **Um fio GND rompido por dentro do isolamento** causou LEDs travados e LEDs queimados. Por fora o fio parecia inteiro. Se os LEDs falharem só com a caixa fechada, meça a continuidade do GND e do 5V com o multímetro.
* **O primeiro LED é o mais frágil.** Se ele perder a alimentação (5V ou GND) enquanto recebe dados, pode queimar. Como cada LED repassa o sinal para o próximo, quando o primeiro morre todos param. O resistor de dados protege contra isso.
* **Todos os LEDs brancos ao ligar** quase sempre significam que o fio de dados está solto ou que o LED 1 está danificado.
* **Nunca solde nem mexa na fiação com a USB ligada.**
* **Isole as soldas** (cola quente, fita ou termorretrátil), principalmente perto dos terminais metálicos dos footswitches.
* **Alimente os LEDs pelo 5V, nunca pelo 3V3.** O regulador de 3,3 V já trabalha no limite com o Bluetooth.

## Gravar o firmware

1. Instale a **Arduino IDE** e, em *Gerenciador de Placas*, o core **esp32** (Espressif Systems).
2. Em *Gerenciar Bibliotecas*, instale **U8g2** (olikraus) e **Adafruit NeoPixel**.
3. Em **Ferramentas**:
   * Placa: **ESP32 Dev Module**
   * Partition Scheme: **Minimal SPIFFS (1.9MB APP with OTA)**
   * Erase All Flash Before Sketch Upload: **Disabled** (para não apagar os presets salvos)
4. Abra `firmware/pedaleira_controlador/pedaleira_controlador.ino` e clique em **Carregar**. Se ficar parado em `Connecting.....`, segure o botão **BOOT** da placa até o envio começar.
5. Depois da primeira gravação, as próximas podem ser **sem fio**: veja o [Guia de uso](USO.md#atualização-sem-fio).

Trocar o *Partition Scheme* pode apagar os presets salvos. Faça isso antes de configurar os presets.
