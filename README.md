# Pedaleira MIDI

🇬🇧 [English](README.en.md) · 🇪🇸 [Español](README.es.md)

Controladora MIDI de **8 pedais com ESP32** para a **M-Vave Blackbox** (sem fio, via
Bluetooth) e para **DAWs e plugins no computador** (via USB). Vem com um programa
próprio para configurar tudo sem mexer no código.

![Programa Pedaleira MIDI](docs/img/programa.png)

## Recursos

* **8 footswitches:** 4 presets por banco e 4 blocos de efeito (FX, MOD, DELAY, REVERB).
* **80 presets em 20 bancos**, com navegação rápida por combinações de pedais e uma cor por banco.
* **LEDs RGB** mostram o preset ativo e os blocos ligados; **OLED** mostra o nome do preset.
* **Bluetooth direto na Blackbox**, sem celular nem computador no meio.
* **Modo PC:** a mesma pedaleira controla DAWs e plugins pela USB.
* **Atualização sem fio:** um firmware novo pode ser enviado pelo celular.
* **Programa Pedaleira MIDI** (Windows, Linux e Mac), em **português, inglês e espanhol**: ponte MIDI, editor de presets e de cores, monitor e backup.

## Documentação

| | |
|---|---|
| 🔧 [Guia de montagem](docs/MONTAGEM.md) | lista de materiais, ligações, dicas e gravação do firmware |
| 🎛️ [Guia de uso](docs/USO.md) | pedais, bancos, modos, atualização sem fio e uso com DAWs |
| 🔌 [Protocolo](docs/PROTOCOLO.md) | mensagens trocadas entre a pedaleira e o programa |
| 📝 [Histórico de versões](CHANGELOG.md) | o que mudou em cada versão |

## Estrutura do repositório

```
firmware/pedaleira_controlador/   firmware do ESP32 (Arduino IDE)
firmware/simulador/               compila o firmware no PC para testes
software/                         programa "Pedaleira MIDI" (Python + PySide6)
hardware/                         caixa e arquivos de montagem
docs/                             guias (português e inglês) e imagens
```

## Começo rápido

1. Monte o hardware seguindo o [Guia de montagem](docs/MONTAGEM.md).
2. Grave o firmware pela Arduino IDE (o passo a passo está no mesmo guia).
3. Ligue a pedaleira com a Blackbox ligada: ela conecta sozinha.
4. Para usar no computador ou configurar nomes e cores, baixe o **PedaleiraMIDI.exe** na página de [Releases](../../releases).

## Programa Pedaleira MIDI

* **Repassa o MIDI** da pedaleira para a DAW ou o plugin.
* Edita **nomes dos presets** (aparecem no OLED) e **quais blocos** cada um liga.
* Ajusta **brilho**, **cores dos bancos**, **números de CC** e o tempo das combinações.
* Faz **backup** e restauração em arquivo, e mostra **ao vivo** o preset e os blocos ativos.

**Windows:** o sistema não deixa um programa criar porta MIDI virtual. Instale uma vez o
**loopMIDI** (gratuito) e crie uma porta chamada **`Pedaleira MIDI`**: o programa a encontra
sozinho. No Linux e no Mac, o programa cria a porta sozinho.

| Pela USB | Mensagem |
|---|---|
| Presets | Program Change 0–79 |
| FX / MOD / DELAY / REVERB | CC 80 / 81 / 82 / 83 (127 liga, 0 desliga; configurável) |

## Desenvolvimento

```bash
cd software
pip install -r requirements-dev.txt
python run_pedaleira.py                         # abre o programa

../firmware/simulador/compilar.sh               # compila o firmware no PC
FWSIM=../firmware/simulador/build/fwsim python -m pytest
```

Os testes incluem a conversa real entre o programa e o firmware compilado no simulador.
O GitHub Actions roda os testes a cada envio e gera o `PedaleiraMIDI.exe`. Uma tag
`v*` publica a versão em *Releases*.

## Apoie o projeto

Se a pedaleira foi útil para você, considere fazer uma doação: use o botão **❤ Sponsor**
no topo desta página ou o botão **♥ Doar** dentro do programa. Toda ajuda mantém o
projeto vivo e financia novas funções.

## Licença

[MIT](LICENSE). M-Vave e Blackbox são marcas dos seus respectivos donos. Este projeto
é independente e não tem ligação com a M-Vave.
