"""Separa o fluxo de bytes da serial em mensagens MIDI e SysEx.

A serial pode conter lixo (por exemplo o texto que o ESP32 imprime ao
reiniciar). Bytes de dados sem um status válido antes são descartados.
"""
from __future__ import annotations


def _tamanho_dados(status: int) -> int:
    tipo = status & 0xF0
    if tipo in (0xC0, 0xD0):
        return 1
    if 0x80 <= tipo <= 0xE0:
        return 2
    if status in (0xF1, 0xF3):
        return 1
    if status == 0xF2:
        return 2
    return 0


class MidiStreamParser:
    SYSEX_MAX = 512

    def __init__(self) -> None:
        self._status: int | None = None
        self._dados: list[int] = []
        self._sysex: list[int] | None = None

    def feed(self, data: bytes) -> list[tuple[str, bytes]]:
        """Retorna uma lista de ('midi', bytes) ou ('sysex', bytes)."""
        saida: list[tuple[str, bytes]] = []
        for b in data:
            if b >= 0xF8:                        # tempo real: não interrompe nada
                saida.append(("midi", bytes([b])))
                continue
            if self._sysex is not None:
                if b == 0xF7:
                    self._sysex.append(b)
                    saida.append(("sysex", bytes(self._sysex)))
                    self._sysex = None
                elif b >= 0x80:                  # status no meio do SysEx: aborta
                    self._sysex = None
                    self._iniciar_status(b, saida)
                else:
                    self._sysex.append(b)
                    if len(self._sysex) > self.SYSEX_MAX:
                        self._sysex = None
                continue
            if b == 0xF0:
                self._sysex = [b]
                self._status = None
                continue
            if b >= 0x80:
                self._iniciar_status(b, saida)
                continue
            # byte de dados
            if self._status is None:
                continue                         # lixo: descarta
            self._dados.append(b)
            if len(self._dados) == _tamanho_dados(self._status):
                saida.append(("midi", bytes([self._status, *self._dados])))
                self._dados = []                 # mantém status (running status)
        return saida

    def _iniciar_status(self, b: int, saida: list) -> None:
        self._dados = []
        if b == 0xF7:
            self._status = None
            return
        if _tamanho_dados(b) == 0:               # mensagem de sistema sem dados
            saida.append(("midi", bytes([b])))
            self._status = None
            return
        self._status = b
