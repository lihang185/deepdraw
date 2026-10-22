"""OpenSKP records -> current editor2 topology -> atomic pickle DAI.

The native parser owns its data; this module never loads the SketchUp SDK.
"""
import math
from pathlib import Path

from engine import core, model_files, serialization
from .texture_color import bake_texture

CM_PER_INCH = 2.54


def vector(values, scale=1.0):
    values = tuple(values)
    if len(values) != 3 or not all(math.isfinite(v) for v in values):
        raise ValueError('Invalid OpenSKP vertex/vector')
    return core.CVector3D(*(v * scale for v in values))


def transform(data):
    # Pinned OpenSKP actually returns 13 doubles: row-major 3x3,
    # translation, homogeneous divisor (despite its public 4x4 comment).
    if len(data) != 13 or not all(math.isfinite(v) for v in data) or data[12] == 0:
        raise ValueError('Invalid OpenSKP instance transformation')
    matrix = core.CMatrix()
    for axis in range(3):
        matrix.SetAxis(axis, vector([data[row*3+axis] for row in range(3)], 1.0/data[12]))
    matrix.SetRow(3, vector(data[9:12], CM_PER_INCH/data[12]))
    matrix.scale = 1.0
    matrix.is_identity = matrix.IsIdentity()
    matrix.is_orthogonal = matrix.IsOrthogonal()
    return matrix


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def subtract(a, b):
    return tuple(x-y for x, y in zip(a, b))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


class ModelImporter:
    def __init__(self, model, records):
        self.model, self.records = model, records
        self.factory = core.CEntityFactory(model)
        self.definitions, self.materials, self.layers = {}, {}, {}
        self.references = []
        self.warnings = set()

    def material(self, identifier):
        if identifier is None:
            return None
        if identifier not in self.materials:
            raise ValueError('Unresolved OpenSKP material: {}'.format(identifier))
        return self.materials[identifier]

    def layer(self, target, name):
        if not name:
            return
        if name not in self.layers:
            raise ValueError('Unresolved OpenSKP layer: ' + name)
        target.SetLayer(self.layers[name])

    def build_materials(self):
        for source in self.records['materials']:
            texture = None
            info = source['texture']
            if info:
                if not info['data']:
                    raise ValueError('OpenSKP did not recover texture bytes: ' + info['name'])
                sizes = (info['width'], info['height'])
                if not all(math.isfinite(v) and v > 0 for v in sizes):
                    raise ValueError('Invalid OpenSKP texture dimensions')
                data = bake_texture(source)
                if source['colorized'] and not source['colorize_type_known']:
                    self.warnings.add('Legacy texture tint baked using HSL shift; original colorize mode is unavailable.')
                dib = core.CDib.Load(bytearray(data))
                self.references.append(dib)
                name = Path(info['name']).name
                if data is not info['data']:
                    name = str(Path(name).with_suffix('.png'))
                texture = core.CTexture.Load(name,
                    sizes[0]*CM_PER_INCH, sizes[1]*CM_PER_INCH, dib)
            opacity = source['opacity']
            if not math.isfinite(opacity) or not 0 <= opacity <= 1:
                raise ValueError('Invalid OpenSKP opacity')
            mat = serialization.load_CMaterial(source['name'], vector(source['color'][:3], 1/255.0),
                                               opacity != 1.0, opacity, texture)
            self.model.addMaterial(mat)
            for identifier in source['ids']:
                self.materials[identifier] = mat

    def texture_coords(self, face):
        mat = self.material(face['material'])
        if mat is None or mat.GetTexture() is None:
            return None
        if face['projected']:
            self.warnings.add('Projected texture UVs are approximated in the face plane.')
        data = face['uv'] or [1.,0.,0.,0.,1.,0.,0.,0.,1.]
        if len(data) != 9 or not all(math.isfinite(v) for v in data):
            raise ValueError('Invalid OpenSKP UV matrix')
        a,b,c,d,e,f,g,h,i = data
        if abs(a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)) < 1e-15:
            self.warnings.add('Singular texture UV matrix: using default mapping on affected faces.')
            return None
        # Row-vector UV->face-plane matrix. Change both coordinate spaces
        # from inches to cm (including projective entries). The base
        # model stores UV->plane, so unlike SDK's UV helper no inverse is needed.
        data = list(data)
        data[6] *= CM_PER_INCH
        data[7] *= CM_PER_INCH
        data[2] /= CM_PER_INCH
        data[5] /= CM_PER_INCH
        matrix = core.CMatrix33.Load(data)
        coords = serialization.load_CFaceTextureCoords(matrix).AddToUndoManager()
        self.references.append(coords)
        return coords

    def component(self, source, target):
        vertices, edges, edge_records, positions = {}, {}, {}, {}
        for v in source['vertices']:
            positions[v['id']] = v['position']
            vertices[v['id']] = self.factory.NewVertex(vector(v['position'], CM_PER_INCH))
        for e in source['edges']:
            edge = self.factory.NewEdge(vertices[e['v1']], vertices[e['v2']], False)
            edges[e['id']], edge_records[e['id']] = edge, e
            edge.SetHide(e['hidden'])
            edge.SetSoft(e['soft'])
            edge.SetSmooth(e['smooth'])
            target.AddEntity(edge)
        # Python wrappers for unattached topology must stay alive until save.
        self.references.extend(vertices.values())
        for f in source['faces']:
            if not f['loops'] or any(len(loop) < 3 for loop in f['loops']):
                raise ValueError('OpenSKP face has an invalid boundary')
            loops, points = [], []
            for uses in f['loops']:
                ids = []
                ends = []
                for edge_id, orientation in uses:
                    if orientation not in (-1, 1):
                        raise ValueError('Invalid OpenSKP coedge orientation')
                    e = edge_records[edge_id]
                    ids.append(e['v1'] if orientation == 1 else e['v2'])
                    ends.append(e['v2'] if orientation == 1 else e['v1'])
                if ends != ids[1:] + ids[:1]:
                    raise ValueError('OpenSKP face boundary is not closed')
                points.append([positions[v] for v in ids])
            normal = f['normal']
            if normal is None:
                # Newell's method also handles concave polygons.
                normal = [0., 0., 0.]
                poly = points[0]
                for p, q in zip(poly, poly[1:] + poly[:1]):
                    term = cross(p, q)
                    normal = [x+y for x,y in zip(normal, term)]
            length = math.sqrt(dot(normal, normal))
            if not math.isfinite(length) or length <= 1e-12:
                raise ValueError('OpenSKP face has no valid normal')
            normal = tuple(v/length for v in normal)
            face = self.factory.NewFace()
            for index, uses in enumerate(f['loops']):
                loop = self.factory.NewLoop()
                loop.SetIsOuterLoop(index == 0)
                poly = points[index]
                signs = [dot(cross(subtract(poly[(j+1)%len(poly)], poly[j]),
                                   subtract(poly[(j+2)%len(poly)], poly[(j+1)%len(poly)])), normal)
                         for j in range(len(poly))]
                loop.SetIsConvex(not (any(v > 1e-10 for v in signs) and any(v < -1e-10 for v in signs)))
                for edge_id, orientation in uses:
                    use = self.factory.NewEdgeUse(edges[edge_id], orientation == -1)
                    self.references.append(use)
                    loop.AddEdgeUseToTail(use)
                loops.append(loop)
                face.AddLoop(loop)
            self.references.extend(loops)
            face.SetPlane(core.CPlane(*normal, -dot(normal, points[0][0])*CM_PER_INCH))
            face.SetHide(f['hidden'])
            self.layer(face, f['layer'])
            face.SetMaterial(self.material(f['material']))
            face.SetTextureCoords(self.texture_coords(f))
            if f['back_material'] is not None:
                self.warnings.add('Back-face materials are not represented by the base model.')
            target.AddEntity(face)
        for i in source['instances']:
            definition = self.definitions[i['definition']]
            instance = self.factory.NewComponentInstance()
            instance.name = i['name']
            instance.SetDefinition(definition)
            instance.SetTransform(transform(i['matrix']))
            instance.SetHide(i['hidden'])
            instance.SetMaterial(self.material(i['material']))
            self.layer(instance, i['layer'])
            # OpenSKP's public Definition has no group/component discriminator.
            instance.is_group = False
            instance.is_image = self.records['definitions'][i['definition']]['is_image']
            instance.dynamic_info = ''
            target.AddEntity(instance)
        if source['unsupported_entities']:
            self.warnings.add('Annotations, section planes and construction geometry are omitted.')

    def build(self):
        # Reject recursive/unresolved definitions before creating native cycles.
        active, done = set(), set()
        def visit(key):
            if key in active:
                raise ValueError('Recursive OpenSKP component definition')
            if key in done:
                return
            active.add(key)
            for instance in self.records['definitions'][key]['instances']:
                visit(instance['definition'])
            active.remove(key)
            done.add(key)
        for key in self.records['definitions']:
            visit(key)
        for instance in self.records['root']['instances']:
            visit(instance['definition'])
        self.build_materials()
        for layer in self.records['layers']:
            value = core.CLayer.Load(layer['name'], layer['hidden'], None)
            self.model.addLayer(value)
            self.layers[layer['name']] = value
        for key, source in self.records['definitions'].items():
            definition = self.factory.NewComponentDefinition()
            definition.name = source['name']
            self.model.addDefinition(definition)
            self.definitions[key] = definition
        for key, source in self.records['definitions'].items():
            self.component(source, self.definitions[key])
        self.component(self.records['root'], self.model.GetTopComponent())


def convert(source_path, output_path):
    source, output = Path(source_path).resolve(), Path(output_path).resolve()
    if source == output or source.suffix.lower() != '.skp' or output.suffix.lower() != '.dim':
        raise ValueError('Expected distinct source.skp and output.dim paths')
    try:
        from . import _openskp
    except ImportError as error:
        raise RuntimeError('Build OpenSKP first: scripts/build_openskp.ps1 -Install') from error
    records = _openskp.read(str(source))
    model = core.CModel()
    importer = None
    try:
        importer = ModelImporter(model, records)
        importer.build()
        model.GetTopComponent().name = source.stem
        model_files.save_sketchup_model(model, str(output))
        return sorted(importer.warnings)
    finally:
        model.Release()
        importer = None
