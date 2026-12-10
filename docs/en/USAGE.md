# Usage guide

🇧🇷 [Versão em português](../USO.md)

## Footswitches

| Switch | Function |
|---|---|
| **SW1 – SW4** (bottom row) | presets 1–4 of the current bank |
| **SW5 – SW8** (top row) | toggle **FX**, **MOD**, **DELAY** and **REVERB** |
| **Short press on the lit preset** | reloads the preset (undoes block changes) |
| **Hold the lit preset for 3 s** | saves which blocks light up for that preset (flashes white) |

## Banks

There are **20 banks of 4 presets** (80 presets). Press **both switches of the same column** together:

| Combo | What it does |
|---|---|
| **SW1 + SW5** | shows banks 1–8: each switch lights in one bank's color |
| **SW2 + SW6** | shows banks 9–16 |
| **SW3 + SW7** | shows banks 17–20 |
| **SW4 + SW8** | jumps 5 banks: 1 → 6 → 11 → 16 → 1 |

After choosing a bank, **SW1–SW4 blink** in its color. **The sound only changes when you press a preset.** With no action for 5 s, the selection is cancelled.

Bank 11 is where the Blackbox user presets start (preset 41).

## LEDs and display

* **Active preset:** lit in the bank color (8 colors that repeat; the OLED always shows the number).
* **Active blocks:** green.
* **OLED:** connection status, bank and preset, the preset **name** (if set in the app) and the blocks `[F] [M] [D] [R]`.

## Power-up modes

| Power up… | Mode |
|---|---|
| normally | **Blackbox**: controls the Blackbox over Bluetooth and sends MIDI over USB at the same time |
| holding **SW4** | **PC**: USB only (Bluetooth off). Presets saved separately |
| holding **SW1** | **Wireless update** |

At power-up the controller returns to the last used preset and, once connected, sends it to the Blackbox so both match.

## Blackbox limitations

* The Blackbox **does not report** its state over MIDI. If you change presets or blocks **on the Blackbox itself**, the controller LEDs won't follow. Always switch from the controller; a press on the lit preset resyncs.
* Blackbox v23 toggles blocks on every command, so the controller only shows the right state if it was **saved** (hold the preset for 3 s, or set it in the app).
* **CC 20 crashes the Blackbox v23 Bluetooth.** Don't use it.

## Wireless update

1. In the Arduino IDE: **Sketch → Export Compiled Binary**. Use the `.bin` named after the project, not the `bootloader`, `partitions` or `merged` ones.
2. **Power up holding SW1.** The OLED shows *MODO UPDATE*.
3. On your phone or computer, join the **Pedaleira-Update** network (password `12345678`).
4. Open **192.168.4.1**, choose the `.bin` and tap **Enviar atualização** (send update).
5. The controller restarts by itself. Saved presets are kept.

If the upload fails halfway, the previous version keeps working: just try again.

## DAWs and plugins (USB)

| Action | MIDI message |
|---|---|
| Presets | Program Change 0–79 |
| FX / MOD / DELAY / REVERB | CC 80 / 81 / 82 / 83 — 127 on, 0 off |

Use the **Pedaleira MIDI** app as the bridge (see the [README](../../README.en.md#pedaleira-midi-app)). In your DAW or plugin, pick the **Pedaleira MIDI** port and use **MIDI Learn**.
