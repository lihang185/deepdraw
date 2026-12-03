"""Regenerate Qt6 UI/resources, or check them with --check."""
import subprocess
import sys
from pathlib import Path
import PySide6

root = Path(__file__).resolve().parent
qt = Path(PySide6.__file__).parent
for executable, source, target in (
    ('uic.exe', 'main_window.ui', 'Ui_main_window.py'),
    ('rcc.exe', 'res.qrc', 'res_rc.py'),
):
    result = subprocess.run([str(qt / executable), '-g', 'python', source],
                            cwd=str(root), check=True, stdout=subprocess.PIPE)
    text = result.stdout.decode('utf-8').replace('\r\n', '\n')
    output = root / target
    if '--check' in sys.argv:
        if not output.exists() or output.read_text(encoding='utf-8') != text:
            raise SystemExit('Regenerate: ' + target)
    else:
        output.write_text(text, encoding='utf-8')
    print('OK:', target)
