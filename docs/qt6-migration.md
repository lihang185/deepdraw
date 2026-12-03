# Native deployment update (2026-10-26)

The cp312 engine has now been installed from
D:/deepdraw_main/deepdraw_ai_deepseek/engine/native/cp312 in AI, Base and Minimal Demo.
Runtime DLL/PYD hashes match the source. The source itself was not modified.
Model material, definition and layer methods now use the exported PascalCase names.

Base tests/run_checks.py passed, including real rendering and editing undo/redo.
AI native/UI imports and pickle/native model round trips passed.
Minimal Demo native/UI imports and window construction passed.
OpenSKP still requires a separate cp312 build; full AI/Demo interaction regressions
are not covered by these checks. See runtime/cp312-deployment.json for hashes.

The earlier migration-stage results below are historical and superseded where noted.

# Python 3.12 / PySide6 migration

UI and launch/build configuration now target CPython 3.12 x64 and PySide6 6.11.2.
Python 3.8 engine builds are retired. Existing cp38 binaries are retained as old
artifacts; current loaders and packages must not use them.

This is the UI/configuration migration stage. New native binaries have NOT been
built or validated. The full editor will not start until the matching binaries
are installed. UI-only checks use placeholder promoted viewports and do not
prove modeling, selection, undo, animation, file round trips or engine rendering.

## Native handoff

- AI and Base: install editor2.cp312-win_amd64.pyd, deepdraw_render.pyd and matching
  deepdraw_fileio.dll/dependency DLLs into engine/native/cp312 in each project.
- Minimal Demo: install editor2.cp312-win_amd64.pyd and matching dependency DLLs
  beside main.py. render_pipeline.py and push_pull_controller.py load the preserved
  *_orig.py implementations. Optional build_cython.py builds those sources for 3.12.
- Base OpenSKP: rebuild _openskp for CPython 3.12 using scripts/build_openskp.ps1
  with -Python pointing to the selected 3.12 interpreter and -Install. It uses a
  separate build/openskp-cp312 directory to avoid the old CMake cache.
- Do not rename cp38 extensions to cp312. Untagged .pyd files must also be rebuilt.

## Verification

Install the project's 3.12 requirements first. Run scripts/build_ui.py --check
and scripts/check_qt6_forms.py. For AI also run player/build_ui.py --check; for Base
also run demo01_min_app/build_ui.py --check.

After native deployment, run Base's tests/run_checks.py and test real editor
startup, model load/save, mouse selection, push/pull, undo, shutdown and rendering.
For AI also verify ownership handoff, AI/human cameras and door animation.
The Minimal Demo must separately verify box creation, editing and model reload.

No release distribution has been rebuilt in this migration.

## Results (2026-10-26)

- Python 3.12.14 / PySide6 6.11.2: all UI generation checks passed.
- 19 AI/Player forms and 12 Base/Demo forms constructed successfully; qrc resources
  validated. Promoted viewports were replaced only in this isolated form test.
- Real AI loading dialog progress and both choice buttons passed; connection
  dialog values passed; real PlayerWindow/PlayerView construction passed.
- Real Qt6 OpenGL context, framebuffer creation and red pixel readback passed.
- Base tests/run_checks.py stops at the first native import: engine/native/cp312
  is missing. AI native import is blocked for the same reason. Native tests did
  not pass and must be rerun after engine deployment.
