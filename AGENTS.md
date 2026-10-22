# DeepDraw base client

This is the independently maintained base client. Do not modify the external
backup ../editor_dist_old. No runtime or build dependency may refer to the AI client.

- editor.py is the sole launcher. app/bootstrap.py creates the Qt application;
  app/main_window.py owns the native model and EditingContext.
- Preserve the base QMainWindow and plugin architecture. Do not introduce
  AI modeling, rendering services, MCP, command queues, observers or takeover code.
- All UI controllers and Designer forms live in app/ui/. Edit .ui then run
  scripts/build_ui.py (also generates assets/resources.qrc). Never hand-edit
  Ui_*.py or resources_rc.py. Named Qt slots stay on the concrete QObject class.
- editing/ contains the human transaction/geometry/material APIs. engine/tools/
  contains one implementation per human tool; engine/viewer/ owns rendering.
- Use CPython 3.8 x64 and the matching engine/native/cp38 binaries.
- Geometry units are centimetres; display conversion is only at I/O boundaries.
- Models save as .dim (pickle by default; native v2 for large scenes). Both codecs
  are local to this project. Legacy DIM payloads are unsupported. Route by
  extension and DAI magic; preserve atomic replacement on save. Native v1 is rejected.
- Keep engine.serialization's serialized module identity stable for existing DAI
  records. Increment payload version for record changes and retain explicit readers.
- Model replacement invalidates old bindings/context before releasing native data.
  Preserve undo, preview rollback, layer/section references and selection checks.
- SKP import runs in an isolated worker using current editor2/CEntityFactory and
  writes pickle DAI through engine.model_files. Do not restore sbksueditor,
  binary_file_v2 native modules or the old DeepDrawAPI.dll.
- SKP conversion uses OpenSKP only. Maintain the binding in native/openskp and
  the worker in importers/openskp. Build with scripts/build_openskp.ps1.
  Do not vendor or ship SketchUp SDK headers, import libraries, DLLs or bindings.
  OpenSKP regression tests must run without the proprietary SDK.
- plugins/ accepts only entry files declaring DEEPDRAW_ENGINE_API = 2. Supported
  extension helpers live in app/extensions/. Do not restore obsolete root aliases.
- data/ is user/model library data. runtime/ contains generated diagnostics only.
- Run python tests/run_checks.py for structural, format and real Qt/OpenGL checks.
  Keep build_base.cmd, packaging/base.spec and SuEditor.epj in sync.
