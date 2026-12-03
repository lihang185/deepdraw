"""Lossless pickle DIM v3/v4 -> v5 upgrade; backup before atomic replacement."""
import argparse
import io
import json
import os
import pickle
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine import serialization as codec

class Record:
    def __init__(self, function, args):
        self.function, self.args = function, args
    def __reduce__(self):
        return self.function, self.args

class Reader(pickle.Unpickler):
    def find_class(self, module, name):
        if module == 'builtins' and name == 'bytearray':
            return bytearray
        if module == 'engine.serialization':
            name = codec.LEGACY_LOAD_NAMES.get(name, name)
            function = getattr(codec, name, None)
            if name.startswith('load_') and callable(function):
                def record(*args):
                    if name == 'load_Model':
                        codec.validate_model_record(args[0])
                        args[0]['version'] = codec.MODEL_VERSION
                    return Record(function, args)
                return record
        raise pickle.UnpicklingError(f'Unsupported global: {module}.{name}')

def convert(data):
    stream = io.BytesIO(data)
    codec._check_header(stream)
    record = Reader(stream).load()
    if stream.read(1):
        raise ValueError('Trailing data')
    if not isinstance(record, Record) or record.function is not codec.load_Model:
        raise ValueError('Expected model record')
    return codec.MAGIC + pickle.dumps(record, protocol=4)

def upgrade(path, apply=False):
    data = path.read_bytes()
    if data.startswith(b'DeepDrawNative\r\n'):
        import struct
        version, flags = struct.unpack('<II', data[16:24])
        if version == 3 and flags == 0:
            return 'native_current'
        raise ValueError(f'Native v{version}: regenerate from source; old native migration is unsupported')
    if data.startswith(codec.MAGIC):
        convert(data)
        return 'current'
    updated = convert(data)
    if convert(updated) != updated:
        raise ValueError('Roundtrip verification failed')
    if not apply:
        return 'pending'
    backup = path.with_suffix(path.suffix + '.pre-v5.bak')
    if backup.exists():
        if backup.read_bytes() != data:
            raise ValueError('Backup already exists with different contents')
    else:
        with backup.open('xb') as stream:
            stream.write(data)
    temp = path.with_suffix(path.suffix + '.v5.tmp')
    try:
        with temp.open('xb') as stream:
            stream.write(updated)
            stream.flush()
            os.fsync(stream.fileno())
        if convert(temp.read_bytes()) != updated:
            raise ValueError('Disk verification failed')
        os.replace(temp, path)
    finally:
        if temp.exists():
            temp.unlink()
    return 'upgraded'

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    paths = sorted(args.root.rglob('*.dim')) if args.root.is_dir() else [args.root]
    results = []
    for index, path in enumerate(paths, 1):
        try:
            status = upgrade(path, args.apply)
            results.append(dict(path=str(path.resolve()), status=status))
            if index % 25 == 0: print(f"{index}/{len(paths)}", flush=True)
        except Exception as error:
            results.append(dict(path=str(path.resolve()), status='error', error=str(error)))
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    from collections import Counter
    print(dict(Counter(r['status'] for r in results)))
    return int(any(r['status']=='error' for r in results))

if __name__ == '__main__':
    raise SystemExit(main())
