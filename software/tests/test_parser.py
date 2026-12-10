from pedaleira_app.midi_parser import MidiStreamParser


def test_midi_sysex_e_lixo_misturados():
    p = MidiStreamParser()
    fluxo = b"ets Jun  8 2016 boot\r\n" + bytes([0xC0, 5, 0xB0, 80, 127, 0xF0, 0x7D, 0x50, 0x02, 1, 2, 0xF7, 0xB0, 81, 0])
    out = p.feed(fluxo)
    assert out == [("midi", bytes([0xC0, 5])), ("midi", bytes([0xB0, 80, 127])),
                   ("sysex", bytes([0xF0, 0x7D, 0x50, 0x02, 1, 2, 0xF7])), ("midi", bytes([0xB0, 81, 0]))]


def test_mensagem_partida_em_pedacos():
    p = MidiStreamParser()
    assert p.feed(bytes([0xB0, 80])) == []
    assert p.feed(bytes([127])) == [("midi", bytes([0xB0, 80, 127]))]
