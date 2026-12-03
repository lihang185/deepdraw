"""CPython 3.12/PySide6 mouse dispatch regression with the demo's real view."""
from PySide6 import QtCore, QtGui, QtWidgets
from main import MainWindow


def main():
    app = QtWidgets.QApplication([])
    window = MainWindow()
    window.setAttribute(QtCore.Qt.WA_DontShowOnScreen)
    window.show()
    app.processEvents()
    window.init_empty_model()
    view = window.view
    Qt = QtCore.Qt

    def send(kind, x, y, button, buttons, modifiers=Qt.NoModifier):
        event = QtGui.QMouseEvent(kind, QtCore.QPointF(x, y),
                                 QtCore.QPointF(x, y), button, buttons, modifiers)
        app.sendEvent(view, event)

    def drag(modifiers):
        send(QtCore.QEvent.MouseButtonPress, 200, 200, Qt.MiddleButton, Qt.MiddleButton, modifiers)
        send(QtCore.QEvent.MouseMove, 240, 220, Qt.NoButton, Qt.MiddleButton, modifiers)
        send(QtCore.QEvent.MouseButtonRelease, 240, 220, Qt.MiddleButton, Qt.NoButton, modifiers)
        assert view.pressButton == Qt.NoButton

    try:
        before = QtGui.QVector3D(view.camera.position)
        target = QtGui.QVector3D(view.camera.target)
        drag(Qt.NoModifier)
        assert (view.camera.position-before).length() > .01
        assert (view.camera.target-target).length() < .001
        before = QtGui.QVector3D(view.camera.target)
        drag(Qt.ShiftModifier)
        assert (view.camera.target-before).length() > .01

        calls = []
        class Probe:
            def draw(self, gl): pass
            def on_left_button_down(self, *args): calls.append('down')
            def on_left_button_up(self, *args): calls.append('up')
            def on_mouse_move(self, *args): calls.append('move')
        view.active_tool = Probe()
        view.setMouseTracking(True)
        send(QtCore.QEvent.MouseButtonPress, 200, 200, Qt.LeftButton, Qt.LeftButton)
        send(QtCore.QEvent.MouseMove, 210, 200, Qt.NoButton, Qt.LeftButton)
        send(QtCore.QEvent.MouseButtonRelease, 210, 200, Qt.LeftButton, Qt.NoButton)
        send(QtCore.QEvent.MouseMove, 220, 200, Qt.NoButton, Qt.NoButton)
        assert calls == ['down', 'move', 'up', 'move'], calls
        print('PASS middle orbit, Shift-middle pan, left dispatch and released hover')
    finally:
        window.close()


if __name__ == '__main__':
    main()
