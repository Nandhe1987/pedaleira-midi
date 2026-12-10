"""Ponto de entrada (usado também pelo PyInstaller para gerar o .exe)."""
from pedaleira_app.gui.main_window import main

if __name__ == "__main__":
    raise SystemExit(main())
