"""Saída MIDI para a DAW/plugin.

* Windows: o sistema não deixa um programa criar porta MIDI virtual. Use uma
  porta criada pelo loopMIDI (gratuito) — o programa a encontra sozinho se o
  nome contiver "Pedaleira" ou "loopMIDI".
* Linux/Mac: o programa cria a porta virtual "Pedaleira MIDI" sozinho.
"""
from __future__ import annotations

import sys

NOME_PORTA_VIRTUAL = "Pedaleira MIDI"

try:
    import rtmidi  # python-rtmidi
except ImportError:            # pragma: no cover - depende do sistema
    rtmidi = None


def disponivel() -> bool:
    return rtmidi is not None


def pode_criar_virtual() -> bool:
    return rtmidi is not None and not sys.platform.startswith("win")


def listar_portas() -> list[str]:
    if rtmidi is None:
        return []
    m = rtmidi.MidiOut()
    try:
        return m.get_ports()
    finally:
        m.delete()


def porta_sugerida(portas: list[str]) -> int | None:
    """Escolhe a porta mais provável (Pedaleira > loopMIDI)."""
    for chave in ("pedaleira", "loopmidi"):
        for i, nome in enumerate(portas):
            if chave in nome.lower():
                return i
    return None


class SaidaMidi:
    def __init__(self) -> None:
        if rtmidi is None:
            raise RuntimeError("Biblioteca python-rtmidi não instalada.")
        self._m = rtmidi.MidiOut()
        self.nome = ""

    def abrir_porta(self, indice: int) -> None:
        self._m.close_port()
        self._m.open_port(indice)
        self.nome = self._m.get_ports()[indice]

    def abrir_virtual(self, nome: str = NOME_PORTA_VIRTUAL) -> None:
        self._m.close_port()
        self._m.open_virtual_port(nome)
        self.nome = nome

    def enviar(self, msg: bytes) -> None:
        if self._m.is_port_open():
            self._m.send_message(list(msg))

    def fechar(self) -> None:
        self._m.close_port()
        self._m.delete()


def descrever(msg: bytes) -> str:
    """Texto legível de uma mensagem MIDI (para o monitor)."""
    if not msg:
        return ""
    st, canal = msg[0] & 0xF0, (msg[0] & 0x0F) + 1
    if st == 0xC0 and len(msg) >= 2:
        return f"Program Change {msg[1]}  (preset {msg[1] + 1})  canal {canal}"
    if st == 0xB0 and len(msg) >= 3:
        return f"Control Change {msg[1]} = {msg[2]}  canal {canal}"
    return " ".join(f"{b:02X}" for b in msg)
