from .model_data import ModelData, RECORD_FIELDS, model_extensions
MAGIC = b'DeepDrawDIM\x00\x05\n'
from . import core
from .entity_refs import named_members

#====================#
# Vector3D
#====================#
def load_Vector3D(x, y, z):
    return core.Vector3D.Load(x, y, z)
def save_Vector3D(a):
    return load_Vector3D, (a.x, a.y, a.z)
#====================#
# Plane
#====================#
def load_Plane(x, y, z, w):
    return core.Plane.Load(x, y, z, w)
def save_Plane(a):
    return load_Plane, (a.x, a.y, a.z, a.w)

def load_Circle3d(center, xaxis, plane, radius, yaxis):
    circle=core.Circle3d()
    circle.center,circle.xaxis,circle.plane=center,xaxis,plane
    circle.radius,circle.yaxis=radius,yaxis
    return circle

def save_Circle3d(circle):
    return load_Circle3d,(circle.center,circle.xaxis,circle.plane,circle.radius,circle.yaxis)

def load_Arc3d(center, xaxis, plane, radius, yaxis, start_angle, end_angle):
    arc=core.Arc3d()
    arc.center,arc.xaxis,arc.plane=center,xaxis,plane
    arc.radius,arc.yaxis=radius,yaxis
    arc.start_angle,arc.end_angle=start_angle,end_angle
    return arc

def save_Arc3d(arc):
    return load_Arc3d,(arc.center,arc.xaxis,arc.plane,arc.radius,arc.yaxis,arc.start_angle,arc.end_angle)

def load_Curve(first_edge, last_edge, num_edges, is_polygon):
    return core.Curve.Load(first_edge,last_edge,num_edges,is_polygon)

def save_Curve(curve):
    return load_Curve,(curve.GetFirstEdge(),curve.GetLastEdge(),len(curve.GetEdges()),curve.is_polygon)

def load_ArcCurve(arc, first_edge, last_edge, num_edges, is_polygon):
    return core.ArcCurve.Load(arc,first_edge,last_edge,num_edges,is_polygon)

def save_ArcCurve(curve):
    return load_ArcCurve,(curve.arc,curve.GetFirstEdge(),curve.GetLastEdge(),len(curve.GetEdges()),curve.is_polygon)
#====================#
# Matrix33
#====================#
def load_Matrix33(d):
    return core.Matrix33.Load(d)
def save_Matrix33(m):
    d = []
    for i in range(3):
        for j in range(3):
            v = m.get(i, j)
            d.append(v)
    return load_Matrix33, (d, )
#====================#
# Matrix
#====================#
def load_Matrix(d, scale, is_identity, is_orthogonal):
    return core.Matrix.Load(d, scale, is_identity, is_orthogonal)
def save_Matrix(m):
    d = []
    for i in range(4):
        for j in range(3):
            v = m.get(i, j)
            d.append(v)
    return load_Matrix, (
        d, 
        m.scale, 
        m.is_identity, 
        m.is_orthogonal
    )
#====================#
# Vertex
#====================#
def load_Vertex(p):
    return core.Vertex.Load(p)
def save_Vertex(v):
    p = v.p
    return load_Vertex, (p, )
#====================#
# Edge
#====================#
def load_Edge(is_hide, v1, v2, is_soft, is_smooth):
    return load_Edge_r2(is_hide, None, v1, v2, is_soft, is_smooth)

def load_Edge_r2(is_hide, layer, v1, v2, is_soft, is_smooth):
    return core.Edge.Load(is_hide, layer, v1, v2, is_soft, is_smooth)
def save_Edge(edge):
    v1 = edge.GetStartVertex()
    v2 = edge.GetEndVertex()
    assert v1 and v2
    assert type(v1) is core.Vertex
    assert type(v2) is core.Vertex
    assert v1 is not v2
    is_hide = edge.IsHide()
    data = (
        is_hide, 
        edge.GetLayer(),
        v1, 
        v2, 
        edge.IsSoft(), 
        edge.IsSmooth(), 
    )
    return load_Edge_r2, data
#====================#
# EdgeRef
#====================#
def load_EdgeRef(edge, is_edge_reversed):
    return core.EdgeRef.Load(edge, is_edge_reversed)
def save_EdgeRef(eu):
    return load_EdgeRef, (
        eu.GetEdge(), 
        eu.IsEdgeReversed()
    )
#====================#
# Loop
#====================#
def load_Loop(is_outer_loop, is_convex, eu_list):
    return core.Loop.Load(is_outer_loop, is_convex, eu_list)
def save_Loop(loop):
    eu_list = list(loop.EnumEdgeUse())
    return load_Loop, (
        loop.IsOuterLoop(), 
        loop.IsConvex(), 
        eu_list
    )
#====================#
# Face
#====================#
def load_Face(is_hide, plane, loops, mat, texcoord):
    return load_Face_r2(is_hide, None, plane, loops, mat, texcoord)

def load_Face_r2(is_hide, layer, plane, loops, mat, texcoord):
    return core.Face.Load(is_hide, layer, plane, loops, mat, texcoord)
def save_Face(face):
    is_hide = face.IsHide()
    loops = list(face.EnumLoops())
    return load_Face_r2, (
        is_hide, 
        face.GetLayer(),
        face.GetPlane(), 
        loops, 
        face.GetMaterial(), 
        face.GetTextureCoords()
    )
#====================#
# FaceTextureCoords
#====================#
_loaded_texture_coords = {}

def load_FaceTextureCoords(m):
    coords = core.FaceTextureCoords.Load(m)
    # Compatibility for bindings without a UV getter: preserve imported data.
    if not hasattr(coords, 'GetFrontTextureCoords'):
        _loaded_texture_coords[coords.GetID()] = m
    return coords
def save_FaceTextureCoords(tc):
    if hasattr(tc, 'GetFrontTextureCoords'):
        matrix = tc.GetFrontTextureCoords()
    else:
        matrix = _loaded_texture_coords.get(tc.GetID())
        if matrix is None:
            raise RuntimeError('Cannot export new UV coordinates: native binding needs GetFrontTextureCoords')
    return load_FaceTextureCoords, (matrix, )

def release_texture_records():
    _loaded_texture_coords.clear()
#====================#
# GuideLine
#====================#
def load_GuideLine(orig, dir):
    return core.GuideLine.Load(orig, dir)
def save_GuideLine(guide):
    return load_GuideLine, (guide.orig, guide.dir)

def load_SectionPlane(plane, bounds, hidden, is_active=True):
    section = core.SectionPlane.Load(plane, is_active)
    box = core.Bounds2D()
    box.min_x, box.min_y, box.max_x, box.max_y = bounds
    section.bounds = box
    section.is_active = is_active
    section.SetHide(hidden)
    return section

def save_SectionPlane(section):
    box = section.bounds
    return load_SectionPlane, (section.plane,
        (box.min_x, box.min_y, box.max_x, box.max_y), section.IsHide(), section.is_active)
#====================#
# FileBlock
#====================#
def load_FileBlock(data):
    return core.FileBlock.Load(data)
def save_FileBlock(dib):
    data = dib.GetData()
    return load_FileBlock, (data, )
#====================#
# Texture
#====================#
def load_Texture(name, size_u, size_v, dib):
    return core.Texture.Load(name, size_u, size_v, dib)
def save_Texture(tex):
    return load_Texture, (
        tex.name, 
        tex.size_u, 
        tex.size_v, 
        tex.GetDib()
    )
#====================#
# Material
#====================#
def load_Material(name, color, use_opacity, opacity, tex):
    return core.Material.Load(name, color, use_opacity, opacity, tex)
def save_Material(m):
    return load_Material, (
        m.name,
        m.color, 
        m.use_opacity, 
        m.opacity, 
        m.GetTexture()
    )
#====================#
# Component
#====================#
def load_Component(entity_list, comp):
    # The container must already be attached to its model. Definition metadata
    # is restored separately; the base container owns only its entities here.
    for entity in entity_list:
        comp.AddEntity(entity)

def save_named_sets(comp):
    from .named_set_schema import names
    return names({name: named_members(comp, name) for name in comp.GetNamedSetNames()})
def save_Component(comp):
    entity_list = []
    for e in comp.EnumEntities():
        if e.IsMarkedDeleted():
            continue
        if type(e) is core.Edge:
            entity_list.append(e)
        elif type(e) is core.Face:
            entity_list.append(e)
        elif type(e) is core.ComponentInstance:
            entity_list.append(e)
        elif type(e) is core.GuideLine:
            entity_list.append(e)
        elif type(e) is core.SectionPlane:
            entity_list.append(e)
        else:
            pass
    return entity_list
#====================#
# ComponentDefinition
#====================#
def component_definition_record(comp):
    getter = getattr(comp, 'GetPersistentId', None)
    if getter is None:
        raise RuntimeError('Engine must expose GetPersistentId() -> bytes separately from GetNamedSetNames()')
    persistent_id = validate_persistent_id(getter())
    curves={}
    for edge in comp.EnumEntities():
        if isinstance(edge,core.Edge) and not edge.IsMarkedDeleted():
            curve=edge.GetCurve()
            if curve is not None:
                curves.setdefault(curve.GetID(),dict(curve=curve,edges=[]))['edges'].append(edge)
    return {'persistent_id': persistent_id, 'name': comp.name, 'description': comp.description,
            'agent_hint': comp.agent_hint,
            'generator_recipe': getattr(comp, 'generator_recipe', ''),
            'file_path': comp.file_path, 'entities': save_Component(comp),
            'named_sets': save_named_sets(comp),
            'is_dynamic_comp': comp.is_dynamic_comp, 'dynamic_comp': comp.dynamic_comp,
            'curves': list(curves.values())}


def normalize_definition_record(value):
    if not isinstance(value, dict):raise TypeError('Current definition record must be a dictionary')
    record = dict(value)
    record.setdefault('name', '')
    record.setdefault('description', '')
    record.setdefault('agent_hint', '')
    record.setdefault('generator_recipe', '')
    if not isinstance(record['generator_recipe'], str):
        raise TypeError('generator_recipe must be a string')
    record.setdefault('file_path', '')
    record.setdefault('entities', [])
    record.setdefault('named_sets', {})
    from .named_set_schema import names
    record['named_sets']=names(record['named_sets'])
    record.pop('is_group', None)  # Legacy definition field; group state belongs to instances.
    record.setdefault('is_dynamic_comp', False)
    record.setdefault('dynamic_comp', '')
    if type(record['is_dynamic_comp']) is not bool or not isinstance(record['dynamic_comp'], str):
        raise TypeError('Invalid dynamic component fields')
    return record


def validate_persistent_id(value):
    if not isinstance(value, bytes) or len(value) != 16 or value == bytes(16):
        raise ValueError('persistent_id must be 16 non-null UUID bytes')
    return value

def load_ComponentDefinition(record):
    record = normalize_definition_record(record)
    if 'persistent_id' in record:
        comp = core.ComponentDefinition.Load2(
            validate_persistent_id(record['persistent_id']), record['entities'])
        for field in ('name', 'description', 'agent_hint', 'generator_recipe',
                      'file_path', 'is_dynamic_comp', 'dynamic_comp'):
            setattr(comp, field, record[field])
        for name, members in record['named_sets'].items():
            comp.AddNamedSet(name, members)
        return comp
    args = (record['name'], record['description'], record['agent_hint'],
            record['generator_recipe'], record['file_path'], record['entities'], record['named_sets'])
    try:
        return core.ComponentDefinition.Load(*args, record['is_dynamic_comp'], record['dynamic_comp'])
    except TypeError:
        try:
            return core.ComponentDefinition.Load(*args, False, record['is_dynamic_comp'], record['dynamic_comp'])
        except TypeError:
            if record['generator_recipe']:
                raise RuntimeError('Engine cannot load generator_recipe; update native bindings')
            old_args = args[:3]+args[4:]
            try:
                return core.ComponentDefinition.Load(*old_args, record['is_dynamic_comp'], record['dynamic_comp'])
            except TypeError:
                return core.ComponentDefinition.Load(*old_args, False, record['is_dynamic_comp'], record['dynamic_comp'])




def save_ComponentDefinition(comp):
    return load_ComponentDefinition, (component_definition_record(comp),)
#====================#
# ComponentInstance
#====================#
def load_ComponentInstance(is_hide, name, tm, mat, comp, is_group=False, is_image=False):
    return load_ComponentInstance_r2(is_hide, None, name, tm, mat, comp, is_group, is_image)

def load_ComponentInstance_r2(is_hide, layer, name, tm, mat, comp, is_group=False, is_image=False):
    instance=core.ComponentInstance.Load(is_hide, layer, name, tm, mat, comp, is_group, is_image)
    instance.dynamic_info=''
    instance.SetAnimationTransform(core.Matrix())
    return instance
def save_ComponentInstance(inst):
    is_hide = inst.IsHide()
    return load_ComponentInstance_r2, (
        is_hide, 
        inst.GetLayer(),
        inst.name, 
        inst.GetTransform(), 
        inst.GetMaterial(), 
        inst.GetDefinition(),
        inst.is_group,
        inst.is_image
    )
#====================#
# Model
#====================#
MODEL_VERSION = 5


def validate_model_record(record):
    if not isinstance(record, dict):
        raise TypeError('Current model record must be a dictionary')
    version = record.get('version')
    if type(version) is not int or version not in (3, 4, MODEL_VERSION):
        raise ValueError('Unsupported model version: {!r}'.format(version))
    for field in ('materials', 'definitions', 'top_component'):
        if field not in record:
            raise ValueError('Missing model field: ' + field)
    return record


def load_Model(record):
    record = validate_model_record(record)
    layers = prepare_layers(record.setdefault('layers', []))
    if record['version'] >= 4:
        return ModelData(
            version=record['version'], materials=record['materials'], layers=layers,
            definitions=record['definitions'],
            top_component=load_ComponentDefinition(record['top_component']),
            extensions={key: value for key, value in record.items() if key not in RECORD_FIELDS})
    return core.ModelData.Load(record['materials'], layers, record['definitions'],
                           load_ComponentDefinition(record['top_component']))

def save_Model(model):
    # material
    material_list = []
    for i in range(model.GetNumMaterials()):
        mat = model.GetMaterial(i)
        if mat is not None and not mat.IsMarkedDeleted():
            material_list.append(mat)
    
    # comp_def
    comp_def_lsit = []
    for i in range(model.GetNumDefinition()):
        comp_def = model.GetDefinition(i)
        if comp_def is not None and not comp_def.IsMarkedDeleted():
            comp_def_lsit.append(comp_def)
    
    # entities
    comp = model.GetTopComponent()
        
    return load_Model, ({
        **model_extensions(model),
        'version': MODEL_VERSION,
        'materials': material_list,
        'definitions': comp_def_lsit,
        'top_component': component_definition_record(comp),
        'layers': layer_records(model),
    },)


def load_Layer(name, hidden, material):
    return core.Layer.Load(name, hidden, material)

def save_Layer(layer):
    return load_Layer, (layer.name, layer.is_hide, layer.mtl)

def layer_records(model):
    # Keep source IDs only for saved-scene visibility remapping. Membership is
    # carried by r2 geometry references; never scan the scene to duplicate it.
    return [dict(id=e.GetID(),layer=e) for e in model.GetLayers() if not e.IsMarkedDeleted()]


def prepare_layers(records):
    """Resolve legacy metadata to objects before native model assembly."""
    layers=[]
    for index,record in enumerate(records):
        if not isinstance(record,dict):
            name,hidden,material=record
            record=dict(name=name,hidden=hidden,material=material,entities=[])
            records[index]=record
        layer=record.get('layer')
        if layer is None:
            layer=core.Layer.Load(record['name'],record['hidden'],record['material'])
            record['layer']=layer
        layers.append(layer)
    return layers

def restore_layers(model,records):
    mapping = {}
    registered={layer.GetID() for layer in model.GetLayers()}
    for record in records:
        if isinstance(record,dict):
            entities=record.get('entities',[])
        else:name,hidden,material=record;entities=[]
        # r2 geometry and this record share the same pickle-memoized layer.
        # Legacy records have no layer object and use the membership list.
        layer=record.get('layer') if isinstance(record,dict) else None
        if layer is None:
            if isinstance(record,dict):name,hidden,material=record['name'],record['hidden'],record['material']
            layer=core.Layer.Load(name,hidden,material)
        if layer.GetID() not in registered:
            model.AddLayer(layer)
            registered.add(layer.GetID())
        if isinstance(record,dict) and 'id' in record:
            mapping[record['id']] = layer.GetID()
        for entity in entities:
            if not isinstance(entity,core.DrawingElement) or entity.IsMarkedDeleted():
                raise ValueError('Invalid layer member')
            if isinstance(entity,(core.Edge,core.Face,core.ComponentInstance)):
                entity.SetLayer(layer)
    return mapping

import pickle
import io

DISPATCH = {
    core.Circle3d: save_Circle3d,
    core.Arc3d: save_Arc3d,
    core.Curve: save_Curve,
    core.ArcCurve: save_ArcCurve,
    core.Layer: save_Layer,
    core.Vector3D: save_Vector3D,
    core.Plane: save_Plane,
    core.Matrix33: save_Matrix33,
    core.Matrix: save_Matrix,
    core.Vertex: save_Vertex,
    core.Edge: save_Edge,
    core.EdgeRef: save_EdgeRef,
    core.Loop: save_Loop,
    core.Face: save_Face,
    core.GuideLine: save_GuideLine,
    core.SectionPlane: save_SectionPlane,
    core.FaceTextureCoords: save_FaceTextureCoords,
    core.FileBlock: save_FileBlock,
    core.Texture: save_Texture,
    core.Material: save_Material,
    core.ComponentDefinition: save_ComponentDefinition,
    core.ComponentInstance: save_ComponentInstance,
    core.Model: save_Model,
}

#====================#
# Export
#====================#
def save_sketchup_model(model, filename):
    if not str(filename).lower().endswith('.dim'):
        raise ValueError('Current DeepDraw models must be saved as .dim')
    # Complete serialization before touching the destination.
    buffer = io.BytesIO()
    buffer.write(MAGIC)
    writer = pickle.Pickler(buffer, protocol=4)
    writer.dispatch_table = DISPATCH
    from .scenes import file_layer_references
    with file_layer_references(model):
        writer.dump(model)
    import os, tempfile
    fd, temporary = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(filename)), suffix='.tmp')
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(buffer.getvalue())
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, filename)
    finally:
        if os.path.exists(temporary):os.unlink(temporary)
    return True

import os.path
def _check_header(stream):
    if stream.read(len(MAGIC)) not in (MAGIC, b'DeepDrawDIM\x00\x03\n', b'DeepDrawDIM\x00\x04\n'):
        raise ValueError('Not a current DAI file or unsupported file version')


class CurrentUnpickler(pickle.Unpickler):
    def __init__(self,stream):
        super().__init__(stream)
        self.curves=[]
        self.layers=[]
        self.sections=[]
        self.top_sections=[]

    def definition(self,record):
        self.curves.extend(record.get('curves',[]))
        definition = load_ComponentDefinition(record)
        self.sections.append((definition, [e for e in record.get('entities', []) if isinstance(e, core.SectionPlane)]))
        return definition

    def model(self,record):
        self.layers=record.get('layers',[])
        self.curves.extend(record.get('top_component',{}).get('curves',[]))
        self.top_sections = [e for e in record.get('top_component',{}).get('entities',[]) if isinstance(e,core.SectionPlane)]
        return load_Model(record)

    def find_class(self, module, name):
        if module == 'engine.serialization' and name.startswith('load_'):
            name = LEGACY_LOAD_NAMES.get(name, name)
            if name=='load_ComponentDefinition':return self.definition
            if name=='load_Model':return self.model
            function = globals().get(name)
            if callable(function):return function
        if module == 'builtins' and name == 'bytearray':return bytearray
        raise pickle.UnpicklingError('Unsupported current record: '+module+'.'+name)


def restore_curves(model,groups):
    factory=core.EntityFactory(model)
    for record in groups:
        edges=record['edges'] if isinstance(record,dict) else record
        if not edges:continue
        if any(not isinstance(e,core.Edge) or e.IsMarkedDeleted() for e in edges):
            raise ValueError('Invalid curve edges')
        parent=edges[0].GetParentComponent()
        if parent is None or any(e.GetParentComponent()!=parent for e in edges):
            raise ValueError('Curve edges must share a component')
        curve=record['curve'] if isinstance(record,dict) else factory.NewCurve()
        curve.SetParentComponent(parent)
        for edge in edges:edge.SetCurve(curve)
        if not isinstance(record,dict):curve.UpdateEdgeLink(edges[0])


def load_sketchup_model(model, filename, progress=None):
    if not str(filename).lower().endswith('.dim'):raise ValueError('Only .dim models are supported')
    with open(filename, 'rb') as stream:
        _check_header(stream)
        from .load_progress import ProgressReader
        source = ProgressReader(stream, progress) if progress else stream
        reader = CurrentUnpickler(source)
        data = reader.load()
        if progress:source.report(True)
    if progress:progress('恢复模型', 0, 0)
    if isinstance(data, ModelData):
        data.load_into(model)
    elif isinstance(data, core.ModelData):
        model.LoadData(data)
        model_extensions(model).clear()
    else:raise ValueError('Expected model record')
    restore_sections(reader.sections + [(model.GetTopComponent(), reader.top_sections)])
    mapping = restore_layers(model,reader.layers)
    from .scenes import restore_file_layer_references
    restore_file_layer_references(model,mapping)
    restore_curves(model,reader.curves)
    return model


def load_sketchup_model_as_component(model, filename, unwrap_canonical=False):
    if not str(filename).lower().endswith('.dim'):raise ValueError('Only .dim models are supported')
    curve_groups=[]
    def model_record(data):
        data = validate_model_record(data)
        record = normalize_definition_record(data['top_component'])
        curve_groups.extend(record.get('curves',[]))
        return dict(materials_ls=data['materials'], compdef_ls=data['definitions'], entity_ls=record['entities'],
                    named_sets=record['named_sets'], description=record['description'], agent=record['agent_hint'],
                    is_dynamic_comp=record['is_dynamic_comp'], dynamic_comp=record['dynamic_comp'],
                    layers=data.get('layers',[]))
    class AssetUnpickler(CurrentUnpickler):
        def find_class(self, module, name):
            if module == 'builtins' and name == 'bytearray':
                return bytearray
            if module == 'engine.serialization' and name.startswith('load_'):
                name = LEGACY_LOAD_NAMES.get(name, name)
                if name == 'load_Model':
                    return model_record
                if name == 'load_ComponentDefinition':return self.definition
                function = globals().get(name)
                if callable(function):
                    return function
            raise pickle.UnpicklingError('Unsupported asset record: ' + module + '.' + name)
    with open(filename, 'rb') as stream:
        _check_header(stream)
        reader=AssetUnpickler(stream)
        data = reader.load()
        curve_groups.extend(reader.curves)
    if not isinstance(data, dict):
        raise ValueError('Asset does not contain DeepDraw model data')
    # Create the wrapper through the factory, whose ownership contract is known.
    # Some native builds return an owning Python wrapper from LoadDataAsComponent.
    for material in data['materials_ls']:
        model.AddMaterial(material)
    for definition in data['compdef_ls']:
        model.AddDefinition(definition)
    # Canonical single-component resources already carry their own definition.
    # Reuse it instead of introducing a file-container level on every insertion.
    restore_sections(reader.sections)
    entities = data['entity_ls']
    if unwrap_canonical and len(entities) == 1 and isinstance(entities[0], core.ComponentInstance):
        import json
        instance = entities[0]
        definition = instance.GetDefinition()
        try:
            hint = json.loads(definition.agent_hint)
        except (ValueError, TypeError):
            hint = {}
        standard = hint.get('asset_standard', {}) if isinstance(hint, dict) else {}
        identity = all((instance.GetTransform().Transform(core.Vector3D(*p))-
                        core.Vector3D(*p)).Length() < 1e-9
                       for p in ((0,0,0),(1,0,0),(0,1,0),(0,0,1)))
        if (standard.get('structure_version') == 2 and identity and
                instance.GetMaterial() is None and not instance.IsHide()):
            definition.file_path = filename
            restore_layers(model,data.get('layers',[]))
            restore_curves(model,curve_groups)
            return definition
    factory = core.EntityFactory(model)
    component = factory.NewComponentDefinition()
    component.name = os.path.basename(filename)
    component.description = data.get('description', '')
    component.agent_hint = data.get('agent', '')
    component.is_dynamic_comp = data.get('is_dynamic_comp', False)
    component.dynamic_comp = data.get('dynamic_comp', '')
    component.file_path = filename
    model.AddDefinition(component)
    for entity in data['entity_ls']:
        component.AddEntity(entity)
    for name, members in data.get('named_sets', {}).items():
        component.AddNamedSet(name, members)
    restore_curves(model,curve_groups)
    restore_layers(model,data.get('layers',[]))
    return component
    


def restore_sections(records):
    for component, sections in records:
        existing = {e.GetID() for e in component.EnumEntities()}
        for section in sections:
            if section.GetID() not in existing:component.AddEntity(section)

LEGACY_LOAD_NAMES = {'load_CPlane': 'load_Plane', 'load_CLoop': 'load_Loop', 'load_CFaceTextureCoords': 'load_FaceTextureCoords', 'load_CComponentInstance_r2': 'load_ComponentInstance_r2', 'load_CMaterial': 'load_Material', 'load_CSectionPlane': 'load_SectionPlane', 'load_CMatrix': 'load_Matrix', 'load_CEdge': 'load_Edge', 'load_CFace_r2': 'load_Face_r2', 'load_CFace': 'load_Face', 'load_CVertex': 'load_Vertex', 'load_CModel': 'load_Model', 'load_CCurve': 'load_Curve', 'load_CArcCurve': 'load_ArcCurve', 'load_CComponentInstance': 'load_ComponentInstance', 'load_CTexture': 'load_Texture', 'load_CMatrix33': 'load_Matrix33', 'load_CLayer': 'load_Layer', 'load_CEdge_r2': 'load_Edge_r2', 'load_CComponentDefinition': 'load_ComponentDefinition', 'load_CDib': 'load_FileBlock', 'load_CCircle3d': 'load_Circle3d', 'load_CEdgeUse': 'load_EdgeRef', 'load_CArc3d': 'load_Arc3d', 'load_CGuideLine': 'load_GuideLine', 'load_CComponent': 'load_Component', 'load_CVector3D': 'load_Vector3D'}
