"""Isolated worker dispatched by editor.py --convert-openskp source.skp output.dim."""
from pathlib import Path
import sys

_application = None


def main():
    global _application
    if len(sys.argv) != 3:
        raise ValueError('Usage: editor.py --convert-openskp source.skp output.dim')
    from PySide2.QtWidgets import QApplication
    from engine import core
    from .import_model import convert
    _application = QApplication.instance() or QApplication([])
    core.CModel.InitSystem()
    for warning in convert(Path(sys.argv[1]), Path(sys.argv[2])):
        print('WARNING: ' + warning, flush=True)
    print('OpenSKP import complete: editor2, DAI', flush=True)
