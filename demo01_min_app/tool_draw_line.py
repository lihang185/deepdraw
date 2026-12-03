import core

class DrawLineTool(core.IBaseTool):
    def __init__(self, view):
        super().__init__(view.view_proxy)
        self.view = view
        self.activate()

    def reset(self):
        self.is_first_point = True
        self.first_point = None
        self.prev_point = None
        self.cur_point = None

    def activate(self):
        self.input = core.InputSnapResolver(self.view.view_proxy)
        #启动鼠标追踪
        self.view.setMouseTracking(True)

        self.reset()

    def deactivate(self):
        #关闭鼠标追踪
        self.view.setMouseTracking(False)

    def draw(self, gl):
        self.input.Draw()

        if self.is_first_point == False:
            gl.glColor3f(0.0, 0.0, 0.0)

            p1 = self.prev_point
            p2 = self.cur_point

            gl.glBegin(gl.GL_LINES)
            gl.glVertex3d(p1.x, p1.y, p1.z )
            gl.glVertex3d(p2.x, p2.y, p2.z )
            gl.glEnd()

        #===============
        #for debug
        #===============
        self.draw_pick_pts(gl)
        self.draw_picked_edges(gl)
        #self.draw_pick_dbg(gl)
        self.draw_picked_face_inset(gl)

    def draw_picked_face_inset(self, gl):
        """Draw a 2 cm inward miter offset of the picked outer loop only."""

        offset = 1

        picked = self.input.pick_helper.PickedFace()
        if picked is None:
            return
        loop = picked.e.GetOuterLoop()
        if loop is None:
            return
        matrix = picked.matrix()
        points = [matrix.Transform(eu.GetStartVertex().Pos())
                  for eu in loop.EnumEdgeUse()]
        if len(points) < 3:
            return
        # Work in world centimetres, including scaled component instances.
        normal = core.Vector3D(0, 0, 0)
        origin = points[0]
        for i in range(len(points)):
            normal = normal + (points[i-1] - origin).Cross(points[i] - origin)
        if normal.Length() < core.EPS:
            return
        normal = normal.Normalized()
        lines = []
        for i, point in enumerate(points):
            direction = points[(i+1) % len(points)] - point
            if direction.Length() < core.EPS:
                return
            direction = direction.Normalized()
            inward = normal.Cross(direction).Normalized()
            lines.append(core.StraightLine(point.MoveForward(inward, offset), direction))
        inset = []
        for i, line in enumerate(lines):
            ok, distance, _ = core.StraightLine.ComputeNearestPoint(lines[i-1], line)
            inset.append(lines[i-1].PointAt(distance) if ok else line.orig)
        gl.glPushAttrib(gl.GL_ENABLE_BIT | gl.GL_CURRENT_BIT | gl.GL_LINE_BIT)
        try:
            gl.glDisable(gl.GL_DEPTH_TEST)
            gl.glColor3f(1.0, 0.0, 0.0)
            gl.glLineWidth(1.0)
            gl.glBegin(gl.GL_LINE_LOOP)
            for point in inset:
                gl.glVertex3d(point.x, point.y, point.z)
            gl.glEnd()
        finally:
            gl.glPopAttrib()

    def draw_pick_pts(self, gl):
        mark_size = self.view.camera_zoom * 0.01;

        gl.glColor3f(1.0, 0.0, 0.0);
        for pt in self.input.pick_helper.face_pick_pts:
            p2 = core.Vector3D(pt.x, pt.y, pt.z+mark_size)
            core.draw_line(pt, p2, gl)
            #core.draw_target_with_size(pt, mark_size, gl)

    def draw_picked_edges(self, gl):
        gl.glDepthFunc(gl.GL_LEQUAL)
        gl.glDisable(gl.GL_DEPTH_TEST)

        gl.glLineWidth(1)
        gl.glColor3f(0.0, 1.0, 0.0);
        for item in self.input.pick_helper.GetPicked():
            e = item.e
            if type(e) is core.Edge:
                m = item.matrix()
                p1 = m.Transform(item.e.start_vertex.p)
                p2 = m.Transform(item.e.end_vertex.p)
                core.draw_line(p1, p2, gl)
        gl.glLineWidth(1)

        gl.glEnable(gl.GL_DEPTH_TEST)
        gl.glDepthFunc(gl.GL_LESS)

    def draw_pick_dbg(self, gl):
        gl.glDepthFunc(gl.GL_LEQUAL)
        gl.glDisable(gl.GL_DEPTH_TEST)

        gl.glLineWidth(1)
        gl.glColor3f(0.0, 1.0, 0.0);
        for item in self.input.pick_helper.pick_test_edges:
            p1 = item.m.Transform(item.e.start_vertex.p)
            p2 = item.m.Transform(item.e.end_vertex.p)
            core.draw_line(p1, p2, gl)
        gl.glLineWidth(1)

        gl.glEnable(gl.GL_DEPTH_TEST)
        gl.glDepthFunc(gl.GL_LESS)

    def add_new_line(self):
        model = core.active_model()
        comp = model.GetActiveComponent()

        new_edge = comp.AddLine(self.prev_point, self.cur_point)

        edge_ls = [new_edge]

        manager = core.MergeEventManager()
        merge_controller = core.MergeOperation(comp, edge_ls, manager)
        merge_controller.Compute()

        rs = manager.GetEvents()
        print(rs)

        #comp.CheckModel(edge_ls, None)

        self.view.MarkDirty()
        self.view.repaint()

    def get_point(self, px, py):
        self.input.Reset()
        ok = self.input.Inference2(px, py, 12, None, None )
        assert ok

        point = self.input.Position()
        return point

    def on_left_button_down(self, pos, mod):
        px = pos.x()
        py = pos.y()

        new_point = self.get_point(px, py)

        if self.is_first_point:
            self.first_point = new_point
            self.is_first_point = False
        else:
            # create line
            self.add_new_line()

        self.prev_point = self.cur_point = new_point

    def on_left_button_up(self, pos):
        pass

    def on_mouse_move(self, pos, modifiers):
        px = pos.x()
        py = pos.y()

        new_point = self.get_point(px, py)

        self.cur_point = new_point

    def on_cancel(self):
        self.reset()


class TestInputTool(core.IBaseTool):
    def __init__(self, view):
        super().__init__(view.view_proxy)
        self.view = view
        self.activate()

    def activate(self):
        self.input = core.InputSnapResolver(self.view.view_proxy)
        #启动鼠标追踪
        self.view.setMouseTracking(True)

    def deactivate(self):
        #关闭鼠标追踪
        self.view.setMouseTracking(False)

    def draw(self, gl):
        self.input.Draw()

    def on_left_button_down(self, pos, mod):
        pass

    def on_left_button_up(self, pos):
        pass

    def on_mouse_move(self, pos, modifiers):
        px = pos.x()
        py = pos.y()

        self.input.Reset()

        ok = self.input.Inference(px, py, None, None )
        assert ok

        self.cur_point = self.input.Position()
