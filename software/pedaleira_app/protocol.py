"""Protocolo SysEx entre o programa e a pedaleira (ver docs/PROTOCOLO.md)."""
from __future__ import annotations

from dataclasses import dataclass, field

SYSEX_START = 0xF0
SYSEX_END = 0xF7
MANUF_ID = 0x7D
PROJECT_TAG = 0x50

CMD_INFO = 0x01
CMD_STATUS = 0x02
CMD_PRESET = 0x10
CMD_SET_PRESET = 0x11
CMD_COMMIT = 0x12
CMD_CONFIG = 0x20
CMD_SET_CONFIG = 0x21
CMD_ACK = 0x7E
CMD_NAK = 0x7F

CONJ_BLACKBOX = 0
CONJ_PC = 1

NOME_MAX = 16
BLOCOS = ("FX", "MOD", "DELAY", "REVERB")


# ---------------------------------------------------------------- utilidades
def nib(v: int) -> list[int]:
    """Divide um valor de 8 bits em dois nibbles (alto, baixo)."""
    v &= 0xFF
    return [v >> 4, v & 0x0F]


def unnib(hi: int, lo: int) -> int:
    return ((hi & 0x0F) << 4) | (lo & 0x0F)


def limpar_nome(nome: str) -> str:
    """Mantém só ASCII imprimível (o OLED não tem acentos) e corta em 16."""
    trocas = str.maketrans("áàâãäéèêëíìîïóòôõöúùûüçÁÀÂÃÄÉÈÊËÍÌÎÏÓÒÔÕÖÚÙÛÜÇ",
                           "aaaaaeeeeiiiiooooouuuucAAAAAEEEEIIIIOOOOOUUUUC")
    nome = nome.translate(trocas)
    return "".join(c for c in nome if 32 <= ord(c) <= 126)[:NOME_MAX]


def frame(cmd: int, dados: list[int] | bytes = ()) -> bytes:
    for b in dados:
        if not 0 <= b <= 0x7F:
            raise ValueError(f"byte fora de 7 bits: {b}")
    return bytes([SYSEX_START, MANUF_ID, PROJECT_TAG, cmd, *dados, SYSEX_END])


def eh_nosso(sysex: bytes) -> bool:
    return (len(sysex) >= 5 and sysex[0] == SYSEX_START and sysex[-1] == SYSEX_END
            and sysex[1] == MANUF_ID and sysex[2] == PROJECT_TAG)


# ---------------------------------------------------------------- modelos
@dataclass
class Info:
    proto: int
    fw: str
    modo_pc: bool
    num_presets: int
    presets_por_banco: int


@dataclass
class Status:
    banco: int
    slot: int
    blocos: int
    modo_nav: int
    ble: bool
    modo_pc: bool
    banco_pendente: int | None

    @property
    def indice(self) -> int:
        return self.banco * 4 + self.slot


@dataclass
class Preset:
    conj: int
    idx: int
    blocos: int = 0
    nome: str = ""


@dataclass
class Config:
    brilho: int = 60
    janela_ms: int = 100
    cc_usb: list[int] = field(default_factory=lambda: [80, 81, 82, 83])
    cc_ble: list[int] = field(default_factory=lambda: [0, 2, 3, 4])
    cores: list[tuple[int, int, int]] = field(default_factory=lambda: [
        (0, 140, 255), (255, 170, 0), (150, 0, 255), (255, 60, 0),
        (255, 0, 120), (0, 0, 255), (255, 0, 0), (255, 140, 60)])


@dataclass
class Ack:
    cmd: int


@dataclass
class Nak:
    cmd: int
    erro: int


# ---------------------------------------------------------------- PC -> pedaleira
def ping() -> bytes:
    return frame(CMD_INFO)


def pedir_status() -> bytes:
    return frame(CMD_STATUS)


def get_preset(conj: int, idx: int) -> bytes:
    return frame(CMD_PRESET, [conj, idx])


def set_preset(p: Preset) -> bytes:
    nome = limpar_nome(p.nome).encode("ascii")
    return frame(CMD_SET_PRESET, [p.conj, p.idx, p.blocos & 0x0F, *nome])


def commit() -> bytes:
    return frame(CMD_COMMIT)


def get_config() -> bytes:
    return frame(CMD_CONFIG)


def encode_config(c: Config) -> list[int]:
    dados = nib(c.brilho) + [max(1, min(127, round(c.janela_ms / 10)))]
    dados += [v & 0x7F for v in c.cc_usb] + [v & 0x7F for v in c.cc_ble]
    for r, g, b in c.cores:
        dados += nib(r) + nib(g) + nib(b)
    return dados


def set_config(c: Config) -> bytes:
    return frame(CMD_SET_CONFIG, encode_config(c))


# ---------------------------------------------------------------- pedaleira -> PC
def decode(sysex: bytes):
    """Converte um SysEx do projeto em objeto. Retorna None se não reconhecer."""
    if not eh_nosso(sysex):
        return None
    cmd, d = sysex[3], list(sysex[4:-1])
    try:
        if cmd == CMD_INFO and len(d) >= 6:
            return Info(d[0], f"{d[1]}.{d[2]}", bool(d[3]), d[4] | 0, d[5])
        if cmd == CMD_STATUS and len(d) >= 7:
            return Status(d[0], d[1], d[2], d[3], bool(d[4]), bool(d[5]),
                          None if d[6] == 127 else d[6])
        if cmd == CMD_PRESET and len(d) >= 3:
            return Preset(d[0], d[1], d[2], bytes(d[3:]).decode("ascii", "replace"))
        if cmd == CMD_CONFIG and len(d) >= 59:
            c = Config(brilho=unnib(d[0], d[1]), janela_ms=d[2] * 10,
                       cc_usb=d[3:7], cc_ble=d[7:11], cores=[])
            for k in range(8):
                o = 11 + k * 6
                c.cores.append((unnib(d[o], d[o + 1]), unnib(d[o + 2], d[o + 3]),
                                unnib(d[o + 4], d[o + 5])))
            return c
        if cmd == CMD_ACK and len(d) >= 1:
            return Ack(d[0])
        if cmd == CMD_NAK and len(d) >= 2:
            return Nak(d[0], d[1])
    except (IndexError, ValueError):
        return None
    return None
