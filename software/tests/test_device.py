"""A ponte só repassa mensagens de canal (PC/CC); lixo da USB não chega na DAW."""
import time

from pedaleira_app.device import Pedaleira


class TransporteFalso:
    def __init__(self, dados):
        self.dados = bytearray(dados)

    def read(self, n):
        out, self.dados[:] = bytes(self.dados[:n]), self.dados[n:]
        if not out:
            time.sleep(0.005)
        return out

    def write(self, data):
        return len(data)

    def close(self):
        pass


def test_lixo_da_usb_nao_vai_para_a_daw():
    lixo = bytes([0xFF, 0xF8, 0xFE, 0xFA, 0xF6]) * 200 + b"rst:0x1 (POWERON_RESET)\r\n"
    validos = bytes([0xC0, 3, 0xB0, 80, 127])
    midi = []
    p = Pedaleira(TransporteFalso(lixo + validos + lixo), ao_midi=midi.append)
    p.iniciar()
    time.sleep(0.3)
    p.fechar()
    assert midi == [bytes([0xC0, 3]), bytes([0xB0, 80, 127])]
