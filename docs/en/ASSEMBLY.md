# Assembly guide

🇧🇷 [Versão em português](../MONTAGEM.md)

## Bill of materials

| Qty | Part | Notes |
|---|---|---|
| 1 | **ESP32 Dev Module** (ESP32-WROOM-32, 30 or 38 pins) | must be the "classic" ESP32, with BLE |
| 1 | **ESP32 expansion board** (optional) | makes wiring easier without soldering to the ESP32 |
| 8 | **Momentary footswitch** (SPST, "soft touch") | must be **momentary**, not latching |
| 8 | **WS2812B addressable LED** | pieces of strip (60 LEDs/m) or single modules |
| 1 | **SSD1306 0.96" 128×64 I2C OLED** | 4-pin version (VCC, GND, SCL, SDA) |
| 1 | **330–470 Ω resistor** (1/4 W) | in series on the LED data line |
| 1 | **470–1000 µF electrolytic capacitor**, 6.3 V or higher | between +5V and GND, next to the first LED |
| 8 | 100 nF ceramic capacitor ("104") — optional | one per LED when LEDs are cut from a strip |
| — | Flexible hookup wire (24–26 AWG) | different colors for 5V, GND and data help a lot |
| 1 | Enclosure | 3D printed (PLA) or aluminum |
| 1 | USB cable (micro-USB or USB-C, depending on the board) | power, flashing and PC mode |

**Optional — expression pedal (future):** 1 stereo 1/4" (TRS) jack, 1 × 100 kΩ resistor and 1 × 100 nF capacitor.

**Tools:** soldering iron, solder, multimeter, cutters, hot glue, electrical tape or heat shrink.

## Wiring

![Wiring diagram](../img/ligacoes.svg)

| Part | Part pin | ESP32 |
|---|---|---|
| SW1 … SW4 (presets) | one terminal | GPIO 13, 14, 27, 26 |
| SW5 … SW8 (blocks) | one terminal | GPIO 25, 33, 32, 18 |
| All footswitches | other terminal | GND |
| OLED | VCC / GND / SDA / SCL | 3V3 / GND / GPIO 21 / GPIO 22 |
| LED 1 | DIN | GPIO 4, **through the 330–470 Ω resistor** |
| All LEDs | +5V / GND | 5V / GND |
| LED n | DOUT | DIN of LED n+1 |

Footswitches **need no resistors**: the firmware uses the ESP32 internal pull-ups (`INPUT_PULLUP`).

## Step by step

1. **Test everything outside the enclosure first.** Wire it, flash the firmware and check all 8 switches, the LEDs and the OLED. Only then close the box.
2. **LEDs:** daisy-chain them (DOUT of one into DIN of the next). Follow the arrow printed on the LED: it points from DIN to DOUT.
3. **Capacitor:** solder it next to the **first** LED, with the "−" stripe on GND. Reversed, it heats up and may bulge.
4. **Resistor:** on the data line, as close to the ESP32 as possible.
5. **LED order:** if the lights show on the wrong switch, adjust `ledMap` at the top of the firmware.
6. **Strain relief:** hot-glue the wires near the solder joints and leave slack, so nothing is pulled when the box is closed.

## Lessons learned (read before building)

* **A GND wire broken inside its insulation** caused frozen and burnt LEDs, even though it looked fine. If the LEDs fail only when the box is closed, check 5V and GND continuity with a multimeter.
* **The first LED is the most fragile.** If it loses power (5V or GND) while receiving data, it can die. Since each LED regenerates the signal for the next one, a dead first LED stops the whole chain. The data resistor protects against this.
* **All LEDs white at power-up** almost always means a loose data wire or a damaged LED 1.
* **Never solder or touch the wiring with USB connected.**
* **Insulate the joints** (hot glue, tape or heat shrink), especially near the metal footswitch terminals.
* **Power the LEDs from 5V, never from 3V3.** The 3.3 V regulator is already near its limit with Bluetooth on.

## Flashing the firmware

1. Install the **Arduino IDE** and, in *Boards Manager*, the **esp32** core (Espressif Systems).
2. In *Library Manager*, install **U8g2** (olikraus) and **Adafruit NeoPixel**.
3. Under **Tools**:
   * Board: **ESP32 Dev Module**
   * Partition Scheme: **Minimal SPIFFS (1.9MB APP with OTA)**
   * Erase All Flash Before Sketch Upload: **Disabled** (keeps your saved presets)
4. Open `firmware/pedaleira_controlador/pedaleira_controlador.ino` and click **Upload**. If it hangs on `Connecting.....`, hold the board's **BOOT** button until the upload starts.
5. After the first upload, later updates can be **wireless**: see the [Usage guide](USAGE.md#wireless-update).

Changing the *Partition Scheme* may erase saved presets. Do it before configuring your presets.
