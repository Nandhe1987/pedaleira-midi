from pedaleira_app import backup, protocol as P


def test_backup_ida_e_volta(tmp_path):
    c = P.Config(brilho=90)
    presets = {0: [P.Preset(0, 0, 0b1000, "Clean")], 1: [P.Preset(1, 3, 0b0011, "Ácido")]}
    arq = tmp_path / "b.json"
    backup.salvar(arq, c, presets, "1.0")
    c2, p2 = backup.carregar(arq)
    assert c2.brilho == 90 and c2.cores == c.cores
    assert p2[0][0].nome == "Clean" and p2[1][0].nome == "Acido" and p2[1][0].blocos == 3
