"""OpenSKP conversion regression against saved reference data; no SDK needed."""
import ctypes
import json
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))


def run(*args):
    subprocess.run([sys.executable, '-X', 'faulthandler'] + list(map(str, args)),
                   cwd=str(ROOT), check=True, timeout=180)


def snapshot(path):
    from engine import core, model_files
    from PySide2.QtGui import QImage
    model = core.CModel()
    try:
        model_files.load_sketchup_model(model, str(path))
        def vec(v):
            return tuple(round(x, 7) for x in (v.x, v.y, v.z))
        def component(comp):
            edges, faces, instances = [], [], []
            for entity in comp.EnumEntities():
                if isinstance(entity, core.CEdge):
                    edges.append((sorted((vec(entity.GetStartVertex().p),vec(entity.GetEndVertex().p))),
                                  entity.IsHide(),entity.IsSoft(),entity.IsSmooth()))
                elif isinstance(entity, core.CFace):
                    plane = entity.GetPlane()
                    loops = []
                    for loop in entity.EnumLoops():
                        # Compare boundaries independently of cyclic starting edge.
                        points = [vec(use.GetEdge().GetStartVertex().p) for use in loop.EnumEdgeUse()]
                        loops.append((loop.IsOuterLoop(), sorted(points)))
                    texcoords = entity.GetTextureCoords()
                    matrix = texcoords.GetFrontTextureCoords() if texcoords else None
                    uv = [round(matrix.get(r,c),7) for r in range(3) for c in range(3)] if matrix else None
                    material = entity.GetMaterial()
                    faces.append((sorted(loops), tuple(round(v,7) for v in (plane.x,plane.y,plane.z,plane.w)),
                                  material.name if material else '', uv))
                elif isinstance(entity, core.CComponentInstance):
                    matrix = entity.GetTransform()
                    instances.append((entity.GetDefinition().name,
                        [round(matrix.get(r,c),7) for r in range(4) for c in range(3)],matrix.scale))
            return dict(edges=sorted(edges), faces=sorted(faces), instances=sorted(instances))
        materials = []
        for mat in model.GetMaterials():
            texture = mat.GetTexture()
            if texture:
                image = QImage.fromData(bytes(texture.GetDib().GetData())).convertToFormat(QImage.Format_RGBA8888)
                assert not image.isNull()
            materials.append((mat.name, vec(mat.color), round(mat.opacity,7),
                (round(texture.size_u,7),round(texture.size_v,7),
                 image.width(),image.height()) if texture else None))
        return dict(root=component(model.GetTopComponent()),
                    definitions=sorted((d.name, component(d)) for d in model.GetDefinitionList()),
                    materials=sorted(materials))
    finally:
        model.Release()


def check(directory):
    from PySide2.QtWidgets import QApplication
    from engine import core, model_files
    app = QApplication([])
    core.CModel.InitSystem()
    from importers.openskp.import_model import convert, ModelImporter, transform
    from importers.openskp import _openskp
    # Modern VFF coverage, independent of the old SDK's version support.
    modern = snapshot(directory/'modern.dim')
    assert len(modern['root']['faces']) == 32 and not modern['definitions']
    print('PASS modern SketchUp 2025 VFF -> DIM reload',flush=True)
    point = (1.25,-2.5,3.75)
    for data in ([0,-3,0,2,0,0,0,0,4,10,20,30,2],
                 [-2,0,0,0,0.5,0,0,0,3,7,8,9,1],
                 [1,0.4,0,0.25,1,0.3,0,0.2,1,-3,8,2,1]):
        actual = transform(data).Transform(core.CVector3D(*(v*2.54 for v in point))).ToTuple()
        expected = [(sum(data[r*3+c]*point[c] for c in range(3))+data[9+r])*2.54/data[12]
                    for r in range(3)]
        assert all(abs(a-b) < 1e-9 for a,b in zip(actual,expected))
    for name in ('fixture', 'ren', 'box'):
        baselines = json.loads((ROOT/'native/openskp/tests/fixtures/topology-baselines.json').read_text(encoding='utf-8'))
        expected = baselines[name]
        actual = json.loads(json.dumps(snapshot(directory/(name+'-open.dim'))))
        assert actual == expected, 'SDK/OpenSKP mismatch: ' + name
        print('PASS SDK topology/material/UV/transform parity:', name, flush=True)
    # Re-read/re-save produces equivalent geometry and retains shared definitions.
    model = core.CModel()
    try:
        model_files.load_sketchup_model(model,str(directory/'fixture-open.dim'))
        instances = [e for e in model.GetTopComponent().EnumEntities() if isinstance(e,core.CComponentInstance)]
        assert len(instances) == 2
        assert instances[0].GetDefinition().GetID() == instances[1].GetDefinition().GetID()
        model_files.save_sketchup_model(model,str(directory/'roundtrip.dim'))
    finally:
        model.Release()
    assert snapshot(directory/'roundtrip.dim') == snapshot(directory/'fixture-open.dim')
    output = directory/'preserved.dim'
    output.write_bytes(b'existing output')
    broken = directory/'broken.skp'
    broken.write_bytes(b'not an skp file')
    for source, target in ((broken,output),(directory/'missing.skp',output),(broken,broken)):
        try:
            convert(source,target)
        except (ValueError, RuntimeError, OSError):
            pass
        else:
            raise AssertionError('Invalid source accepted')
        assert output.read_bytes() == b'existing output'
    records = _openskp.read(str(directory/'中文模型.skp'))
    # Colorized textures now contain the baked PNG, plain textures keep bytes.
    from importers.openskp.texture_color import bake_texture
    source_texture = bake_texture(_openskp.read(str(ROOT/'data/ren.skp'))['materials'][0])
    model = core.CModel()
    try:
        model_files.load_sketchup_model(model,str(directory/'ren-open.dim'))
        texture = list(model.GetMaterials())[0].GetTexture()
        assert bytes(texture.GetDib().GetData()) == source_texture
    finally:
        model.Release()
    key = next(iter(records['definitions']))
    records['definitions'][key]['instances'].append(dict(definition=key))
    model = core.CModel()
    try:
        try:
            ModelImporter(model,records).build()
        except ValueError as error:
            assert 'Recursive' in str(error)
        else:
            raise AssertionError('Recursive definition accepted')
    finally:
        model.Release()
    # Neither conversion nor DIM reload may cause the SDK to be loaded.
    for name in ('SketchUpAPI.dll','SketchUpCommonPreferences.dll','DeepDrawAPI.dll'):
        assert not ctypes.windll.kernel32.GetModuleHandleW(name), name
    assert not any(name in sys.modules for name in ('suapi','suapi_extra','sbksueditor'))
    print('PASS atomic failure, recursion, shared definitions, no SDK DLLs',flush=True)


if __name__ == '__main__':
    if len(sys.argv) > 1:
        check(Path(sys.argv[1]))
    else:
        with tempfile.TemporaryDirectory(prefix='deepdraw-openskp-') as temp:
            directory = Path(temp)
            run(ROOT/'editor.py','--convert-openskp',
                ROOT/'native/openskp/tests/fixtures/modern_2025.skp',directory/'modern.dim')
            shutil.copyfile(ROOT/'native/openskp/tests/fixtures/topology.skp',directory/'中文模型.skp')
            for name, source in (('fixture',directory/'中文模型.skp'),('ren',ROOT/'data/ren.skp'),
                                 ('box',ROOT/'data/test2_box.skp')):
                run(ROOT/'editor.py','--convert-openskp',source,directory/(name+'-open.dim'))
            run(__file__,directory)
