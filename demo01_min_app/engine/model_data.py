"""Python-owned DIM data; native ModelData is only an engine loading adapter."""
from dataclasses import dataclass, field
from weakref import WeakKeyDictionary


RECORD_FIELDS = frozenset(('version', 'materials', 'layers', 'definitions', 'top_component'))
_model_extensions = WeakKeyDictionary()


def model_extensions(model):
    """Mutable extra DIM fields, retained for this Python model's lifetime."""
    return _model_extensions.setdefault(model, {})


@dataclass
class ModelData:
    version: int
    materials: list
    layers: list
    definitions: list
    top_component: object
    extensions: dict = field(default_factory=dict)

    def load_into(self, model):
        """Transfer geometry through the existing engine interface, not file IO."""
        from .core import core
        native = core.ModelData.Load(
            self.materials, self.layers, self.definitions, self.top_component)
        model.LoadData(native)
        extras = model_extensions(model)
        extras.clear()
        extras.update(self.extensions)
