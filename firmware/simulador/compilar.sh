#!/usr/bin/env bash
# Compila o firmware da pedaleira no PC (Linux/Mac), com bibliotecas falsas,
# para testar a lógica e o protocolo sem o ESP32. Gera ./build/fwsim
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
sed 's/strnlen(/strnlen_s(/' ../pedaleira_controlador/pedaleira_controlador.ino > build/fw.cpp
g++ -std=gnu++17 -O1 -Wall -Wno-unused -Wno-format-truncation -Iinc -Ibuild simulador.cpp -o build/fwsim
echo "OK: $(pwd)/build/fwsim"
