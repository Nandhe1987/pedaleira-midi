from pedaleira_app import protocol as P


def test_frame_e_nibbles():
    assert P.ping() == bytes([0xF0, 0x7D, 0x50, 0x01, 0xF7])
    assert P.nib(0xAB) == [0x0A, 0x0B]
    assert P.unnib(0x0A, 0x0B) == 0xAB


def test_config_ida_e_volta():
    c = P.Config(brilho=200, janela_ms=120, cc_usb=[10, 11, 12, 13], cc_ble=[0, 2, 3, 4],
                 cores=[(255, 0, 1)] * 8)
    sx = bytes([0xF0, 0x7D, 0x50, P.CMD_CONFIG, *P.encode_config(c), 0xF7])
    d = P.decode(sx)
    assert d == c


def test_nome_limpo_sem_acentos_e_cortado():
    assert P.limpar_nome("Solo Ação Distorção Pesada!") == "Solo Acao Distor"
    p = P.set_preset(P.Preset(0, 5, 0b1010, "Lead"))
    assert p[4:8] == bytes([0, 5, 0b1010, ord("L")])


def test_decode_ignora_sysex_de_outros():
    assert P.decode(bytes([0xF0, 0x41, 0x10, 0x01, 0xF7])) is None
