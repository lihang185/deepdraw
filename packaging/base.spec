# Independent base build. Run from the project root via build_base.cmd.
from pathlib import Path
from PyInstaller.utils.hooks import collect_submodules

root = Path(SPECPATH).parent
native = root / 'engine/native/cp312'
binaries = [(str(native/name), 'engine/native/cp312') for name in
            ('editor2.cp312-win_amd64.pyd', 'deepdraw_render.pyd', 'deepdraw_native_fileio.pyd', 'deepdraw_fileio.dll')]
binaries += [(str(root/'importers/openskp/_openskp.cp312-win_amd64.pyd'), 'importers/openskp')]
# Model libraries, textures and user plugins stay external beside the executable.
# UI icons are already compiled into app.ui.resources_rc.
datas = [(str(path), 'importers/openskp/licenses')
         for path in (root/'importers/openskp/licenses').iterdir() if path.is_file()]
hiddenimports = collect_submodules('engine.tools') + collect_submodules('editing')
hiddenimports += collect_submodules('app.ui') + ['app.extensions.api']
hiddenimports += ['importers.openskp.convert', 'importers.openskp.import_model',
                  'importers.openskp.texture_color']
a = Analysis([str(root/'editor.py')],
    pathex=[str(root), str(native)], binaries=binaries, datas=datas,
    hiddenimports=hiddenimports, hookspath=[], hooksconfig={}, runtime_hooks=[],
    excludes=['sbksueditor','binary_file_v2','service','modeling','mcp','onethingai',
              'importers.sketchup','suapi','suapi_extra','skp_exporter'],
    noarchive=False)
for dest, source, kind in a.binaries:
    if any(Path(dest).name.lower().startswith(name) for name in
           ('sketchupapi', 'sketchupcommonpreferences', 'suapi', 'skp_exporter')):
        raise RuntimeError('Proprietary SketchUp runtime must not be packaged: ' + dest)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='DeepDrawBase',
          debug=False, bootloader_ignore_signals=False, strip=False, upx=False,
          console=False, icon=str(root/'assets/app.ico'))
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='DeepDrawBase')
