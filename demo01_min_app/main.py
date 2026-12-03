import sys
import ast
import pprint
from PySide6.QtGui import QCursor, QVector3D
from engine import model_files
from PySide6 import QtWidgets
from PySide6.QtCore import Slot
from Ui_main_window import Ui_MainWindow

import core
from tool_select import SelectTool
from tool_draw_line import DrawLineTool
from tool_draw_rect import DrawRectTool
from tool_push import PushTool
from tool_offset import OffsetTool
from tool_guide_line import GuideLineTool
import operations



class MainWindow(QtWidgets.QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
    
    def init_system(self):
        self.init_empty_model()
        
        self.select_tool = SelectTool(self.view)
        self.draw_line_tool = DrawLineTool(self.view)
        self.draw_rect_tool = DrawRectTool(self.view)
        self.push_tool = PushTool(self.view)
        self.offset_tool = OffsetTool(self.view)
        self.guide_line_tool = GuideLineTool(self.view)
        
        self.view.SetActiveTool(self.select_tool)
        
        try:
            #hwnd = int(self.winId())
            core.license.start_with_title("DeepDraw HMI v1.0", "1.0")
        except core.license.LicenseError:
            QtWidgets.QMessageBox.critical(
                self,
                "授权失败",
                "无法启用受保护功能，请在官网上下载最新版本\n\n"
            )
            sys.exit(1)

    def closeEvent(self, event):
        self.view.ReleaseModel()
        model = core.active_model()
        model.DisableUndo()
        model.Release()
        model.Deactivate()

        super().closeEvent(event)
    
    def init_empty_model(self):
        model = core.Model()
        model.Activate()
        model.EnableUndo()
        core.set_active_model(model)
        # for view
        self.view.BindModel(model)
    
    #==================
    # Tool icon
    #==================
    @Slot()
    def on_actionSelect_triggered(self):
        self.view.SetActiveTool(self.select_tool)
    
    @Slot()
    def on_actionDrawLine_triggered(self):
        self.view.SetActiveTool(self.draw_line_tool)
    
    @Slot()
    def on_actionDrawRectangle_triggered(self):
        self.view.SetActiveTool(self.draw_rect_tool)
    
    @Slot()
    def on_actionPushPull_triggered(self):
        self.view.SetActiveTool(self.push_tool)
    
    @Slot()
    def on_actionOffset_triggered(self):
        self.view.SetActiveTool(self.offset_tool)
    
    @Slot()
    def on_actionGuideLine_triggered(self):
        self.view.SetActiveTool(self.guide_line_tool)
    
    @Slot()
    def on_actionUndo_triggered(self):
        #print("Undo")
        model = core.active_model()
        model.UndoManager().Undo()

        model.ClearSelection()
        self.view.MarkDirty()
        self.view.repaint()

    @Slot()
    def on_actionRedo_triggered(self):
        #print("Redo")
        model = core.active_model()
        model.UndoManager().Redo()

        model.ClearSelection()
        self.view.MarkDirty()
        self.view.repaint()
    
    @Slot()
    def on_actionTest_triggered(self):
        model = core.active_model()
        comp = model.GetActiveComponent()
        
        p1 = core.Vector3D(10, 10, 0)
        p2 = core.Vector3D(200, 10, 0)
        p3 = core.Vector3D(200, 200, 0)
        p4 = core.Vector3D(10, 200, 0)
        
        edge1 = comp.AddLine(p1, p2)
        edge2 = comp.AddLine(p2, p3)
        edge3 = comp.AddLine(p3, p4)
        edge4 = comp.AddLine(p4, p1)

        edge_ls = [edge1, edge2, edge3, edge4]
        comp.CheckModel(edge_ls, None)
        
        self.view.MarkDirty()
        self.view.repaint()

    #==================
    # Menu command
    #==================
    @Slot()
    def on_actionDumpCamera_triggered(self):
        camera = self.view.camera
        screen = QCursor.pos()
        mouse = self.view.mapFromGlobal(screen)
        self.camera_debug_data = {
            'position': camera.position.toTuple(),
            'target': camera.target.toTuple(),
            'up': camera.up.toTuple(),
            'fov': camera.fov,
            'mouse': (mouse.x(), mouse.y()),
            'screen_mouse': (screen.x(), screen.y()),
            'view_size': (self.view.width(), self.view.height()),
        }
        print('camera_debug_data = ' + pprint.pformat(self.camera_debug_data))

    @Slot()
    def on_actionRestoreCamera_triggered(self):
        text, ok = QtWidgets.QInputDialog.getMultiLineText(
            self, "恢复视角并拾取", "粘贴 F5 输出的 camera_debug_data：",
            pprint.pformat(getattr(self, 'camera_debug_data', {})))
        if not ok:
            return
        try:
            text = text.strip()
            if text.startswith('camera_debug_data ='):
                text = text.split('=', 1)[1].strip()
            data = ast.literal_eval(text)
            position = QVector3D(*data['position'])
            target = QVector3D(*data['target'])
            up = QVector3D(*data['up'])
            fov = float(data['fov'])
            x, y = map(int, data['mouse'])
            width, height = map(int, data['view_size'])
            if width <= 0 or height <= 0 or not 0 < fov < 180:
                raise ValueError('无效的视口大小或视角')
        except Exception as error:
            QtWidgets.QMessageBox.warning(self, "调试数据错误", str(error))
            return
        self.resize(self.width() + width - self.view.width(),
                    self.height() + height - self.view.height())
        camera = self.view.camera
        camera.position, camera.target, camera.up = position, target, up
        camera.fov = fov
        camera.compute()
        _, self.view.camera_matrix_inv = self.view.ComputeCameraMatrix()
        self.view.repaint()
        # Use the same inference and debug drawing as interactive DrawLineTool.
        self.view.SetActiveTool(self.draw_line_tool)
        point = self.draw_line_tool.get_point(x, y)
        self.draw_line_tool.cur_point = point
        print('DrawLineTool.get_point:', (x, y))
        print('Position:', (point.x, point.y, point.z))
        self.view.repaint()

    @Slot()
    def on_actionOpen_triggered(self):
        filename, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, "打开模型", "", "DeepDraw 模型 (*.dim)")
        if not filename:
            return
        self.view.SetActiveTool(self.select_tool)
        old_model = core.active_model()
        model = core.Model()
        model.Activate()
        try:
            model_files.load_sketchup_model(model, filename)
        except Exception as error:
            model.Release()
            model.Deactivate()
            old_model.Activate()
            QtWidgets.QMessageBox.warning(self, "打开失败", str(error))
            return
        self.select_tool.pick_helper.Reset()
        self.view.ReleaseModel()
        old_model.DisableUndo()
        old_model.Release()
        old_model.Deactivate()
        model.Activate()
        model.EnableUndo()
        core.set_active_model(model)
        self.view.BindModel(model)
        self.view.SetActiveTool(self.select_tool)
        self.view.MarkDirty()
        self.view.repaint()

    @Slot()
    def on_actionDelete_triggered(self):
        model = core.active_model()
        operations.op_delete_selected(model)
        # update view
        self.view.MarkDirty()
        self.view.repaint()


    @Slot()
    def on_actionDeleteAllGuide_triggered(self):
        model = core.active_model()
        operations.op_delete_all_guide_lines(model)
        # update view
        self.view.MarkDirty()
        self.view.repaint()


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    
    MainWindow = MainWindow()
    MainWindow.show()
    MainWindow.init_system()
    sys.exit(app.exec())
