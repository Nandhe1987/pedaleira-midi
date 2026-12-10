# Simulador do firmware

Compila o firmware real (`pedaleira_controlador.ino`) no computador, trocando as
bibliotecas do ESP32 (Bluetooth, LEDs, OLED, memória, Wi-Fi) por versões falsas
em `inc/`. Serve para testar a lógica dos pedais e o protocolo com o programa.

```bash
./compilar.sh
cd ../../software
FWSIM=../firmware/simulador/build/fwsim python -m pytest
```

O simulador lê comandos pela entrada padrão: `T <bytes hex>` (envia bytes pela
"USB"), `B <n>` (pisa no pedal n), `R <ms>` (passa o tempo), `REBOOT`, `Q`.
