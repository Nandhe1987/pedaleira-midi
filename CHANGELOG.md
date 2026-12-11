# Histórico de versões / Changelog

## [1.1.0] — 2026-12

### Programa Pedaleira MIDI
- Idiomas: português, inglês e espanhol, com troca na hora pelo seletor 🌐 (abre no idioma do sistema).
- Botão **♥ Doar** (PayPal) e janela **Sobre**.
- A ponte repassa para a DAW só mensagens de preset e efeito (ignora ruído da USB).
- Não trava em computadores sem sistema de MIDI: só avisa que a saída está indisponível.

### Projeto
- README em espanhol.

## [1.0.0] — 2026-12

Primeira versão pública. / First public release.

### Firmware
- Controle da M-Vave Blackbox por BLE-MIDI nativo, sem celular nem computador no meio.
- Mapa real de CCs da Blackbox v23 (CC 0 FX, 1 AMP, 2 MOD, 3 DELAY, 4 REVERB, 5 CAB) e comando em pulso (127 + 0).
- 80 presets em 20 bancos: páginas (SW1+SW5, SW2+SW6, SW3+SW7) e salto de 5 bancos (SW4+SW8), com banco em espera.
- Cor por banco, LEDs que se corrigem sozinhos e memória do estado dos blocos por preset (segurar 3 s).
- Sincronização com a Blackbox ao conectar.
- Modo PC (ligar segurando o SW4): MIDI só pela USB, com presets salvos à parte.
- Saída USB padrão para DAWs e plugins (CC 80–83, 127 liga / 0 desliga).
- Atualização sem fio pelo navegador (ligar segurando o SW1).
- Protocolo SysEx com o programa: nomes dos presets no OLED, cores, brilho e CCs configuráveis.

### Programa Pedaleira MIDI
- Ponte MIDI USB → porta MIDI (loopMIDI no Windows; porta virtual no Linux e no Mac).
- Editor de presets (nomes e blocos), configurações, monitor MIDI, painel ao vivo e backup.
- Executável para Windows gerado automaticamente pelo GitHub Actions.
