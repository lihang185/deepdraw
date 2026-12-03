import sys
import struct

if sys.version_info[:2] != (3, 12) or struct.calcsize('P') != 8:
    raise ImportError('DeepDraw requires CPython 3.12 x64')

try:
    import editor2
except ImportError as error:
    raise ImportError('Install editor2.cp312-win_amd64.pyd and its matching DLLs beside main.py') from error
    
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
#Bounds2D = editor2.Bounds2D
StraightLine = editor2.StraightLine

Entity = editor2.Entity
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
EntityFactory = editor2.EntityFactory
MergeEventManager = editor2.MergeEventManager
Model = editor2.Model
ModelData = editor2.ModelData
GeomFilterVolume = editor2.GeomFilterVolume
MergeOperation = editor2.MergeOperation

SimpleDraw = editor2.SimpleDraw
RBaseMaterial = editor2.BaseMaterial
RFaceGroup = editor2.FaceGroup
RMaterialGroup = editor2.MaterialGroup
REdgeGroup = editor2.EdgeGroup
#CDrawListCache = editor2.CDrawListCache
#CVertexArrayCache = editor2.CVertexArrayCache
RVBOCache = editor2.VBOCache
RFilteredInstance = editor2.FilteredInstance

IView = editor2.IView
IBaseTool = editor2.IBaseTool
IEntityFilter = editor2.IEntityFilter

PickResolver = editor2.PickResolver
InputSnapResolver = editor2.InputSnapResolver
license = editor2.license

init_opengl = editor2.init_opengl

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
    count = comp.getNumEntities()
    for i in range(count):
        e = comp.getEntity(i)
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
    
    gl.glColor3f(0.0, 0.0, 1.0)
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
