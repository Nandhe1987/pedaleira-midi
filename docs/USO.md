# Guia de uso

🇬🇧 [English version](en/USAGE.md)

## Pedais

| Pedal | Função |
|---|---|
| **SW1 – SW4** (fileira de baixo) | presets 1 a 4 do banco atual |
| **SW5 – SW8** (fileira de cima) | liga/desliga **FX**, **MOD**, **DELAY** e **REVERB** |
| **Toque curto no preset aceso** | recarrega o preset (desfaz mudanças nos blocos) |
| **Segurar o preset aceso por 3 s** | salva quais blocos acendem nesse preset (pisca em branco) |

## Bancos

São **20 bancos de 4 presets** (80 presets). Aperte os **dois pedais da mesma coluna** ao mesmo tempo:

| Combinação | O que faz |
|---|---|
| **SW1 + SW5** | mostra os bancos 1–8: cada pedal acende na cor de um banco |
| **SW2 + SW6** | mostra os bancos 9–16 |
| **SW3 + SW7** | mostra os bancos 17–20 |
| **SW4 + SW8** | pula 5 bancos: 1 → 6 → 11 → 16 → 1 |

Depois de escolher o banco, **SW1–SW4 piscam** na cor dele. **O som só muda quando você pisa no preset.** Sem nenhuma ação por 5 s, a escolha é cancelada.

O banco 11 é onde começam os presets do usuário da Blackbox (preset 41).

## LEDs e tela

* **Preset ativo:** aceso na cor do banco (8 cores que se repetem; o OLED sempre mostra o número).
* **Blocos ligados:** verde.
* **OLED:** status da conexão, banco e preset, o **nome** do preset (se configurado pelo programa) e os blocos `[F] [M] [D] [R]`.

## Modos ao ligar

| Ligar… | Modo |
|---|---|
| normalmente | **Blackbox**: controla a Blackbox pelo Bluetooth e, ao mesmo tempo, manda MIDI pela USB |
| segurando o **SW4** | **PC**: só USB (o Bluetooth fica desligado). Presets salvos à parte |
| segurando o **SW1** | **Atualização sem fio** |

Ao ligar, a pedaleira volta ao último preset usado e, ao conectar, manda esse preset para a Blackbox, para as duas ficarem iguais.

## Limitações da Blackbox

* A Blackbox **não informa** o estado dela pelo MIDI. Se você trocar de preset ou de bloco **pelos botões da própria Blackbox**, os LEDs da pedaleira não acompanham. Troque sempre pela pedaleira; um toque no preset aceso sincroniza de novo.
* A Blackbox v23 alterna os blocos a cada comando, então a pedaleira só mostra o estado certo se ele foi **salvo** (segurar o preset por 3 s, ou pelo programa).
* **O CC 20 derruba o Bluetooth da Blackbox v23.** Não use.

## Atualização sem fio

1. Na Arduino IDE: **Sketch → Exportar binário compilado**. Use o `.bin` com o nome do projeto, e não os de `bootloader`, `partitions` ou `merged`.
2. **Ligue a pedaleira segurando o SW1.** O OLED mostra *MODO UPDATE*.
3. No celular ou no computador, conecte na rede **Pedaleira-Update** (senha `12345678`).
4. Abra **192.168.4.1** no navegador, escolha o `.bin` e toque em **Enviar atualização**.
5. A pedaleira reinicia sozinha. Os presets salvos são mantidos.

Se o envio falhar no meio, a versão anterior continua funcionando: é só tentar de novo.

## Usar com DAWs e plugins (USB)

| Ação | Mensagem MIDI |
|---|---|
| Presets | Program Change 0–79 |
| FX / MOD / DELAY / REVERB | CC 80 / 81 / 82 / 83 — 127 liga, 0 desliga |

Use o programa **Pedaleira MIDI** como ponte (veja o [README](../README.md#programa-pedaleira-midi)). Na DAW ou no plugin, escolha a porta **Pedaleira MIDI** e use o **MIDI Learn**.
