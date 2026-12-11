# Pedaleira MIDI

🇧🇷 [Português](README.md) · 🇬🇧 [English](README.en.md)

Controladora MIDI de **8 pedales con ESP32** para la **M-Vave Blackbox** (inalámbrica, por
Bluetooth) y para **DAWs y plugins en la computadora** (por USB). Incluye un programa propio
para configurarlo todo sin tocar el código.

> "Pedaleira" significa "pedalera" en portugués. El programa está disponible en español,
> inglés y portugués; los mensajes de la pantalla OLED por ahora están en portugués.

![Programa Pedaleira MIDI](docs/img/programa.png)

## Características

* **8 footswitches:** 4 presets por banco y 4 bloques de efecto (FX, MOD, DELAY, REVERB).
* **80 presets en 20 bancos**, con navegación rápida por combinaciones de pedales y un color por banco.
* **LEDs RGB** muestran el preset activo y los bloques encendidos; la **OLED** muestra el nombre del preset.
* **Bluetooth directo a la Blackbox**, sin celular ni computadora en el medio.
* **Modo PC:** la misma pedalera controla DAWs y plugins por USB.
* **Actualización inalámbrica** del firmware desde el celular.
* **Programa Pedaleira MIDI** (Windows, Linux y macOS) en **español, inglés y portugués**: puente MIDI, editor de presets y colores, monitor y copia de seguridad.

## Documentación

Las guías detalladas están en portugués e inglés:

| | |
|---|---|
| 🔧 Guía de montaje | [Português](docs/MONTAGEM.md) · [English](docs/en/ASSEMBLY.md) — lista de materiales, conexiones y grabación del firmware |
| 🎛️ Guía de uso | [Português](docs/USO.md) · [English](docs/en/USAGE.md) — pedales, bancos, modos y uso con DAWs |
| 📝 [Historial de versiones](CHANGELOG.md) | qué cambió en cada versión |

## Inicio rápido

1. Arma el hardware siguiendo la guía de montaje.
2. Graba el firmware con el Arduino IDE (los pasos están en la misma guía).
3. Enciende la pedalera con la Blackbox encendida: se conecta sola.
4. Para usarla con la computadora o configurar nombres y colores, descarga **PedaleiraMIDI.exe** en [Releases](../../releases).

## Pedales

| Pedales | Función |
|---|---|
| SW1–SW4 (abajo) | presets 1–4 del banco actual |
| SW5–SW8 (arriba) | enciende/apaga FX, MOD, DELAY, REVERB |
| SW1+SW5 / SW2+SW6 / SW3+SW7 | página de bancos 1–8 / 9–16 / 17–20 |
| SW4+SW8 | salta 5 bancos (1 → 6 → 11 → 16 → 1) |
| Mantener el preset activo 3 s | guarda qué bloques se encienden en ese preset |

**Al encender:** normal = modo **Blackbox**; manteniendo **SW4** = modo **PC** (solo USB);
manteniendo **SW1** = **actualización inalámbrica** (red `Pedaleira-Update`, contraseña `12345678`, abre `192.168.4.1`).

## Programa Pedaleira MIDI

* **Reenvía el MIDI** de la pedalera a la DAW o al plugin.
* Edita los **nombres de los presets** (se ven en la OLED) y **qué bloques** enciende cada uno.
* Ajusta **brillo**, **colores de los bancos**, **números de CC** y el tiempo de las combinaciones.
* Hace **copia de seguridad** y muestra **en vivo** el preset y los bloques activos.

**Windows:** el sistema no permite que un programa cree un puerto MIDI virtual. Instala una vez
**loopMIDI** (gratuito) y crea un puerto llamado **`Pedaleira MIDI`**: el programa lo encuentra solo.
En Linux y macOS el programa crea el puerto por sí mismo.

| Por USB | Mensaje |
|---|---|
| Presets | Program Change 0–79 |
| FX / MOD / DELAY / REVERB | CC 80 / 81 / 82 / 83 (127 enciende, 0 apaga; configurable) |

## Apoya el proyecto

Si la pedalera te resultó útil, considera hacer una donación: usa el botón **❤ Sponsor** arriba
en esta página o el botón **♥ Donar** dentro del programa. Toda ayuda mantiene vivo el proyecto
y financia nuevas funciones.

## Licencia

[MIT](LICENSE). M-Vave y Blackbox son marcas de sus respectivos dueños. Este proyecto es
independiente y no tiene relación con M-Vave.
