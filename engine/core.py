from .native import editor2
    
core = editor2

# File IO    
#init_global = editor2.init_global
#LoadFromFile = editor2.LoadFromFile
#SaveToFile = editor2.SaveToFile


#Entity
Vector2D = editor2.Vector2D
Vector3D = editor2.Vector3D
Plane = editor2.Plane
Matrix33 = editor2.Matrix33
Matrix = editor2.Matrix
BoundingBox = editor2.BoundingBox
Bounds2D = editor2.Bounds2D
SectionPlane = editor2.SectionPlane
Layer = editor2.Layer
StraightLine = editor2.StraightLine

Entity = editor2.Entity
ValidityMessage = editor2.ValidityMessage
DrawingElement = editor2.DrawingElement
EntityCollector = editor2.EntityCollector
if not hasattr(editor2, "EntityFactory"):
    raise ImportError(
        "DeepDraw requires a native binding with EntityFactory. "
        "Update the editor2 binary for this Python version; "
        "the updated Python 3.12 binding can be used in the meantime."
    )
EntityFactory = editor2.EntityFactory
MergeOperation = editor2.MergeOperation
MergeEvent = editor2.MergeEvent
MergeEventManager = editor2.MergeEventManager
MergeEventIntersect = editor2.MergeEventIntersect
MergeEventSplitEdge = editor2.MergeEventSplitEdge
if hasattr(editor2, 'MergeEventSplitFace'):
    MergeEventSplitFace = editor2.MergeEventSplitFace
MergeEventFindFace = editor2.MergeEventFindFace
MergeEventFaceAddHole = editor2.MergeEventFaceAddHole
MergeEventFaceRemoveHole = editor2.MergeEventFaceRemoveHole
MergeEventFaceCombineTwoLoop = editor2.MergeEventFaceCombineTwoLoop
IChangeListener = editor2.IChangeListener
Vertex = editor2.Vertex
Edge = editor2.Edge
Curve = editor2.Curve
EdgeRef = editor2.EdgeRef
Loop = editor2.Loop
Face = editor2.Face

Circle3d = editor2.Circle3d
Arc3d = editor2.Arc3d
ArcCurve = editor2.ArcCurve

TriangleMesh = editor2.TriangleMesh
UVHelper = editor2.UVHelper
FaceTextureCoords = editor2.FaceTextureCoords
GuideLine = editor2.GuideLine
#CGuidePoint
FileBlock = editor2.FileBlock
Texture = editor2.Texture
Material = editor2.Material
Component = editor2.Component
ComponentDefinition = editor2.ComponentDefinition
ComponentInstance = editor2.ComponentInstance
Model = editor2.Model
ModelData = editor2.ModelData


IView = editor2.IView
IBaseTool = editor2.IBaseTool
IEntityFilter = editor2.IEntityFilter

PickResolver = editor2.PickResolver
InputSnapResolver = editor2.InputSnapResolver


#import ui_manager 
#UIManager = ui_manager.UIManager

#
EPS = 0.001
EPS2 = EPS*EPS

class PressState:
    press_first = 1, 
    press_second = 2

def gEnableUndo():
    m = Entity.GetUndoManager()
    if m:
        return Entity.IsUndoEnabled()
    return False

def gUndoManager():
    return Entity.GetUndoManager()

def EnumTrianglesOfTriMesh(triMesh):
    num = triMesh.GetNumTriangles()
    for i in range(num):
        t = triMesh.GetTriangle(i)
        ti = [t.a, t.b, t.c]
        yield ti

def EnumTriangles(comp):
    count = comp.GetNumEntities()
    for i in range(count):
        e = comp.GetEntity(i)
        if type(e) is Face:
            triMesh = e.GetTriangleMesh()
            for triangle in EnumTrianglesOfTriMesh(triMesh):
                ##############
                # each indices in triangle
                vs = [triMesh.GetVertex(idx) for idx in triangle]
                yield vs

class EntityFilter(editor2.IEntityFilter):
    def __init__(self, func):
        super().__init__()
        self.func = func
    
    def Test(self, e):
        if self.func:
            return self.func(e)
        return True

def set_active_model(in_model):
    global model
    model = in_model


model = None

def active_model():
    global model
    return model
    
def set_active_view(in_view):
    global view
    view = in_view

def active_view():
    global view
    return view

class SnapType:
    none = 100
    axis = 1
    vertex = 2
    intersection = 3
    guide_line = 4
    edge_center = 5
    edge = 6
    face = 7
    other_point = 8
    last_point_axis = 9
    ref_point_intersect = 10
    axis_plane = 11
    model_entity = 12




#==================
# utils
#==================
def draw_line( p1, p2, gl):
    gl.glBegin(gl.GL_LINES)
    gl.glVertex3d(p1.x, p1.y, p1.z )
    gl.glVertex3d(p2.x, p2.y, p2.z )
    gl.glEnd()

def draw_target_with_size(p, size, gl):
    if p is None:
        return
    
    S = size
    
    gl.glColor3f(0.0, 0.0, 1.0);
    gl.glBegin(gl.GL_LINES)
    gl.glVertex3d(p.x-S, p.y, p.z )
    gl.glVertex3d(p.x+S, p.y, p.z )
    gl.glEnd()
    
    gl.glBegin(gl.GL_LINES)
    gl.glVertex3d(p.x,  p.y-S,  p.z )
    gl.glVertex3d(p.x,  p.y+S,  p.z )
    gl.glEnd()
    
    gl.glBegin(gl.GL_LINES)
    gl.glVertex3d(p.x,  p.y,  p.z-S  )
    gl.glVertex3d(p.x,  p.y,  p.z+S )
    gl.glEnd()

def draw_target_with_size_color(p, size, gl):
    if p is None:
        return
    
    S = size
    
    gl.glBegin(gl.GL_LINES)
    gl.glVertex3d(p.x-S, p.y, p.z )
    gl.glVertex3d(p.x+S, p.y, p.z )
    gl.glEnd()
    
    gl.glBegin(gl.GL_LINES)
    gl.glVertex3d(p.x,  p.y-S,  p.z )
    gl.glVertex3d(p.x,  p.y+S,  p.z )
    gl.glEnd()
    
    gl.glBegin(gl.GL_LINES)
    gl.glVertex3d(p.x,  p.y,  p.z-S  )
    gl.glVertex3d(p.x,  p.y,  p.z+S )
    gl.glEnd()
    
def edge_to_ray(e):
    p1 = e.GetStartVertex().Pos()
    p2 = e.GetEndVertex().Pos()

    orig = p1
    diff = p2 - p1
    len = diff.Length()
    dir = diff.Normalized()
    
    return orig, dir, len
