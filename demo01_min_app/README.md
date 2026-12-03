# Minimal Demo — Python 3.12 / PySide6

Use 64-bit Python 3.12. Install dependencies with `python -m pip install -r requirements.txt`.
Run `python build_ui.py` after editing main_window.ui or res.qrc; use `--check` to verify.

Place the newly compiled editor2.cp312-win_amd64.pyd and its matching dependency DLLs
beside main.py, then launch with `python main.py`. Existing cp38 extensions are obsolete.

The Python wrappers render_pipeline.py and push_pull_controller.py use the maintained
*_orig.py sources. Optional compilation: install Cython/setuptools, then run
`python build_cython.py build_ext --inplace` under Python 3.12.

build_exe.cmd uses DEEPDRAW_PYTHON, defaulting to C:\python\Python312\python.exe.
The package includes the cp312 engine explicitly and excludes old cp38 extensions.
Full modeling/rendering validation awaits the new engine. See ../docs/qt6-migration.md.
