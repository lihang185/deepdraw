# DIM v5 and renamed engine bindings

The base client and demo use locally deployed CPython 3.12 engine binaries.
Engine classes drop the C prefix; EdgeRef, PickResolver, InputSnapResolver,
MergeOperation and FileBlock use their new names. No AI-client runtime dependency
is introduced. Pickle v5 writes matching load_Class functions and accepts v3/v4
records explicitly. Persistent IDs and model extension fields survive roundtrips.
Atomic save behavior and local section restoration remain intact.

Native v3 uses engine/native/cp312/deepdraw_native_fileio.pyd and deepdraw_fileio.dll;
older native layouts must be regenerated from their explicit source models.
The packaging specification includes the independent FileIO module.

Run with C:\python\Python312\python.exe:

```powershell
python scripts/upgrade_dim.py . --apply --report runtime/dim-v5-upgrade-report.json
python -m scripts.test_dim_upgrade
python tests/run_checks.py
```

Upgraded files retain .dim.pre-v5.bak originals. Source/binary backups are under
runtime/pre-engine-v5-code. Final inventory: runtime/dim-v5-final-report.json.
Four headerless legacy demo DIM files are preserved because their source models
have not been confirmed. runtime/migration-check/bad.dim is an intentional corrupt
fixture. Existing packaged EXEs must be rebuilt before using the updated assets.
