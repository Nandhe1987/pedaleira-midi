"""Traduções do programa (português, inglês e espanhol).

Uso: ``t("chave", nome=valor)``. Para adicionar um idioma, inclua o código em
IDIOMAS e um texto para ele em cada chave de TEXTOS (o teste
tests/test_i18n.py confere se nada ficou faltando).
"""
from __future__ import annotations

IDIOMAS = {"pt": "Português", "en": "English", "es": "Español"}
PADRAO = "en"

_atual = "pt"

TEXTOS: dict[str, dict[str, str]] = {
    # ---------------------------------------------------------------- topo
    "topo.idioma_tip": {"pt": "Idioma do programa", "en": "App language", "es": "Idioma del programa"},
    "topo.doar": {"pt": "♥  Doar", "en": "♥  Donate", "es": "♥  Donar"},
    "topo.doar_tip": {"pt": "Gostou do projeto? Ajude com uma doação pelo PayPal.",
                      "en": "Like the project? Support it with a PayPal donation.",
                      "es": "¿Te gusta el proyecto? Apóyalo con una donación por PayPal."},
    "topo.sobre": {"pt": "Sobre", "en": "About", "es": "Acerca de"},
    "sobre.texto": {
        "pt": "<h3>Pedaleira MIDI {versao}</h3><p>Ponte MIDI e editor para a controladora "
              "ESP32 (M-Vave Blackbox e DAWs).</p><p>Projeto: <a href='{projeto}'>{projeto}</a></p>"
              "<p>Licença MIT. M-Vave e Blackbox são marcas dos seus donos; este projeto é independente.</p>",
        "en": "<h3>Pedaleira MIDI {versao}</h3><p>MIDI bridge and editor for the ESP32 foot "
              "controller (M-Vave Blackbox and DAWs).</p><p>Project: <a href='{projeto}'>{projeto}</a></p>"
              "<p>MIT License. M-Vave and Blackbox are trademarks of their owners; this is an independent project.</p>",
        "es": "<h3>Pedaleira MIDI {versao}</h3><p>Puente MIDI y editor para la controladora "
              "ESP32 (M-Vave Blackbox y DAWs).</p><p>Proyecto: <a href='{projeto}'>{projeto}</a></p>"
              "<p>Licencia MIT. M-Vave y Blackbox son marcas de sus dueños; este proyecto es independiente.</p>"},

    # ---------------------------------------------------------------- conexão
    "conexao.titulo": {"pt": "Conexão", "en": "Connection", "es": "Conexión"},
    "conexao.pedaleira": {"pt": "Pedaleira (USB):", "en": "Controller (USB):", "es": "Pedalera (USB):"},
    "conexao.atualizar_tip": {"pt": "Procurar portas de novo", "en": "Search ports again",
                              "es": "Buscar puertos de nuevo"},
    "conexao.conectar": {"pt": "Conectar", "en": "Connect", "es": "Conectar"},
    "conexao.desconectar": {"pt": "Desconectar", "en": "Disconnect", "es": "Desconectar"},
    "conexao.saida_midi": {"pt": "Saída MIDI (para a DAW):", "en": "MIDI output (to your DAW):",
                           "es": "Salida MIDI (para la DAW):"},
    "serial.provavel": {"pt": "  (provável ESP32)", "en": "  (likely ESP32)", "es": "  (probablemente ESP32)"},
    "serial.nenhuma": {"pt": "Nenhuma porta encontrada — ligue a pedaleira na USB",
                       "en": "No port found — plug the controller into USB",
                       "es": "Ningún puerto encontrado — conecta la pedalera por USB"},

    # ---------------------------------------------------------------- MIDI
    "midi.indisponivel": {"pt": "Saída MIDI indisponível ({motivo})", "en": "MIDI output unavailable ({motivo})",
                          "es": "Salida MIDI no disponible ({motivo})"},
    "midi.nao_repassar": {"pt": "— não repassar MIDI —", "en": "— don't forward MIDI —",
                          "es": "— no reenviar MIDI —"},
    "midi.criar_virtual": {"pt": "Criar porta virtual \"{nome}\"", "en": "Create virtual port \"{nome}\"",
                           "es": "Crear puerto virtual \"{nome}\""},
    "midi.dica_windows": {
        "pt": "No Windows, instale o <b>loopMIDI</b> (gratuito), crie uma porta chamada "
              "<b>Pedaleira MIDI</b> e clique em ↻. Na DAW, escolha essa mesma porta como entrada MIDI.",
        "en": "On Windows, install <b>loopMIDI</b> (free), create a port named <b>Pedaleira MIDI</b> "
              "and click ↻. In your DAW, pick that same port as MIDI input.",
        "es": "En Windows, instala <b>loopMIDI</b> (gratuito), crea un puerto llamado "
              "<b>Pedaleira MIDI</b> y haz clic en ↻. En la DAW, elige ese mismo puerto como entrada MIDI."},
    "midi.dica_geral": {
        "pt": "Na DAW ou no plugin, escolha esta porta como entrada MIDI e use o <b>MIDI Learn</b>.",
        "en": "In your DAW or plugin, pick this port as MIDI input and use <b>MIDI Learn</b>.",
        "es": "En la DAW o el plugin, elige este puerto como entrada MIDI y usa <b>MIDI Learn</b>."},
    "midi.erro_titulo": {"pt": "Saída MIDI", "en": "MIDI output", "es": "Salida MIDI"},
    "midi.erro_abrir": {"pt": "Não consegui abrir a porta MIDI:\n{erro}", "en": "Couldn't open the MIDI port:\n{erro}",
                        "es": "No pude abrir el puerto MIDI:\n{erro}"},
    "midi.pc": {"pt": "Program Change {n}  (preset {p})  canal {c}", "en": "Program Change {n}  (preset {p})  channel {c}",
                "es": "Program Change {n}  (preset {p})  canal {c}"},
    "midi.cc": {"pt": "Control Change {n} = {v}  canal {c}", "en": "Control Change {n} = {v}  channel {c}",
                "es": "Control Change {n} = {v}  canal {c}"},

    # ---------------------------------------------------------------- ao vivo
    "aovivo.titulo": {"pt": "Agora na pedaleira", "en": "Now on the controller", "es": "Ahora en la pedalera"},
    "aovivo.escolhendo": {"pt": "(escolhendo banco…)", "en": "(choosing bank…)", "es": "(eligiendo banco…)"},
    "aovivo.espera": {"pt": "(banco {n} em espera)", "en": "(bank {n} pending)", "es": "(banco {n} en espera)"},
    "aovivo.modo_pc": {"pt": "Modo PC (USB)", "en": "PC mode (USB)", "es": "Modo PC (USB)"},
    "aovivo.conectada": {"pt": "Blackbox: conectada", "en": "Blackbox: connected", "es": "Blackbox: conectada"},
    "aovivo.procurando": {"pt": "Blackbox: procurando…", "en": "Blackbox: searching…", "es": "Blackbox: buscando…"},

    # ---------------------------------------------------------------- abas
    "abas.presets": {"pt": "Presets", "en": "Presets", "es": "Presets"},
    "abas.config": {"pt": "Configurações", "en": "Settings", "es": "Ajustes"},
    "abas.monitor": {"pt": "Monitor MIDI", "en": "MIDI monitor", "es": "Monitor MIDI"},
    "abas.backup": {"pt": "Backup", "en": "Backup", "es": "Copia de seguridad"},

    # ---------------------------------------------------------------- presets
    "presets.conjunto": {"pt": "Conjunto:", "en": "Set:", "es": "Conjunto:"},
    "conj.blackbox": {"pt": "Blackbox (Bluetooth)", "en": "Blackbox (Bluetooth)", "es": "Blackbox (Bluetooth)"},
    "conj.pc": {"pt": "Computador (modo PC)", "en": "Computer (PC mode)", "es": "Computadora (modo PC)"},
    "presets.ler": {"pt": "Ler da pedaleira", "en": "Read from controller", "es": "Leer de la pedalera"},
    "presets.enviar": {"pt": "Enviar alterações", "en": "Send changes", "es": "Enviar cambios"},
    "presets.enviar_n": {"pt": "Enviar alterações ({n})", "en": "Send changes ({n})", "es": "Enviar cambios ({n})"},
    "presets.dica": {
        "pt": "Dê dois cliques no nome para editar (até 16 letras, sem acentos). Marque os blocos que "
              "ficam ligados em cada preset. As alterações só vão para a pedaleira quando você clicar em "
              "<b>Enviar alterações</b>.",
        "en": "Double-click a name to edit it (up to 16 characters, no accents). Tick the blocks that are "
              "on in each preset. Changes only go to the controller when you click <b>Send changes</b>.",
        "es": "Haz doble clic en el nombre para editarlo (hasta 16 letras, sin acentos). Marca los bloques "
              "que quedan encendidos en cada preset. Los cambios solo van a la pedalera cuando haces clic en "
              "<b>Enviar cambios</b>."},
    "col.banco": {"pt": "Banco", "en": "Bank", "es": "Banco"},
    "col.pedal": {"pt": "Pedal", "en": "Switch", "es": "Pedal"},
    "col.preset": {"pt": "Preset", "en": "Preset", "es": "Preset"},
    "col.nome": {"pt": "Nome", "en": "Name", "es": "Nombre"},
    "presets.alterado_tip": {"pt": "Alterado — ainda não enviado", "en": "Changed — not sent yet",
                             "es": "Modificado — aún no enviado"},
    "presets.nada": {"pt": "Nenhuma alteração para enviar.", "en": "No changes to send.",
                     "es": "No hay cambios para enviar."},

    # ---------------------------------------------------------------- tarefas
    "tarefa.lendo": {"pt": "Lendo presets…", "en": "Reading presets…", "es": "Leyendo presets…"},
    "tarefa.enviando_presets": {"pt": "Enviando presets…", "en": "Sending presets…", "es": "Enviando presets…"},
    "tarefa.enviando_config": {"pt": "Enviando configurações…", "en": "Sending settings…", "es": "Enviando ajustes…"},
    "tarefa.restaurando": {"pt": "Restaurando backup…", "en": "Restoring backup…", "es": "Restaurando copia…"},
    "tarefa.pronto": {"pt": "✔ pronto", "en": "✔ done", "es": "✔ listo"},

    # ---------------------------------------------------------------- configurações
    "config.leds": {"pt": "LEDs e pedais", "en": "LEDs and switches", "es": "LEDs y pedales"},
    "config.brilho": {"pt": "Brilho dos LEDs:", "en": "LED brightness:", "es": "Brillo de los LEDs:"},
    "config.janela": {"pt": "Tempo das combinações:", "en": "Combo timing:", "es": "Tiempo de combinaciones:"},
    "config.janela_tip": {"pt": "Tempo para apertar dois pedais juntos (combinações de banco).",
                          "en": "Time window for pressing two switches together (bank combos).",
                          "es": "Tiempo para pisar dos pedales juntos (combinaciones de banco)."},
    "config.ccs": {"pt": "Números de CC dos blocos", "en": "Block CC numbers", "es": "Números de CC de los bloques"},
    "config.usb": {"pt": "<b>USB (computador)</b>", "en": "<b>USB (computer)</b>", "es": "<b>USB (computadora)</b>"},
    "config.ble": {"pt": "<b>Bluetooth (Blackbox)</b>", "en": "<b>Bluetooth (Blackbox)</b>",
                   "es": "<b>Bluetooth (Blackbox)</b>"},
    "config.aviso": {
        "pt": "Na USB, evite o CC 0 (as DAWs usam como Bank Select). Na Blackbox v23, nunca use o CC 20 "
              "(derruba o Bluetooth dela).",
        "en": "On USB, avoid CC 0 (DAWs treat it as Bank Select). On the Blackbox v23, never use CC 20 "
              "(it crashes its Bluetooth).",
        "es": "En USB, evita el CC 0 (las DAWs lo usan como Bank Select). En la Blackbox v23, nunca uses el "
              "CC 20 (tumba su Bluetooth)."},
    "config.cores": {"pt": "Cores dos bancos (repetem a cada 8 bancos)", "en": "Bank colors (repeat every 8 banks)",
                     "es": "Colores de los bancos (se repiten cada 8 bancos)"},
    "config.bancos": {"pt": "Bancos {lista}", "en": "Banks {lista}", "es": "Bancos {lista}"},
    "config.cor_titulo": {"pt": "Cor do banco", "en": "Bank color", "es": "Color del banco"},
    "config.padrao": {"pt": "Restaurar padrões", "en": "Restore defaults", "es": "Restaurar valores originales"},
    "config.enviar": {"pt": "Enviar para a pedaleira", "en": "Send to controller", "es": "Enviar a la pedalera"},
    "config.atencao": {"pt": "Atenção", "en": "Warning", "es": "Atención"},
    "config.cc20": {"pt": "O CC 20 derruba o Bluetooth da Blackbox v23. Enviar mesmo assim?",
                    "en": "CC 20 crashes the Blackbox v23 Bluetooth. Send anyway?",
                    "es": "El CC 20 tumba el Bluetooth de la Blackbox v23. ¿Enviar de todos modos?"},

    # ---------------------------------------------------------------- monitor
    "monitor.titulo": {"pt": "Mensagens MIDI que a pedaleira enviou para a DAW:",
                       "en": "MIDI messages the controller sent to the DAW:",
                       "es": "Mensajes MIDI que la pedalera envió a la DAW:"},
    "monitor.limpar": {"pt": "Limpar", "en": "Clear", "es": "Limpiar"},
    "monitor.sem_saida": {"pt": "  (sem saída MIDI)", "en": "  (no MIDI output)", "es": "  (sin salida MIDI)"},

    # ---------------------------------------------------------------- backup
    "backup.texto": {
        "pt": "<p>O backup guarda num arquivo <b>todas as configurações</b> e os <b>dois conjuntos de "
              "presets</b> (nomes e blocos), para restaurar depois ou passar para outra pedaleira.</p>"
              "<p>Ao <b>abrir</b> um backup, os dados aparecem no programa e são enviados para a pedaleira "
              "conectada.</p>",
        "en": "<p>A backup saves <b>all settings</b> and <b>both preset sets</b> (names and blocks) to a "
              "file, to restore later or move to another controller.</p><p>When you <b>open</b> a backup, "
              "its data shows up in the app and is sent to the connected controller.</p>",
        "es": "<p>La copia guarda en un archivo <b>todos los ajustes</b> y los <b>dos conjuntos de "
              "presets</b> (nombres y bloques), para restaurarlos después o pasarlos a otra pedalera.</p>"
              "<p>Al <b>abrir</b> una copia, los datos aparecen en el programa y se envían a la pedalera "
              "conectada.</p>"},
    "backup.salvar": {"pt": "Salvar backup…", "en": "Save backup…", "es": "Guardar copia…"},
    "backup.abrir": {"pt": "Abrir backup…", "en": "Open backup…", "es": "Abrir copia…"},
    "backup.filtro": {"pt": "Backup da pedaleira (*.json)", "en": "Controller backup (*.json)",
                      "es": "Copia de la pedalera (*.json)"},
    "backup.espere": {"pt": "Espere terminar a leitura da pedaleira.", "en": "Wait until the controller is read.",
                      "es": "Espera a que termine la lectura de la pedalera."},
    "backup.salvo": {"pt": "Backup salvo em {caminho}", "en": "Backup saved to {caminho}",
                     "es": "Copia guardada en {caminho}"},
    "backup.erro_ler": {"pt": "Não consegui ler o arquivo:\n{erro}", "en": "Couldn't read the file:\n{erro}",
                        "es": "No pude leer el archivo:\n{erro}"},
    "backup.confirmar": {
        "pt": "Enviar este backup para a pedaleira agora? Isso substitui as configurações e presets atuais dela.",
        "en": "Send this backup to the controller now? This replaces its current settings and presets.",
        "es": "¿Enviar esta copia a la pedalera ahora? Esto reemplaza sus ajustes y presets actuales."},

    # ---------------------------------------------------------------- pedaleira / rodapé
    "pedaleira.titulo": {"pt": "Pedaleira", "en": "Controller", "es": "Pedalera"},
    "pedaleira.ligue": {"pt": "Ligue a pedaleira na USB e clique em ↻.", "en": "Plug the controller into USB and click ↻.",
                        "es": "Conecta la pedalera por USB y haz clic en ↻."},
    "pedaleira.erro_abrir": {
        "pt": "Não consegui abrir {porta}:\n{erro}\n\nFeche outros programas que usem essa porta "
              "(Arduino IDE, Hairless...).",
        "en": "Couldn't open {porta}:\n{erro}\n\nClose other programs using that port (Arduino IDE, Hairless...).",
        "es": "No pude abrir {porta}:\n{erro}\n\nCierra otros programas que usen ese puerto "
              "(Arduino IDE, Hairless...)."},
    "pedaleira.nao_respondeu": {
        "pt": "A porta abriu, mas a pedaleira não respondeu.\n\nConfira se escolheu a porta certa e se o "
              "firmware da pedaleira é a versão 1.0 ou mais nova.",
        "en": "The port opened, but the controller didn't answer.\n\nCheck that you picked the right port and "
              "that the controller firmware is version 1.0 or newer.",
        "es": "El puerto se abrió, pero la pedalera no respondió.\n\nRevisa que elegiste el puerto correcto y "
              "que el firmware de la pedalera es la versión 1.0 o más nueva."},
    "rodape.desconectado": {"pt": "Desconectado", "en": "Disconnected", "es": "Desconectado"},
    "rodape.conectando": {"pt": "Conectando em {porta}…", "en": "Connecting to {porta}…", "es": "Conectando a {porta}…"},
    "rodape.conectado": {"pt": "Conectado — firmware {fw}, {modo}", "en": "Connected — firmware {fw}, {modo}",
                         "es": "Conectado — firmware {fw}, {modo}"},
    "modo.pc": {"pt": "modo PC", "en": "PC mode", "es": "modo PC"},
    "modo.blackbox": {"pt": "modo Blackbox", "en": "Blackbox mode", "es": "modo Blackbox"},
    "rodape.nak": {"pt": "A pedaleira recusou o comando {cmd} (erro {erro})",
                   "en": "The controller rejected command {cmd} (error {erro})",
                   "es": "La pedalera rechazó el comando {cmd} (error {erro})"},
    "erro.conexao_perdida": {"pt": "Conexão perdida: {detalhe}", "en": "Connection lost: {detalhe}",
                             "es": "Conexión perdida: {detalhe}"},
    "erro.sem_resposta": {"pt": "Sem resposta da pedaleira (comando {detalhe})",
                          "en": "No answer from the controller (command {detalhe})",
                          "es": "Sin respuesta de la pedalera (comando {detalhe})"},
    "erro.falha_envio": {"pt": "Falha ao enviar: {detalhe}", "en": "Send failed: {detalhe}",
                         "es": "Error al enviar: {detalhe}"},
    "sair.titulo": {"pt": "Sair", "en": "Quit", "es": "Salir"},
    "sair.msg": {"pt": "Há alterações de presets que não foram enviadas. Sair mesmo assim?",
                 "en": "Some preset changes were not sent. Quit anyway?",
                 "es": "Hay cambios de presets sin enviar. ¿Salir de todos modos?"},
}


def definir(idioma: str) -> None:
    global _atual
    _atual = idioma if idioma in IDIOMAS else PADRAO


def atual() -> str:
    return _atual


def do_sistema(nome_locale: str) -> str:
    """Escolhe o idioma a partir do locale do sistema (ex.: 'pt_BR' -> 'pt')."""
    cod = (nome_locale or "")[:2].lower()
    return cod if cod in IDIOMAS else PADRAO


def t(chave: str, **valores) -> str:
    textos = TEXTOS[chave]
    texto = textos.get(_atual) or textos["pt"]
    return texto.format(**valores) if valores else texto
