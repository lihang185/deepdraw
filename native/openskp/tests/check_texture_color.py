"""Texture baking regressions; Uses saved pixel samples; no SDK is required."""
from io import BytesIO
from pathlib import Path
import ctypes
import json
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))


def check(directory):
    import numpy as np
    from PIL import Image
    from engine import core, model_files
    from importers.openskp import _openskp
    from importers.openskp.texture_color import bake_texture
    pixels = np.array([[[20,40,80,0],[90,100,120,128],[200,150,100,255]]],dtype=np.uint8)
    buf = BytesIO()
    Image.fromarray(pixels,'RGBA').save(buf,format='PNG')
    material = dict(texture=dict(data=buf.getvalue()), colorized=False,
                    colorize_type=0,colorize_type_known=True,color=[219,217,214,255])
    assert bake_texture(material) is material['texture']['data']
    material['colorized'] = True
    for mode in (0,1):
        material['colorize_type'] = mode
        result = np.array(Image.open(BytesIO(bake_texture(material))))
        assert np.array_equal(result[...,3],pixels[...,3]),'Alpha changed'
        assert not np.array_equal(result[...,:3],pixels[...,:3])
    # An identity shift must retain pixel values, including varied hues.
    opaque = pixels.copy();opaque[...,3]=255
    buf = BytesIO();Image.fromarray(opaque,'RGBA').save(buf,format='PNG')
    material.update(texture=dict(data=buf.getvalue()),colorize_type=0,
                    color=opaque[...,:3].mean((0,1)).tolist())
    result = np.array(Image.open(BytesIO(bake_texture(material))))
    assert np.max(np.abs(result.astype(int)-opaque.astype(int))) <= 1
    baselines = json.loads((ROOT/'native/openskp/tests/fixtures/tint-baselines.json').read_text(encoding='utf-8'))
    model = core.CModel()
    try:
        model_files.load_sketchup_model(model,str(directory/'sofa.dim'))
        records = {m['name']:m for m in _openskp.read(str(ROOT/'data/a10-m01-shafa.skp'))['materials']}
        for mat in model.GetMaterials():
            texture = mat.GetTexture()
            if not texture:
                continue
            data = bytes(texture.GetDib().GetData())
            assert data.startswith(b'\x89PNG\r\n\x1a\n')
            actual = np.array(Image.open(BytesIO(data)).convert('RGBA'))
            reference = baselines[mat.name]
            expected = np.array(reference['samples'],dtype=np.uint8)
            assert list(actual.shape) == reference['shape']
            original = np.array(Image.open(BytesIO(records[mat.name]['texture']['data'])).convert('RGBA'))
            assert np.array_equal(actual[...,3],original[...,3])
            # The SDK PNG rounds some fully opaque eqcz31 pixels to alpha 254.
            assert np.max(np.abs(actual[::23,::23,3].astype(int)-expected[...,3].astype(int))) <= 1
            error = np.abs(actual[::23,::23,:3].astype(float)-expected[...,:3]).mean()
            assert error < 2.0,(mat.name,error)
            print('PASS SDK tint comparison:',mat.name,'mean channel error',round(error,3),flush=True)
            if mat.name == 'eqcz31':
                raw = np.array(Image.open(BytesIO(records[mat.name]['texture']['data'])).convert('RGB'))
                assert actual[...,:3].mean()-raw.mean() > 100
                assert np.max(np.abs(actual[...,:3].mean((0,1))-[219,217,214])) < 2
        assert not ctypes.windll.kernel32.GetModuleHandleW('SketchUpAPI.dll')
        print('PASS PNG baked into DIM, alpha, plain texture bytes, no SDK dependency',flush=True)
    finally:
        model.Release()


if __name__ == '__main__':
    if len(sys.argv)>1:
        from PySide2.QtWidgets import QApplication
        app=QApplication([])
        from engine import core
        core.CModel.InitSystem()
        globals()[sys.argv[1]](Path(sys.argv[2]))
    else:
        with tempfile.TemporaryDirectory(prefix='openskp-tint-') as tmp:
            directory=Path(tmp)
            for args in ([ROOT/'editor.py','--convert-openskp',ROOT/'data/a10-m01-shafa.skp',directory/'sofa.dim'],
                         [__file__,'check',tmp]):
                subprocess.run([sys.executable,'-X','faulthandler']+list(map(str,args)),
                               cwd=str(ROOT),check=True,timeout=180)
