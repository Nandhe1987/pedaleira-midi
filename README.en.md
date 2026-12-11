# Pedaleira MIDI

🇧🇷 [Português](README.md) · 🇪🇸 [Español](README.es.md)

An **8-switch ESP32 MIDI foot controller** for the **M-Vave Blackbox** (wireless, over
Bluetooth) and for **DAWs and plugins on your computer** (over USB). It comes with its own
app to configure everything without touching the code.

> "Pedaleira" is Portuguese for "pedalboard / foot controller". The app is available in
> English, Portuguese and Spanish; the OLED messages are currently in Portuguese.

![Pedaleira MIDI app](docs/img/programa.png)

## Features

* **8 footswitches:** 4 presets per bank and 4 effect blocks (FX, MOD, DELAY, REVERB).
* **80 presets in 20 banks**, with fast navigation through switch combos and one color per bank.
* **RGB LEDs** show the active preset and blocks; the **OLED** shows the preset name.
* **Direct Bluetooth to the Blackbox**, no phone or computer in between.
* **PC mode:** the same controller drives DAWs and plugins over USB.
* **Wireless firmware update** from your phone.
* **Pedaleira MIDI app** (Windows, Linux, macOS) in **English, Portuguese and Spanish**: MIDI bridge, preset and color editor, monitor and backup.

## Documentation

| | |
|---|---|
| 🔧 [Assembly guide](docs/en/ASSEMBLY.md) | bill of materials, wiring, tips and firmware flashing |
| 🎛️ [Usage guide](docs/en/USAGE.md) | switches, banks, modes, wireless update and DAW use |
| 🔌 [Protocol](docs/PROTOCOLO.md) | messages between the controller and the app (Portuguese) |
| 📝 [Changelog](CHANGELOG.md) | what changed in each version |

## Repository layout

```
firmware/pedaleira_controlador/   ESP32 firmware (Arduino IDE)
firmware/simulador/               builds the firmware on a PC for testing
software/                         "Pedaleira MIDI" app (Python + PySide6)
hardware/                         enclosure and build files
docs/                             guides (Portuguese and English) and images
```

## Quick start

1. Build the hardware following the [Assembly guide](docs/en/ASSEMBLY.md).
2. Flash the firmware with the Arduino IDE (steps in the same guide).
3. Power up the controller with the Blackbox on: it connects by itself.
4. To use it with a computer or set names and colors, download **PedaleiraMIDI.exe** from [Releases](../../releases).

## Pedaleira MIDI app

* **Bridges MIDI** from the controller to your DAW or plugin.
* Edits **preset names** (shown on the OLED) and **which blocks** each preset turns on.
* Sets **brightness**, **bank colors**, **CC numbers** and the combo timing.
* **Backs up** and restores everything to a file, and shows the active preset and blocks **live**.

**Windows:** Windows doesn't let an app create a virtual MIDI port. Install **loopMIDI** (free)
once and create a port named **`Pedaleira MIDI`**: the app finds it automatically. On Linux
and macOS the app creates the port itself.

| Over USB | Message |
|---|---|
| Presets | Program Change 0–79 |
| FX / MOD / DELAY / REVERB | CC 80 / 81 / 82 / 83 (127 on, 0 off; configurable) |

## Development

```bash
cd software
pip install -r requirements-dev.txt
python run_pedaleira.py                         # runs the app

../firmware/simulador/compilar.sh               # builds the firmware on the PC
FWSIM=../firmware/simulador/build/fwsim python -m pytest
```

The tests include a real conversation between the app and the firmware compiled in the
simulator. GitHub Actions runs the tests on every push and builds `PedaleiraMIDI.exe`. A `v*`
tag publishes a release.

## Support the project

If the controller is useful to you, please consider a donation: use the **❤ Sponsor** button
at the top of this page or the **♥ Donate** button inside the app. Every bit helps keep the
project alive and funds new features.

## License

[MIT](LICENSE). M-Vave and Blackbox are trademarks of their respective owners. This is an
independent project, not affiliated with M-Vave.
