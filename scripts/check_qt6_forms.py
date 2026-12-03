"""Qt6 form smoke check; promoted viewports are placeholders, not engine tests."""
import importlib
import os
from pathlib import Path
import sys
import types
import xml.etree.ElementTree as ET
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from PySide6 import QtCore, QtGui, QtWidgets
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
app = QtWidgets.QApplication([])
count = 0
for folder, package in ((root/'engine/ui', 'engine.ui'), (root/'app/ui', 'app.ui'),
                        (root/'player/ui', 'player.ui'), (root/'demo01_min_app', '')):
    if not folder.is_dir(): continue
    sys.path.insert(0, str(folder))
    for form in sorted(folder.glob('*.ui')):
        generated = form.with_name('Ui_' + form.stem + '.py')
        if not generated.is_file(): continue
        tree = ET.parse(form).getroot()
        for custom in tree.findall('./customwidgets/customwidget'):
            module_name = custom.findtext('header')
            cls = custom.findtext('class')
            module = sys.modules.setdefault(module_name, types.ModuleType(module_name))
            setattr(module, cls, type(cls, (QtWidgets.QWidget,), {}))
        name = (package + '.' if package else '') + generated.stem
        module = importlib.import_module(name)
        ui_class = getattr(module, 'Ui_' + tree.findtext('class'))
        widget_class = getattr(QtWidgets, tree.find('widget').get('class'))
        widget = widget_class()
        ui = ui_class()
        ui.setupUi(widget)
        ui.retranslateUi(widget)
        widget.ensurePolished()
        for action in widget.findChildren(QtGui.QAction):
            if action.isEnabled(): action.trigger()
        count += 1
        widget.close()
        widget.deleteLater()
    sys.path.pop(0)
app.sendPostedEvents(None, QtCore.QEvent.DeferredDelete)
for resource_folder in ('engine/ui', 'assets', 'demo01_min_app'):
    for qrc in (root / resource_folder).glob('*.qrc'):
        for group in ET.parse(qrc).getroot().findall('qresource'):
            for entry in group.findall('file'):
                key = ':/' + '/'.join((group.get('prefix', '').strip('/'), entry.get('alias', entry.text))).lstrip('/')
                assert QtCore.QResource(key).isValid(), key
assert not any(name.startswith('PySide2') for name in sys.modules)
print('QT6_FORMS_OK:', count, '(promoted viewports replaced; native engine not exercised)')
