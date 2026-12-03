"""DIM v5 upgrades preserve graph sharing and opaque extension data."""
import io
import pickle
import tempfile
import unittest
from pathlib import Path
from engine import core, serialization as codec
from scripts.upgrade_dim import convert, upgrade, Reader

class UpgradeTest(unittest.TestCase):
    def test_real_model_and_backup(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'model.dim'
            model = core.Model()
            codec.save_sketchup_model(model, path)
            current = path.read_bytes()
            # Protocol 3 GLOBAL spelling permits an authentic old loader fixture.
            stream = io.BytesIO()
            writer = pickle.Pickler(stream, protocol=3)
            writer.dispatch_table = dict(codec.DISPATCH)
            writer.dump(model)
            payload = stream.getvalue()
            for old, new in codec.LEGACY_LOAD_NAMES.items():
                payload = payload.replace(('\n'+new+'\n').encode(), ('\n'+old+'\n').encode())
            old = b'DeepDrawDIM\x00\x04\n'+payload
            path.write_bytes(old)
            restored = core.Model()
            codec.load_sketchup_model(restored, path)
            self.assertEqual(upgrade(path, True), 'upgraded')
            self.assertEqual(path.with_suffix('.dim.pre-v5.bak').read_bytes(), old)
            codec.load_sketchup_model(core.Model(), path)
            self.assertEqual(upgrade(path, True), 'current')
            self.assertNotIn(b'load_CVector', path.read_bytes())

    def test_extensions_and_shared_references(self):
        from scripts.upgrade_dim import Record
        shared = {'texture_bytes': b'unchanged', 'camera': [1.0, 2.0, 3.0]}
        record = {'version': 4, 'materials': [], 'definitions': [],
                  'top_component': {}, 'extra_a': shared, 'extra_b': shared}
        old = b'DeepDrawDIM\x00\x04\n' + pickle.dumps(Record(codec.load_Model, (record,)), protocol=4)
        result = convert(old)
        value = Reader(io.BytesIO(result[len(codec.MAGIC):])).load().args[0]
        self.assertEqual(value['version'], 5)
        self.assertIs(value['extra_a'], value['extra_b'])
        self.assertEqual(value['extra_a'], shared)
        self.assertEqual(convert(result), result)

    def test_native_version_routing(self):
        import struct
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'native.dim'
            path.write_bytes(b'DeepDrawNative\r\n'+struct.pack('<II', 3, 0))
            self.assertEqual(upgrade(path), 'native_current')
            path.write_bytes(b'DeepDrawNative\r\n'+struct.pack('<II', 2, 0))
            with self.assertRaisesRegex(ValueError, 'regenerate'):
                upgrade(path, True)

    def test_reject_corruption(self):
        with self.assertRaises(ValueError): convert(b'invalid')

if __name__ == '__main__': unittest.main()
