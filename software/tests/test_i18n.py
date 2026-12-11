"""Todas as frases existem nos 3 idiomas, com os mesmos campos {..}."""
import re

from pedaleira_app import i18n


def campos(texto):
    return sorted(re.findall(r"\{(\w+)", texto))


def test_todas_as_chaves_traduzidas_com_os_mesmos_campos():
    for chave, textos in i18n.TEXTOS.items():
        assert set(textos) == set(i18n.IDIOMAS), f"{chave}: faltam idiomas"
        base = campos(textos["pt"])
        for cod, texto in textos.items():
            assert texto.strip(), f"{chave}/{cod} vazio"
            assert campos(texto) == base, f"{chave}/{cod}: campos diferentes"


def test_idioma_do_sistema():
    assert i18n.do_sistema("pt_BR") == "pt"
    assert i18n.do_sistema("es_AR") == "es"
    assert i18n.do_sistema("en_US") == "en"
    assert i18n.do_sistema("de_DE") == "en"      # sem tradução: inglês


def test_traducao_e_formatacao():
    i18n.definir("es")
    assert i18n.t("presets.enviar_n", n=3) == "Enviar cambios (3)"
    i18n.definir("pt")
    assert i18n.t("presets.enviar_n", n=3) == "Enviar alterações (3)"


def test_todas_as_chaves_usadas_no_codigo_existem():
    from pathlib import Path
    raiz = Path(__file__).resolve().parents[1] / "pedaleira_app"
    usadas = set()
    for arq in raiz.rglob("*.py"):
        usadas |= set(re.findall(r"""\bt\(\s*["']([\w.]+)["']""", arq.read_text(encoding="utf-8")))
    faltando = {c for c in usadas if "." in c} - set(i18n.TEXTOS)
    assert not faltando, f"chaves sem tradução: {faltando}"
