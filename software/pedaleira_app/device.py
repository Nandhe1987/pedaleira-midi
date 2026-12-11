"""Comunicação com a pedaleira pela USB (serial).

Uma thread lê a serial continuamente:
  * mensagens MIDI normais são repassadas na hora (callback `ao_midi`);
  * mensagens SysEx do projeto viram objetos (Info, Status, Preset...) e
    são entregues pelo callback `ao_evento`;
  * problemas vão para `ao_erro(codigo, detalhe)`, com código fixo
    ("conexao_perdida", "sem_resposta", "falha_envio") para a interface traduzir.

Pedidos que esperam resposta (ler/gravar preset, config...) entram numa fila
e são enviados um de cada vez, para não estourar o buffer de recepção do
ESP32. Cada pedido tem tempo limite e uma nova tentativa.
"""
from __future__ import annotations

import queue
import threading
import time
from dataclasses import dataclass
from typing import Callable, Protocol

from . import protocol as P
from .midi_parser import MidiStreamParser

# Placas USB-serial comuns em ESP32 (VID): CP210x, CH340/CH9102, FTDI, Espressif nativo
VIDS_CONHECIDOS = {0x10C4, 0x1A86, 0x0403, 0x303A}

# Resposta esperada para cada comando enviado
RESPOSTA_DE = {
    P.CMD_INFO: (P.CMD_INFO,),
    P.CMD_STATUS: (P.CMD_STATUS,),
    P.CMD_PRESET: (P.CMD_PRESET,),
    P.CMD_SET_PRESET: (P.CMD_ACK, P.CMD_NAK),
    P.CMD_COMMIT: (P.CMD_ACK, P.CMD_NAK),
    P.CMD_CONFIG: (P.CMD_CONFIG,),
    P.CMD_SET_CONFIG: (P.CMD_ACK, P.CMD_NAK),
}


def eh_mensagem_de_canal(msg: bytes) -> bool:
    """A pedaleira só envia Program Change e Control Change.

    Qualquer outra coisa (bytes soltos de tempo real, ruído ao reiniciar o
    ESP32...) é descartada para não chegar na DAW.
    """
    return len(msg) >= 2 and 0x80 <= msg[0] <= 0xEF


class Transporte(Protocol):
    def read(self, n: int) -> bytes: ...
    def write(self, data: bytes) -> int: ...
    def close(self) -> None: ...


def listar_portas() -> list[tuple[str, str, bool]]:
    """Retorna [(dispositivo, descrição, parece_esp32)], prováveis ESP32 primeiro."""
    from serial.tools import list_ports
    portas = []
    for p in list_ports.comports():
        esp = p.vid in VIDS_CONHECIDOS
        portas.append((p.device, p.description or p.device, esp))
    portas.sort(key=lambda t: (not t[2], t[0]))
    return portas


def abrir_serial(porta: str, baud: int = 115200) -> Transporte:
    import serial
    s = serial.Serial()
    s.port = porta
    s.baudrate = baud
    s.timeout = 0.02
    # Evita (na maioria das placas) que abrir a porta reinicie o ESP32
    s.dtr = False
    s.rts = False
    s.open()
    return s


@dataclass
class _Pedido:
    dados: bytes
    esperado: tuple[int, ...]
    tentativas: int = 2
    enviado_em: float = 0.0


class Pedaleira:
    TEMPO_LIMITE = 0.6   # s por pedido

    def __init__(self, transporte: Transporte,
                 ao_midi: Callable[[bytes], None] | None = None,
                 ao_evento: Callable[[object], None] | None = None,
                 ao_erro: Callable[[str, str], None] | None = None) -> None:
        self._t = transporte
        self.ao_midi = ao_midi or (lambda b: None)
        self.ao_evento = ao_evento or (lambda e: None)
        self.ao_erro = ao_erro or (lambda codigo, detalhe: None)
        self._parser = MidiStreamParser()
        self._fila: queue.Queue[_Pedido] = queue.Queue()
        self._pendente: _Pedido | None = None
        self._parar = threading.Event()
        self._thread = threading.Thread(target=self._rodar, name="pedaleira-serial", daemon=True)
        self.pedidos_concluidos = 0

    # ------------------------------------------------------------ ciclo de vida
    def iniciar(self) -> None:
        self._thread.start()

    def fechar(self) -> None:
        self._parar.set()
        if self._thread.is_alive():
            self._thread.join(timeout=1.0)
        try:
            self._t.close()
        except Exception:
            pass

    @property
    def ocupado(self) -> bool:
        return self._pendente is not None or not self._fila.empty()

    def pedidos_na_fila(self) -> int:
        return self._fila.qsize() + (1 if self._pendente else 0)

    # ------------------------------------------------------------ pedidos
    def pedir(self, dados: bytes) -> None:
        """Enfileira um comando SysEx que espera resposta."""
        cmd = dados[3]
        self._fila.put(_Pedido(dados, RESPOSTA_DE.get(cmd, ())))

    def ping(self) -> None:                       self.pedir(P.ping())
    def pedir_status(self) -> None:               self.pedir(P.pedir_status())
    def ler_config(self) -> None:                 self.pedir(P.get_config())
    def gravar_config(self, c: P.Config) -> None: self.pedir(P.set_config(c))
    def ler_preset(self, conj: int, idx: int) -> None: self.pedir(P.get_preset(conj, idx))
    def gravar_preset(self, p: P.Preset) -> None: self.pedir(P.set_preset(p))
    def confirmar_nomes(self) -> None:            self.pedir(P.commit())

    # ------------------------------------------------------------ thread
    def _rodar(self) -> None:
        while not self._parar.is_set():
            try:
                dados = self._t.read(256)
            except Exception as e:                # cabo removido, porta fechada...
                self.ao_erro("conexao_perdida", str(e))
                return
            if dados:
                for tipo, msg in self._parser.feed(dados):
                    if tipo == "midi":
                        if eh_mensagem_de_canal(msg):
                            self.ao_midi(msg)
                    else:
                        self._tratar_sysex(msg)
            self._despachar()

    def _tratar_sysex(self, msg: bytes) -> None:
        evento = P.decode(msg)
        if evento is None:
            return
        cmd = msg[3]
        if self._pendente and cmd in self._pendente.esperado:
            self._pendente = None
            self.pedidos_concluidos += 1
        self.ao_evento(evento)

    def _despachar(self) -> None:
        agora = time.monotonic()
        if self._pendente:
            if agora - self._pendente.enviado_em < self.TEMPO_LIMITE:
                return
            self._pendente.tentativas -= 1
            if self._pendente.tentativas <= 0:
                self.ao_erro("sem_resposta", f"0x{self._pendente.dados[3]:02X}")
                self._pendente = None
                return
            self._enviar(self._pendente)        # nova tentativa
            return
        try:
            pedido = self._fila.get_nowait()
        except queue.Empty:
            return
        if not pedido.esperado:                  # comando sem resposta
            self._t.write(pedido.dados)
            return
        self._pendente = pedido
        self._enviar(pedido)

    def _enviar(self, pedido: _Pedido) -> None:
        pedido.enviado_em = time.monotonic()
        try:
            self._t.write(pedido.dados)
        except Exception as e:
            self.ao_erro("falha_envio", str(e))
