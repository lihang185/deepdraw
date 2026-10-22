"""Single base entry point, shared by source and packaged application."""
import sys

# Keep Qt alive until interpreter shutdown: extension managers retain windows.
_application = None

def main():
    global _application
    if len(sys.argv) > 1 and sys.argv[1] == '--convert-openskp':
        del sys.argv[1]
        from importers.openskp.convert import main as convert
        convert()
        return 0
    from PySide2 import QtWidgets
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
    _application = app
    app.setApplicationName('DeepDraw Base')
    from app.main_window import EditorMainWindow
    from app.paths import DATA
    startup = DATA / 'ren.dim'
    window=EditorMainWindow(startup_model=startup if startup.is_file() else None)
    window.show()
    return app.exec_()
