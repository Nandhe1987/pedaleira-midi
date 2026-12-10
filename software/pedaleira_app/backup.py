"""Backup das configurações e presets em arquivo JSON."""
from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from . import protocol as P

VERSAO_BACKUP = 1


def salvar(caminho: str | Path, config: P.Config,
           presets: dict[int, list[P.Preset]], fw: str = "") -> None:
    dados = {
        "formato": "pedaleira-midi-backup",
        "versao": VERSAO_BACKUP,
        "criado_em": datetime.now().isoformat(timespec="seconds"),
        "firmware": fw,
        "config": asdict(config),
        "presets": {
            "blackbox": [{"idx": p.idx, "blocos": p.blocos, "nome": p.nome}
                         for p in presets.get(P.CONJ_BLACKBOX, [])],
            "pc": [{"idx": p.idx, "blocos": p.blocos, "nome": p.nome}
                   for p in presets.get(P.CONJ_PC, [])],
        },
    }
    Path(caminho).write_text(json.dumps(dados, indent=2, ensure_ascii=False), encoding="utf-8")


def carregar(caminho: str | Path) -> tuple[P.Config, dict[int, list[P.Preset]]]:
    dados = json.loads(Path(caminho).read_text(encoding="utf-8"))
    if dados.get("formato") != "pedaleira-midi-backup":
        raise ValueError("Este arquivo não é um backup da Pedaleira MIDI.")
    c = dados["config"]
    config = P.Config(
        brilho=int(c["brilho"]), janela_ms=int(c["janela_ms"]),
        cc_usb=[int(v) for v in c["cc_usb"]][:4], cc_ble=[int(v) for v in c["cc_ble"]][:4],
        cores=[tuple(int(x) for x in cor) for cor in c["cores"]][:8])
    presets: dict[int, list[P.Preset]] = {}
    for conj, chave in ((P.CONJ_BLACKBOX, "blackbox"), (P.CONJ_PC, "pc")):
        presets[conj] = [P.Preset(conj, int(p["idx"]), int(p["blocos"]) & 0x0F,
                                  P.limpar_nome(p.get("nome", "")))
                         for p in dados["presets"].get(chave, [])]
    return config, presets
