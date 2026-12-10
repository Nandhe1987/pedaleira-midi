"""O programa não pode travar em computadores sem sistema de MIDI."""
from pedaleira_app import midi_out


class _RtmidiQuebrado:
    class MidiOut:
        def __init__(self):
            raise SystemError("MidiOutAlsa::initialize: error creating ALSA sequencer client object.")


def test_sem_sistema_de_midi_nao_trava(monkeypatch):
    monkeypatch.setattr(midi_out, "rtmidi", _RtmidiQuebrado)
    assert midi_out.disponivel() is False
    assert midi_out.listar_portas() == []
    assert midi_out.pode_criar_virtual() is False
    assert "ALSA" in midi_out.motivo_indisponivel()


def test_sem_biblioteca_nao_trava(monkeypatch):
    monkeypatch.setattr(midi_out, "rtmidi", None)
    assert midi_out.disponivel() is False
    assert midi_out.listar_portas() == []
