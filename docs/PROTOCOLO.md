# Protocolo Pedaleira ⇄ Programa (USB serial)

A pedaleira usa a USB do ESP32 como **porta serial a 115200 baud**. Pela mesma
serial passam dois tipos de dado:

1. **MIDI normal** (Program Change, Control Change), que o programa repassa
   para a porta MIDI usada pela DAW ou pelo plugin.
2. **Mensagens SysEx do próprio projeto**, usadas para configurar a pedaleira
   e para ela informar o estado atual. O programa **não** repassa essas
   mensagens para a DAW.

Usar SysEx mantém a compatibilidade com pontes genéricas (Hairless, ttymidi).
Elas simplesmente repassam ou ignoram essas mensagens.

## Formato

```
F0 7D 50 <cmd> <dados...> F7
```

| Byte | Significado |
|---|---|
| `F0` | início de SysEx |
| `7D` | ID de fabricante "não comercial / desenvolvimento" |
| `50` | marca do projeto (`'P'`) |
| `cmd` | comando (tabela abaixo) |
| `dados` | bytes de 7 bits (0–127) |
| `F7` | fim de SysEx |

Valores de 8 bits (brilho, cores) vão como **dois nibbles**: `alto`, `baixo`
(cada um de 0 a 15).

`conj` indica o conjunto de presets: `0` = Blackbox, `1` = PC.

## Comandos

| cmd | Direção | Dados | Descrição |
|---|---|---|---|
| `01` PING | PC → ped. | — | pede a identificação |
| `01` INFO | ped. → PC | `proto, fw_maior, fw_menor, modoPC, num_presets, presets_por_banco` | resposta ao PING |
| `02` STATUS? | PC → ped. | — | pede o estado atual |
| `02` STATUS | ped. → PC | `banco, slot, blocos, modo_nav, ble, modoPC, banco_pend` | enviado a cada mudança e quando pedido. `modo_nav`: 0 normal, 1 página, 2 espera. `banco_pend`: 127 = nenhum |
| `10` GET_PRESET | PC → ped. | `conj, idx` | pede um preset |
| `10` PRESET | ped. → PC | `conj, idx, blocos, nome(ASCII, até 16)` | resposta |
| `11` SET_PRESET | PC → ped. | `conj, idx, blocos, nome(ASCII, até 16)` | grava os blocos e o nome |
| `12` COMMIT | PC → ped. | — | força a gravação dos nomes na memória |
| `20` GET_CONFIG | PC → ped. | — | pede as configurações |
| `20` CONFIG | ped. → PC | ver abaixo | resposta |
| `21` SET_CONFIG | PC → ped. | ver abaixo | aplica e grava |
| `7E` ACK | ped. → PC | `cmd` | comando executado |
| `7F` NAK | ped. → PC | `cmd, erro` | comando recusado (1 = tamanho, 2 = índice, 3 = desconhecido) |

`blocos` é uma máscara de 4 bits: bit0 = FX, bit1 = MOD, bit2 = DELAY, bit3 = REVERB.

### Conteúdo de CONFIG / SET_CONFIG

```
brilho(2 nibbles)
janela_combo_ms / 10
cc_usb[4]
cc_ble[4]
cores[8][3]  (cada componente em 2 nibbles = 48 bytes)
```
