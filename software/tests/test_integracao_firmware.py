"""Conversa real entre o programa e o FIRMWARE compilado num simulador.

Precisa do binário do simulador (variável FWSIM). Sem ele, o teste é pulado.
"""
import os
import subprocess
import threading
import time

import pytest

from pedaleira_app import protocol as P
from pedaleira_app.device import Pedaleira

FWSIM = os.environ.get("FWSIM")
pytestmark = pytest.mark.skipif(not FWSIM, reason="simulador do firmware não disponível")


class TransporteSimulado:
    """Finge ser a porta serial: conversa com o firmware simulado por stdin/stdout."""

    def __init__(self, modo=""):
        args = [FWSIM] + ([modo] if modo else [])
        self.proc = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.buf = bytearray()
        self.lock = threading.Lock()

    def _cmd(self, linha):
        with self.lock:
            self.proc.stdin.write(linha + "\n")
            self.proc.stdin.flush()
            resp = self.proc.stdout.readline().split()
            if resp and resp[0] == "OUT":
                self.buf += bytes(int(h, 16) for h in resp[1:])

    def write(self, data):
        self._cmd("T " + " ".join(f"{b:02X}" for b in data))
        return len(data)

    def read(self, n):
        with self.lock:
            out, self.buf[:] = bytes(self.buf[:n]), self.buf[n:]
        if not out:
            time.sleep(0.005)
        return out

    def pisar(self, sw):
        self._cmd(f"B {sw}")

    def reiniciar(self):
        self._cmd("REBOOT")

    def close(self):
        try:
            self.proc.stdin.write("Q\n"); self.proc.stdin.flush()
        except Exception:
            pass
        self.proc.wait(timeout=2)


def conectar(modo=""):
    t = TransporteSimulado(modo)
    eventos, midi, erros = [], [], []
    ped = Pedaleira(t, midi.append, eventos.append, lambda codigo, detalhe: erros.append((codigo, detalhe)))
    ped.iniciar()
    return t, ped, eventos, midi, erros


def esperar(ped, timeout=10):
    fim = time.time() + timeout
    while ped.ocupado and time.time() < fim:
        time.sleep(0.01)
    assert not ped.ocupado, "pedidos não terminaram"


def test_identificacao_status_e_config():
    t, ped, ev, midi, erros = conectar()
    ped.ping(); ped.pedir_status(); ped.ler_config()
    esperar(ped)
    info = next(e for e in ev if isinstance(e, P.Info))
    assert info.fw == "1.0" and info.num_presets == 80 and not info.modo_pc
    cfg = next(e for e in ev if isinstance(e, P.Config))
    assert cfg.cc_ble == [0, 2, 3, 4] and cfg.cc_usb == [80, 81, 82, 83] and cfg.cores[0] == (0, 140, 255)
    assert not erros
    ped.fechar()


def test_gravar_presets_nomes_e_ler_de_volta_apos_reiniciar():
    t, ped, ev, midi, erros = conectar()
    ped.gravar_preset(P.Preset(0, 0, 0b0101, "Clean Verso"))
    ped.gravar_preset(P.Preset(0, 41, 0b1111, "Solo Pesado"))
    ped.gravar_preset(P.Preset(1, 7, 0b0010, "Plugin Lead"))
    ped.confirmar_nomes()
    esperar(ped)
    assert sum(isinstance(e, P.Ack) for e in ev) == 4
    t.reiniciar()                                   # desliga/liga: tem que lembrar
    ev.clear()
    for conj, idx in ((0, 0), (0, 41), (1, 7), (0, 2)):
        ped.ler_preset(conj, idx)
    esperar(ped)
    lidos = {(p.conj, p.idx): p for p in ev if isinstance(p, P.Preset)}
    assert lidos[(0, 0)].nome == "Clean Verso" and lidos[(0, 0)].blocos == 0b0101
    assert lidos[(0, 41)].nome == "Solo Pesado" and lidos[(0, 41)].blocos == 0b1111
    assert lidos[(1, 7)].nome == "Plugin Lead" and lidos[(1, 7)].blocos == 0b0010
    assert lidos[(0, 2)].nome == ""
    ped.fechar()


def test_config_gravada_muda_os_ccs_enviados_pela_usb():
    t, ped, ev, midi, erros = conectar()
    nova = P.Config(brilho=120, janela_ms=80, cc_usb=[20, 21, 22, 23], cc_ble=[0, 2, 3, 4])
    ped.gravar_config(nova); ped.ler_config()
    esperar(ped)
    cfg = [e for e in ev if isinstance(e, P.Config)][-1]
    assert cfg.brilho == 120 and cfg.janela_ms == 80 and cfg.cc_usb == [20, 21, 22, 23]
    midi.clear()
    t.pisar(5)                                      # FX
    time.sleep(0.2)
    assert bytes([0xB0, 20, 127]) in midi          # USB usa o CC novo, formato liga/desliga
    ped.fechar()


def test_pisar_preset_gera_midi_e_status_ao_vivo():
    t, ped, ev, midi, erros = conectar("pc")
    ped.ping(); esperar(ped)
    assert next(e for e in ev if isinstance(e, P.Info)).modo_pc
    ev.clear(); midi.clear()
    t.pisar(3)
    time.sleep(0.2)
    assert bytes([0xC0, 2]) in midi
    st = [e for e in ev if isinstance(e, P.Status)][-1]
    assert st.slot == 2 and st.modo_pc and not st.ble
    ped.fechar()


def test_comando_invalido_recebe_nak():
    t, ped, ev, midi, erros = conectar()
    ped.ler_preset(0, 99)                           # não existe
    esperar(ped)
    assert any(isinstance(e, P.Nak) and e.erro == 2 for e in ev)
    ped.fechar()
