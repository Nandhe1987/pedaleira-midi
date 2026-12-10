"""Janela principal do programa Pedaleira MIDI."""
from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import QObject, QSettings, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QIcon, QPalette
from PySide6.QtWidgets import (
    QApplication, QColorDialog, QComboBox, QFileDialog, QFormLayout, QGridLayout,
    QGroupBox, QHBoxLayout, QHeaderView, QLabel, QMainWindow, QMessageBox, QPlainTextEdit,
    QProgressBar, QPushButton, QSlider, QSpinBox, QTableWidget, QTableWidgetItem, QTabWidget,
    QVBoxLayout, QWidget,
)

from .. import __version__, backup, midi_out
from .. import protocol as P
from ..device import Pedaleira, abrir_serial, listar_portas

NUM_PRESETS = 80
CONJ_NOMES = {P.CONJ_BLACKBOX: "Blackbox (Bluetooth)", P.CONJ_PC: "Computador (modo PC)"}
COR_LIGADO = "#2ee676"


class _Ponte(QObject):
    """Leva os avisos da thread da serial para a thread da interface."""
    evento = Signal(object)
    midi = Signal(bytes)
    erro = Signal(str)


class BotaoCor(QPushButton):
    def __init__(self, texto: str) -> None:
        super().__init__(texto)
        self.cor = QColor(0, 0, 0)
        self.clicked.connect(self._escolher)
        self.setMinimumHeight(34)

    def definir(self, rgb: tuple[int, int, int]) -> None:
        self.cor = QColor(*rgb)
        texto = "#000" if self.cor.lightness() > 140 else "#fff"
        self.setStyleSheet(f"background:{self.cor.name()}; color:{texto}; border-radius:6px; font-weight:600;")

    def rgb(self) -> tuple[int, int, int]:
        return (self.cor.red(), self.cor.green(), self.cor.blue())

    def _escolher(self) -> None:
        c = QColorDialog.getColor(self.cor, self, "Cor do banco")
        if c.isValid():
            self.definir((c.red(), c.green(), c.blue()))


class JanelaPrincipal(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(f"Pedaleira MIDI {__version__}")
        self.resize(980, 720)
        self.cfg = QSettings("PedaleiraMIDI", "PedaleiraMIDI")

        self.ped: Pedaleira | None = None
        self.saida: midi_out.SaidaMidi | None = None
        self.info: P.Info | None = None
        self.config = P.Config()
        self.presets: dict[int, list[P.Preset]] = {
            c: [P.Preset(c, i) for i in range(NUM_PRESETS)] for c in (P.CONJ_BLACKBOX, P.CONJ_PC)}
        self.alterados: dict[int, set[int]] = {P.CONJ_BLACKBOX: set(), P.CONJ_PC: set()}
        self.status: P.Status | None = None
        self._preenchendo = False
        self._tarefa_total = 0
        self._tentativas_ping = 0

        self.ponte = _Ponte()
        self.ponte.evento.connect(self._ao_evento)
        self.ponte.midi.connect(self._ao_midi_monitor)
        self.ponte.erro.connect(self._ao_erro)

        central = QWidget()
        lay = QVBoxLayout(central)
        lay.addWidget(self._montar_conexao())
        lay.addWidget(self._montar_ao_vivo())
        self.abas = QTabWidget()
        self.abas.addTab(self._montar_presets(), "Presets")
        self.abas.addTab(self._montar_config(), "Configurações")
        self.abas.addTab(self._montar_monitor(), "Monitor MIDI")
        self.abas.addTab(self._montar_backup(), "Backup")
        lay.addWidget(self.abas, 1)
        self.setCentralWidget(central)

        self.lbl_rodape = QLabel("Desconectado")
        self.statusBar().addWidget(self.lbl_rodape, 1)

        self.timer_progresso = QTimer(self, interval=100, timeout=self._atualizar_progresso)
        self.timer_ping = QTimer(self, interval=1500, timeout=self._repetir_ping)

        self._atualizar_portas_serial()
        self._atualizar_portas_midi()
        self._habilitar(False)

    # ================================================================= montagem
    def _montar_conexao(self) -> QGroupBox:
        g = QGroupBox("Conexão")
        grid = QGridLayout(g)

        grid.addWidget(QLabel("Pedaleira (USB):"), 0, 0)
        self.cb_serial = QComboBox()
        self.cb_serial.setMinimumWidth(320)
        grid.addWidget(self.cb_serial, 0, 1)
        b = QPushButton("↻")
        b.setToolTip("Procurar portas de novo")
        b.setFixedWidth(36)
        b.clicked.connect(self._atualizar_portas_serial)
        grid.addWidget(b, 0, 2)
        self.bt_conectar = QPushButton("Conectar")
        self.bt_conectar.setMinimumWidth(130)
        self.bt_conectar.clicked.connect(self._alternar_conexao)
        grid.addWidget(self.bt_conectar, 0, 3)

        grid.addWidget(QLabel("Saída MIDI (para a DAW):"), 1, 0)
        self.cb_midi = QComboBox()
        self.cb_midi.currentIndexChanged.connect(self._escolher_midi)
        grid.addWidget(self.cb_midi, 1, 1)
        b2 = QPushButton("↻")
        b2.setFixedWidth(36)
        b2.setToolTip("Procurar portas MIDI de novo")
        b2.clicked.connect(self._atualizar_portas_midi)
        grid.addWidget(b2, 1, 2)
        self.lbl_midi = QLabel("")
        self.lbl_midi.setWordWrap(True)
        self.lbl_midi.setStyleSheet("color:#8b93a5;")
        grid.addWidget(self.lbl_midi, 2, 1, 1, 3)
        grid.setColumnStretch(1, 1)
        return g

    def _montar_ao_vivo(self) -> QGroupBox:
        g = QGroupBox("Agora na pedaleira")
        h = QHBoxLayout(g)
        self.lbl_preset = QLabel("—")
        f = QFont(); f.setPointSize(20); f.setBold(True)
        self.lbl_preset.setFont(f)
        h.addWidget(self.lbl_preset, 1)
        self.lbl_blocos = []
        for nome in P.BLOCOS:
            l = QLabel(nome)
            l.setAlignment(Qt.AlignCenter)
            l.setFixedSize(78, 34)
            self.lbl_blocos.append(l)
            h.addWidget(l)
        self.lbl_modo = QLabel("")
        self.lbl_modo.setMinimumWidth(170)
        self.lbl_modo.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        h.addWidget(self.lbl_modo)
        self._pintar_blocos(0)
        return g

    def _montar_presets(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        h = QHBoxLayout()
        h.addWidget(QLabel("Conjunto:"))
        self.cb_conj = QComboBox()
        for c, nome in CONJ_NOMES.items():
            self.cb_conj.addItem(nome, c)
        self.cb_conj.currentIndexChanged.connect(self._preencher_tabela)
        h.addWidget(self.cb_conj)
        h.addStretch(1)
        self.bt_ler_presets = QPushButton("Ler da pedaleira")
        self.bt_ler_presets.clicked.connect(lambda: self._ler_presets(self._conj()))
        h.addWidget(self.bt_ler_presets)
        self.bt_enviar_presets = QPushButton("Enviar alterações")
        self.bt_enviar_presets.clicked.connect(self._enviar_presets)
        h.addWidget(self.bt_enviar_presets)
        v.addLayout(h)

        dica = QLabel("Dê dois cliques no nome para editar (até 16 letras, sem acentos). "
                      "Marque os blocos que ficam ligados em cada preset. As alterações "
                      "só vão para a pedaleira quando você clicar em <b>Enviar alterações</b>.")
        dica.setWordWrap(True)
        dica.setStyleSheet("color:#8b93a5;")
        v.addWidget(dica)

        self.tabela = QTableWidget(NUM_PRESETS, 4 + len(P.BLOCOS))
        self.tabela.setHorizontalHeaderLabels(["Banco", "Pedal", "Preset", "Nome", *P.BLOCOS])
        self.tabela.verticalHeader().setVisible(False)
        hh = self.tabela.horizontalHeader()
        hh.setSectionResizeMode(QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(3, QHeaderView.Stretch)
        self.tabela.setStyleSheet(
            "QTableWidget::item:selected { background:#1f3b52; color:#ffffff; }"
            "QTableWidget { gridline-color:#2a2f3a; }")
        self.tabela.itemChanged.connect(self._ao_editar_item)
        v.addWidget(self.tabela, 1)

        self.progresso = QProgressBar()
        self.progresso.setVisible(False)
        v.addWidget(self.progresso)
        self._preencher_tabela()
        return w

    def _montar_config(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)

        g1 = QGroupBox("LEDs e pedais")
        f1 = QFormLayout(g1)
        hb = QHBoxLayout()
        self.sl_brilho = QSlider(Qt.Horizontal)
        self.sl_brilho.setRange(5, 255)
        self.sp_brilho = QSpinBox()
        self.sp_brilho.setRange(5, 255)
        self.sl_brilho.valueChanged.connect(self.sp_brilho.setValue)
        self.sp_brilho.valueChanged.connect(self.sl_brilho.setValue)
        hb.addWidget(self.sl_brilho, 1)
        hb.addWidget(self.sp_brilho)
        f1.addRow("Brilho dos LEDs:", hb)
        self.sp_janela = QSpinBox()
        self.sp_janela.setRange(30, 500)
        self.sp_janela.setSingleStep(10)
        self.sp_janela.setSuffix(" ms")
        self.sp_janela.setToolTip("Tempo para apertar dois pedais juntos (combinações de banco).")
        f1.addRow("Tempo das combinações:", self.sp_janela)
        v.addWidget(g1)

        g2 = QGroupBox("Números de CC dos blocos")
        gr = QGridLayout(g2)
        gr.addWidget(QLabel("<b>USB (computador)</b>"), 0, 1)
        gr.addWidget(QLabel("<b>Bluetooth (Blackbox)</b>"), 0, 2)
        self.sp_cc_usb, self.sp_cc_ble = [], []
        for i, nome in enumerate(P.BLOCOS):
            gr.addWidget(QLabel(nome), i + 1, 0)
            a, b = QSpinBox(), QSpinBox()
            a.setRange(0, 127); b.setRange(0, 127)
            gr.addWidget(a, i + 1, 1); gr.addWidget(b, i + 1, 2)
            self.sp_cc_usb.append(a); self.sp_cc_ble.append(b)
        aviso = QLabel("Na USB, evite o CC 0 (as DAWs usam como Bank Select). "
                       "Na Blackbox v23, nunca use o CC 20 (derruba o Bluetooth dela).")
        aviso.setWordWrap(True)
        aviso.setStyleSheet("color:#8b93a5;")
        gr.addWidget(aviso, 5, 0, 1, 3)
        v.addWidget(g2)

        g3 = QGroupBox("Cores dos bancos (repetem a cada 8 bancos)")
        gc = QGridLayout(g3)
        self.bt_cores = []
        for k in range(8):
            b = BotaoCor(f"Bancos {k + 1}, {k + 9}, {k + 17}" if k < 4 else f"Bancos {k + 1}, {k + 9}")
            gc.addWidget(b, k // 4, k % 4)
            self.bt_cores.append(b)
        v.addWidget(g3)

        h = QHBoxLayout()
        b_padrao = QPushButton("Restaurar padrões")
        b_padrao.clicked.connect(lambda: self._mostrar_config(P.Config()))
        h.addWidget(b_padrao)
        h.addStretch(1)
        self.bt_ler_config = QPushButton("Ler da pedaleira")
        self.bt_ler_config.clicked.connect(lambda: self.ped and self.ped.ler_config())
        h.addWidget(self.bt_ler_config)
        self.bt_enviar_config = QPushButton("Enviar para a pedaleira")
        self.bt_enviar_config.clicked.connect(self._enviar_config)
        h.addWidget(self.bt_enviar_config)
        v.addLayout(h)
        v.addStretch(1)
        self._mostrar_config(self.config)
        return w

    def _montar_monitor(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        h = QHBoxLayout()
        h.addWidget(QLabel("Mensagens MIDI que a pedaleira enviou para a DAW:"))
        h.addStretch(1)
        b = QPushButton("Limpar")
        h.addWidget(b)
        v.addLayout(h)
        self.monitor = QPlainTextEdit()
        self.monitor.setReadOnly(True)
        self.monitor.setMaximumBlockCount(2000)
        self.monitor.setFont(QFont("Consolas" if sys.platform.startswith("win") else "Monospace", 10))
        b.clicked.connect(self.monitor.clear)
        v.addWidget(self.monitor, 1)
        return w

    def _montar_backup(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        t = QLabel(
            "<p>O backup guarda num arquivo <b>todas as configurações</b> e os <b>dois conjuntos "
            "de presets</b> (nomes e blocos), para restaurar depois ou passar para outra pedaleira.</p>"
            "<p>Ao <b>abrir</b> um backup, os dados aparecem no programa e são enviados para a "
            "pedaleira conectada.</p>")
        t.setWordWrap(True)
        v.addWidget(t)
        h = QHBoxLayout()
        self.bt_salvar_backup = QPushButton("Salvar backup…")
        self.bt_salvar_backup.clicked.connect(self._salvar_backup)
        self.bt_abrir_backup = QPushButton("Abrir backup…")
        self.bt_abrir_backup.clicked.connect(self._abrir_backup)
        h.addWidget(self.bt_salvar_backup)
        h.addWidget(self.bt_abrir_backup)
        h.addStretch(1)
        v.addLayout(h)
        v.addStretch(1)
        return w

    # ================================================================= portas
    def _atualizar_portas_serial(self) -> None:
        self.cb_serial.clear()
        ultima = self.cfg.value("serial", "")
        for disp, desc, esp in listar_portas():
            self.cb_serial.addItem(f"{disp} — {desc}" + ("  (provável ESP32)" if esp else ""), disp)
        i = self.cb_serial.findData(ultima)
        if i >= 0:
            self.cb_serial.setCurrentIndex(i)
        if self.cb_serial.count() == 0:
            self.cb_serial.addItem("Nenhuma porta encontrada — ligue a pedaleira na USB", None)

    def _atualizar_portas_midi(self) -> None:
        self.cb_midi.blockSignals(True)
        self.cb_midi.clear()
        if not midi_out.disponivel():
            self.cb_midi.addItem(f"Saída MIDI indisponível ({midi_out.motivo_indisponivel()})", None)
            self.cb_midi.setEnabled(False)
            self.cb_midi.blockSignals(False)
            return
        self.cb_midi.addItem("— não repassar MIDI —", ("nenhuma", None))
        if midi_out.pode_criar_virtual():
            self.cb_midi.addItem(f"Criar porta virtual \"{midi_out.NOME_PORTA_VIRTUAL}\"", ("virtual", None))
        portas = midi_out.listar_portas()
        for i, nome in enumerate(portas):
            self.cb_midi.addItem(nome, ("porta", i))
        escolha = None
        ultima = self.cfg.value("midi", "")
        for k in range(self.cb_midi.count()):
            if self.cb_midi.itemText(k) == ultima:
                escolha = k
        if escolha is None:
            sug = midi_out.porta_sugerida(portas)
            if sug is not None:
                escolha = self.cb_midi.findText(portas[sug])
            elif midi_out.pode_criar_virtual():
                escolha = 1
        if sys.platform.startswith("win") and midi_out.porta_sugerida(portas) is None:
            self.lbl_midi.setText("No Windows, instale o <b>loopMIDI</b> (gratuito), crie uma porta "
                                  "chamada <b>Pedaleira MIDI</b> e clique em ↻. Na DAW, escolha essa "
                                  "mesma porta como entrada MIDI.")
        else:
            self.lbl_midi.setText("Na DAW ou no plugin, escolha esta porta como entrada MIDI e use "
                                  "o <b>MIDI Learn</b>.")
        self.cb_midi.blockSignals(False)
        self.cb_midi.setCurrentIndex(escolha or 0)
        self._escolher_midi()

    def _escolher_midi(self) -> None:
        dado = self.cb_midi.currentData()
        if not dado or not midi_out.disponivel():
            return
        tipo, idx = dado
        try:
            if self.saida is None:
                self.saida = midi_out.SaidaMidi()
            if tipo == "nenhuma":
                self.saida.fechar(); self.saida = None
            elif tipo == "virtual":
                self.saida.abrir_virtual()
            else:
                self.saida.abrir_porta(idx)
            self.cfg.setValue("midi", self.cb_midi.currentText())
        except Exception as e:
            QMessageBox.warning(self, "Saída MIDI", f"Não consegui abrir a porta MIDI:\n{e}")

    # ================================================================= conexão
    def _alternar_conexao(self) -> None:
        if self.ped:
            self._desconectar()
            return
        porta = self.cb_serial.currentData()
        if not porta:
            QMessageBox.information(self, "Pedaleira", "Ligue a pedaleira na USB e clique em ↻.")
            return
        try:
            t = abrir_serial(porta)
        except Exception as e:
            QMessageBox.warning(self, "Pedaleira", f"Não consegui abrir {porta}:\n{e}\n\n"
                                "Feche outros programas que usem essa porta (Arduino IDE, Hairless...).")
            return
        self.cfg.setValue("serial", porta)
        self.ped = Pedaleira(t, ao_midi=self._ao_midi_thread,
                             ao_evento=self.ponte.evento.emit, ao_erro=self.ponte.erro.emit)
        self.ped.iniciar()
        self.bt_conectar.setText("Desconectar")
        self.lbl_rodape.setText(f"Conectando em {porta}…")
        self.info = None
        self._tentativas_ping = 0
        self.ped.ping()
        self.timer_ping.start()
        self.timer_progresso.start()

    def _desconectar(self) -> None:
        self.timer_ping.stop()
        if self.ped:
            self.ped.fechar()
        self.ped = None
        self.info = None
        self.bt_conectar.setText("Conectar")
        self.lbl_rodape.setText("Desconectado")
        self.lbl_modo.setText("")
        self.progresso.setVisible(False)
        self._habilitar(False)

    def _repetir_ping(self) -> None:
        # Ao abrir a porta, algumas placas reiniciam o ESP32: insiste por alguns segundos
        if self.info or not self.ped:
            self.timer_ping.stop()
            return
        self._tentativas_ping += 1
        if self._tentativas_ping > 6:
            self.timer_ping.stop()
            QMessageBox.warning(self, "Pedaleira",
                                "A porta abriu, mas a pedaleira não respondeu.\n\n"
                                "Confira se escolheu a porta certa e se o firmware da pedaleira "
                                "é a versão 1.0 ou mais nova.")
            self._desconectar()
            return
        if not self.ped.ocupado:
            self.ped.ping()

    def _ao_conectar(self) -> None:
        modo = "modo PC" if self.info.modo_pc else "modo Blackbox"
        self.lbl_rodape.setText(f"Conectado — firmware {self.info.fw}, {modo}")
        self._habilitar(True)
        self.cb_conj.setCurrentIndex(1 if self.info.modo_pc else 0)
        self.ped.ler_config()
        self.ped.pedir_status()
        self._ler_presets(P.CONJ_BLACKBOX, P.CONJ_PC)

    def _habilitar(self, sim: bool) -> None:
        for w in (self.bt_ler_presets, self.bt_enviar_presets, self.bt_ler_config,
                  self.bt_enviar_config, self.bt_salvar_backup, self.bt_abrir_backup):
            w.setEnabled(sim)
        self._atualizar_botao_enviar()

    # ================================================================= eventos
    def _ao_midi_thread(self, msg: bytes) -> None:
        # Chamado na thread da serial: repassa na hora (menor atraso possível)
        if self.saida:
            try:
                self.saida.enviar(msg)
            except Exception:
                pass
        self.ponte.midi.emit(msg)

    def _ao_midi_monitor(self, msg: bytes) -> None:
        destino = f" → {self.saida.nome}" if self.saida else "  (sem saída MIDI)"
        self.monitor.appendPlainText(midi_out.descrever(msg) + destino)

    def _ao_erro(self, texto: str) -> None:
        if "Conexão perdida" in texto:
            self._desconectar()
            QMessageBox.warning(self, "Pedaleira", texto)
        else:
            self.lbl_rodape.setText(texto)

    def _ao_evento(self, ev: object) -> None:
        if isinstance(ev, P.Info):
            primeira = self.info is None
            self.info = ev
            if primeira:
                self.timer_ping.stop()
                self._ao_conectar()
        elif isinstance(ev, P.Status):
            self.status = ev
            self._mostrar_status(ev)
        elif isinstance(ev, P.Preset):
            if 0 <= ev.idx < NUM_PRESETS and ev.conj in self.presets:
                if ev.idx not in self.alterados[ev.conj]:
                    self.presets[ev.conj][ev.idx] = ev
                    if ev.conj == self._conj():
                        self._preencher_linha(ev.idx)
                if self.status:
                    self._mostrar_status(self.status)
        elif isinstance(ev, P.Config):
            self.config = ev
            self._mostrar_config(ev)
        elif isinstance(ev, P.Nak):
            self.lbl_rodape.setText(f"A pedaleira recusou o comando 0x{ev.cmd:02X} (erro {ev.erro})")

    def _mostrar_status(self, st: P.Status) -> None:
        conj = P.CONJ_PC if st.modo_pc else P.CONJ_BLACKBOX
        idx = st.indice
        nome = self.presets[conj][idx].nome if idx < NUM_PRESETS else ""
        texto = f"B{st.banco + 1:02d}-P{st.slot + 1}"
        if nome:
            texto += f"   {nome}"
        if st.modo_nav == 1:
            texto += "   (escolhendo banco…)"
        elif st.modo_nav == 2 and st.banco_pendente is not None:
            texto += f"   (banco {st.banco_pendente + 1} em espera)"
        self.lbl_preset.setText(texto)
        self._pintar_blocos(st.blocos)
        if st.modo_pc:
            self.lbl_modo.setText("Modo PC (USB)")
        else:
            self.lbl_modo.setText("Blackbox: " + ("conectada" if st.ble else "procurando…"))
        if conj == self._conj():
            self.tabela.selectRow(idx)

    def _pintar_blocos(self, mascara: int) -> None:
        for i, l in enumerate(self.lbl_blocos):
            on = bool(mascara >> i & 1)
            l.setStyleSheet(
                f"border-radius:8px; font-weight:700; "
                f"background:{COR_LIGADO if on else '#232836'}; color:{'#00210d' if on else '#8b93a5'};")

    # ================================================================= presets
    def _conj(self) -> int:
        return self.cb_conj.currentData()

    def _ler_presets(self, *conjs: int) -> None:
        if not self.ped:
            return
        for c in conjs:
            self.alterados[c].clear()
            for i in range(NUM_PRESETS):
                self.ped.ler_preset(c, i)
        self._iniciar_tarefa("Lendo presets…")
        self._atualizar_botao_enviar()

    def _enviar_presets(self) -> None:
        if not self.ped:
            return
        c = self._conj()
        if not self.alterados[c]:
            QMessageBox.information(self, "Presets", "Nenhuma alteração para enviar.")
            return
        for i in sorted(self.alterados[c]):
            self.ped.gravar_preset(self.presets[c][i])
        self.ped.confirmar_nomes()
        self.alterados[c].clear()
        self._iniciar_tarefa("Enviando presets…")
        self._preencher_tabela()

    def _preencher_tabela(self) -> None:
        for i in range(NUM_PRESETS):
            self._preencher_linha(i)
        self._atualizar_botao_enviar()

    def _preencher_linha(self, i: int) -> None:
        c = self._conj()
        if c is None:
            return
        p = self.presets[c][i]
        self._preenchendo = True
        fixos = [f"{i // 4 + 1:02d}", f"SW{i % 4 + 1}", f"{i + 1:02d}"]
        for col, txt in enumerate(fixos):
            it = QTableWidgetItem(txt)
            it.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)
            it.setTextAlignment(Qt.AlignCenter)
            self.tabela.setItem(i, col, it)
        nome = QTableWidgetItem(p.nome)
        if i in self.alterados[c]:
            nome.setForeground(QColor("#ffb020"))
            nome.setToolTip("Alterado — ainda não enviado")
        self.tabela.setItem(i, 3, nome)
        for b in range(len(P.BLOCOS)):
            it = QTableWidgetItem()
            it.setFlags(Qt.ItemIsEnabled | Qt.ItemIsUserCheckable | Qt.ItemIsSelectable)
            it.setCheckState(Qt.Checked if p.blocos >> b & 1 else Qt.Unchecked)
            self.tabela.setItem(i, 4 + b, it)
        self._preenchendo = False

    def _ao_editar_item(self, item: QTableWidgetItem) -> None:
        if self._preenchendo:
            return
        c, i, col = self._conj(), item.row(), item.column()
        p = self.presets[c][i]
        if col == 3:
            limpo = P.limpar_nome(item.text())
            if limpo != item.text():
                self._preenchendo = True
                item.setText(limpo)
                self._preenchendo = False
            p.nome = limpo
        elif col >= 4:
            bit = 1 << (col - 4)
            p.blocos = (p.blocos | bit) if item.checkState() == Qt.Checked else (p.blocos & ~bit)
        else:
            return
        self.alterados[c].add(i)
        self._preenchendo = True
        self.tabela.item(i, 3).setForeground(QColor("#ffb020"))
        self._preenchendo = False
        self._atualizar_botao_enviar()

    def _atualizar_botao_enviar(self) -> None:
        c = self._conj()
        n = len(self.alterados.get(c, ())) if c is not None else 0
        self.bt_enviar_presets.setText(f"Enviar alterações ({n})" if n else "Enviar alterações")

    # ================================================================= config
    def _mostrar_config(self, c: P.Config) -> None:
        self.sp_brilho.setValue(c.brilho)
        self.sp_janela.setValue(c.janela_ms)
        for i in range(4):
            self.sp_cc_usb[i].setValue(c.cc_usb[i])
            self.sp_cc_ble[i].setValue(c.cc_ble[i])
        for b, cor in zip(self.bt_cores, c.cores):
            b.definir(cor)

    def _config_da_tela(self) -> P.Config:
        return P.Config(brilho=self.sp_brilho.value(), janela_ms=self.sp_janela.value(),
                        cc_usb=[s.value() for s in self.sp_cc_usb],
                        cc_ble=[s.value() for s in self.sp_cc_ble],
                        cores=[b.rgb() for b in self.bt_cores])

    def _enviar_config(self) -> None:
        if not self.ped:
            return
        c = self._config_da_tela()
        if 20 in c.cc_ble:
            if QMessageBox.question(self, "Atenção", "O CC 20 derruba o Bluetooth da Blackbox v23. "
                                    "Enviar mesmo assim?") != QMessageBox.Yes:
                return
        self.ped.gravar_config(c)
        self.ped.ler_config()
        self._iniciar_tarefa("Enviando configurações…")

    # ================================================================= backup
    def _salvar_backup(self) -> None:
        if self.ped and self.ped.ocupado:
            QMessageBox.information(self, "Backup", "Espere terminar a leitura da pedaleira.")
            return
        caminho, _ = QFileDialog.getSaveFileName(self, "Salvar backup", str(Path.home() / "pedaleira-backup.json"),
                                                 "Backup da pedaleira (*.json)")
        if not caminho:
            return
        backup.salvar(caminho, self._config_da_tela(), self.presets, self.info.fw if self.info else "")
        self.lbl_rodape.setText(f"Backup salvo em {caminho}")

    def _abrir_backup(self) -> None:
        caminho, _ = QFileDialog.getOpenFileName(self, "Abrir backup", str(Path.home()),
                                                 "Backup da pedaleira (*.json)")
        if not caminho:
            return
        try:
            config, presets = backup.carregar(caminho)
        except Exception as e:
            QMessageBox.warning(self, "Backup", f"Não consegui ler o arquivo:\n{e}")
            return
        if QMessageBox.question(self, "Backup", "Enviar este backup para a pedaleira agora? "
                                "Isso substitui as configurações e presets atuais dela.") != QMessageBox.Yes:
            return
        self._mostrar_config(config)
        for conj, lista in presets.items():
            for p in lista:
                if 0 <= p.idx < NUM_PRESETS:
                    self.presets[conj][p.idx] = p
                    self.ped.gravar_preset(p)
        self.ped.gravar_config(config)
        self.ped.confirmar_nomes()
        self.ped.ler_config()
        self._preencher_tabela()
        self._iniciar_tarefa("Restaurando backup…")

    # ================================================================= progresso
    def _iniciar_tarefa(self, texto: str) -> None:
        self._tarefa_total = max(self._tarefa_total, self.ped.pedidos_na_fila() if self.ped else 0)
        self.progresso.setFormat(f"{texto} %p%")
        self.progresso.setVisible(True)

    def _atualizar_progresso(self) -> None:
        if not self.ped or not self._tarefa_total:
            return
        resta = self.ped.pedidos_na_fila()
        self._tarefa_total = max(self._tarefa_total, resta)
        self.progresso.setValue(int(100 * (self._tarefa_total - resta) / self._tarefa_total))
        if resta == 0:
            self.progresso.setVisible(False)
            self._tarefa_total = 0
            self.lbl_rodape.setText(self.lbl_rodape.text().split("  ✔")[0] + "  ✔ pronto")

    # ================================================================= fechar
    def closeEvent(self, e) -> None:
        if any(self.alterados.values()):
            r = QMessageBox.question(self, "Sair", "Há alterações de presets que não foram enviadas. Sair mesmo assim?")
            if r != QMessageBox.Yes:
                e.ignore()
                return
        self._desconectar()
        if self.saida:
            self.saida.fechar()
        super().closeEvent(e)


def aplicar_tema(app: QApplication) -> None:
    app.setStyle("Fusion")
    p = QPalette()
    p.setColor(QPalette.Window, QColor("#0f1115"))
    p.setColor(QPalette.WindowText, QColor("#e6e8ee"))
    p.setColor(QPalette.Base, QColor("#181b22"))
    p.setColor(QPalette.AlternateBase, QColor("#1d212a"))
    p.setColor(QPalette.Text, QColor("#e6e8ee"))
    p.setColor(QPalette.Button, QColor("#232836"))
    p.setColor(QPalette.ButtonText, QColor("#e6e8ee"))
    p.setColor(QPalette.Highlight, QColor("#22c3ff"))
    p.setColor(QPalette.HighlightedText, QColor("#001018"))
    p.setColor(QPalette.ToolTipBase, QColor("#232836"))
    p.setColor(QPalette.ToolTipText, QColor("#e6e8ee"))
    app.setPalette(p)


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Pedaleira MIDI")
    aplicar_tema(app)
    icone = Path(__file__).resolve().parent.parent / "recursos" / "icone.png"
    if icone.exists():
        app.setWindowIcon(QIcon(str(icone)))
    j = JanelaPrincipal()
    j.show()
    return app.exec()
