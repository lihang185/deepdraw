"""Native DAI routing adapter; file parsing and model construction stay in C++."""
import struct
from .mutation_guard import check_mutation

MAGIC = b'DeepDrawNative\r\n'


def _backend():
    # Import only for an explicit native operation. Pickle never needs this module.
    from .core import core
    if not all(hasattr(core, name) for name in ('borrow_model', 'adopt_model_data')):
        raise RuntimeError('请更新引擎的通用模型桥接接口；native FileIO 已移到独立模块')
    try:
        import deepdraw_native_fileio
    except ImportError as exc:
        raise RuntimeError('native FileIO 模块缺失或与引擎不匹配，请重新编译独立模块；pickle 不受影响') from exc
    if deepdraw_native_fileio.bridge_version != 1:
        raise RuntimeError('native FileIO 桥接版本不匹配')
    return core, deepdraw_native_fileio


def save_sketchup_model(model, filename):
    check_mutation()
    core, backend = _backend()
    from .scenes import file_layer_references
    with file_layer_references(model):
        status, message = backend.save(core.borrow_model(model), str(filename))
    if status != 0:
        raise ValueError('Native model save failed (%s): %s' % (status, message))
    return True


def load_sketchup_model(model, filename, progress=None):
    check_mutation()
    with open(filename, 'rb') as stream:
        if stream.read(len(MAGIC)) != MAGIC:
            raise ValueError('Not a native DAI file')
        header = stream.read(8)
    if len(header) != 8:
        raise ValueError('Truncated native DAI header')
    version, flags = struct.unpack('<II', header)
    if version != 3 or flags:
        raise ValueError('Unsupported native DAI version or flags: %s / %s' % (version, flags))
    core, backend = _backend()
    if progress:
        progress('读取原生模型', 0, 0)
    status, message = backend.read(str(filename), lambda data: core.adopt_model_data(model, data))
    if status != 0:
        raise ValueError('原生模型读取失败（%s）：%s' % (status, message))
    from .scenes import restore_file_layer_references
    restore_file_layer_references(model)
    if progress:
        progress('读取原生模型', 1, 1)
    return model


def load_sketchup_model_as_component(model, filename, **kwargs):
    # Moving entities out of a temporary model requires an engine ownership API.
    raise ValueError('原生 DAI 暂不支持作为组件插入，请使用“打开模型”或旧格式组件文件')
