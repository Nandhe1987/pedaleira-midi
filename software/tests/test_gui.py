"""Abre a interface sem tela, conecta no firmware simulado e usa como um usuário."""
import os
import time

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import QApplication, QMessageBox  # noqa: E402

from pedaleira_app import protocol as P  # noqa: E402
from pedaleira_app.gui import main_window as mw  # noqa: E402
from test_integracao_firmware import FWSIM, TransporteSimulado  # noqa: E402

pytestmark = pytest.mark.skipif(not FWSIM, reason="simulador do firmware não disponível")


def esperar(app, cond, timeout=10):
    fim = time.time() + timeout
    while not cond() and time.time() < fim:
        app.processEvents()
        time.sleep(0.01)
    app.processEvents()
    assert cond()


def test_fluxo_completo_na_interface(monkeypatch, tmp_path):
    app = QApplication.instance() or QApplication([])
    mw.aplicar_tema(app)
    transporte = TransporteSimulado()
    monkeypatch.setattr(mw, "abrir_serial", lambda porta: transporte)
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: QMessageBox.Yes)
    mw.QSettings("PedaleiraMIDI", "PedaleiraMIDI").remove("idioma")
    j = mw.JanelaPrincipal(idioma="pt")
    j.cb_serial.clear(); j.cb_serial.addItem("COM3 — USB-SERIAL CH340", "COM3")
    j.show()

    # Conectar: identifica, lê config, status e os 160 presets
    j._alternar_conexao()
    esperar(app, lambda: j.info is not None and not j.ped.ocupado)
    assert "firmware 1.0" in j.lbl_rodape.text()
    assert j.tabela.item(0, 3) is not None and j.sp_cc_usb[0].value() == 80

    # Editar nome e blocos do preset 6 e enviar
    j.tabela.item(5, 3).setText("Solo Ação")
    j.tabela.item(5, 4).setCheckState(Qt.Checked)        # FX
    j.tabela.item(5, 7).setCheckState(Qt.Checked)        # REVERB
    assert "(1)" in j.bt_enviar_presets.text()
    j._enviar_presets()
    esperar(app, lambda: not j.ped.ocupado)
    assert j.bt_enviar_presets.text() == "Enviar alterações"

    # Pisar no SW2 do banco 2 na pedaleira -> o programa mostra ao vivo com o nome
    transporte.pisar(1); transporte.pisar(5)              # SW1+SW5 em sequência rápida não é combo aqui
    transporte._cmd("B 2")
    esperar(app, lambda: j.status is not None and j.status.slot == 1)
    # Vai para o preset 6 (banco 2, SW2): página 1 -> banco 2 -> SW2
    transporte._cmd("T")                                   # sem bytes, só roda o loop
    j.ped.pedir_status()
    esperar(app, lambda: not j.ped.ocupado)

    # Reler da pedaleira confirma o que foi gravado
    j._ler_presets(P.CONJ_BLACKBOX)
    esperar(app, lambda: not j.ped.ocupado)
    assert j.presets[0][5].nome == "Solo Acao" and j.presets[0][5].blocos == 0b1001

    # Configurações: muda brilho e CC USB do FX
    j.sp_brilho.setValue(150); j.sp_cc_usb[0].setValue(30)
    j._enviar_config()
    esperar(app, lambda: not j.ped.ocupado and j.config.brilho == 150)
    assert j.config.cc_usb[0] == 30

    # Backup: salva e confere o arquivo
    arq = tmp_path / "bk.json"
    monkeypatch.setattr(mw.QFileDialog, "getSaveFileName", lambda *a, **k: (str(arq), ""))
    j._salvar_backup()
    assert arq.exists() and "Solo Acao" in arq.read_text(encoding="utf-8")

    # Troca de idioma com tudo conectado: textos mudam, estado e conexão continuam
    j.tabela.item(9, 3).setText("Pendente")            # edição ainda não enviada
    j.abas.setCurrentIndex(1)
    j.cb_idioma.setCurrentIndex(j.cb_idioma.findData("en"))
    app.processEvents()
    assert j.abas.tabText(1) == "Settings" and j.abas.currentIndex() == 1
    assert j.bt_conectar.text() == "Disconnect"
    assert j.lbl_rodape.text().startswith("Backup saved to")      # rodapé traduzido
    assert j.bt_enviar_presets.text() == "Send changes (1)"
    assert j.tabela.item(9, 3).text() == "Pendente" and j.sp_brilho.value() == 150
    j._rodape_conectado()
    j.cb_idioma.setCurrentIndex(j.cb_idioma.findData("es"))
    app.processEvents()
    assert j.lbl_rodape.text().startswith("Conectado — firmware 1.0, modo Blackbox")
    assert j.abas.tabText(1) == "Ajustes" and j.bt_conectar.text() == "Desconectar"
    transporte._cmd("B 2")                               # a pedaleira continua conversando
    esperar(app, lambda: j.status is not None and j.status.slot == 1)
    assert "Blackbox:" in j.lbl_modo.text()
    assert mw.QSettings("PedaleiraMIDI", "PedaleiraMIDI").value("idioma") == "es"

    j.grab().save(str(tmp_path / "tela.png"))
    os.environ.get("SALVAR_TELA") and j.grab().save(os.environ["SALVAR_TELA"])
    j.close()


def test_botao_doar_aparece_so_com_link(monkeypatch):
    app = QApplication.instance() or QApplication([])
    from pedaleira_app import projeto
    monkeypatch.setattr(projeto, "LINK_DOACAO", "")
    j = mw.JanelaPrincipal(idioma="en")
    assert not hasattr(j, "bt_doar")
    j.close()
    abertos = []
    monkeypatch.setattr(projeto, "LINK_DOACAO", "https://www.paypal.com/donate/?hosted_button_id=TESTE")
    monkeypatch.setattr(mw.QDesktopServices, "openUrl", lambda url: abertos.append(url.toString()))
    j = mw.JanelaPrincipal(idioma="es")
    assert j.bt_doar.text() == "♥  Donar"
    j.bt_doar.click()
    assert abertos == ["https://www.paypal.com/donate/?hosted_button_id=TESTE"]
    j.close()
