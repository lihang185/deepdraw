"""Detached clipboard records: never retain native pointers across model changes."""
import io
import pickle
from engine import core, serialization


def copy(context):
    context.check()
    selected = list(context.selection.current().entities)
    if not selected:
        raise ValueError('请先选择需要复制的对象')
    geometry = {e.GetID(): e for e in selected}
    for entity in selected:
        if isinstance(entity, core.Face):
            for loop in entity.EnumLoops():
                for use in loop.EnumEdgeUse():
                    edge = use.GetEdge()
                    geometry[edge.GetID()] = edge
    selected = list(geometry.values())
    model = context.model
    data = dict(entities=selected,
                materials=[model.GetMaterial(i) for i in range(model.GetNumMaterials())
                           if not model.GetMaterial(i).IsMarkedDeleted()],
                definitions=[e for e in model.GetDefinitionList() if not e.IsMarkedDeleted()])
    stream = io.BytesIO()
    writer = pickle.Pickler(stream, protocol=4)
    writer.dispatch_table = serialization.DISPATCH
    writer.dump(data)
    return stream.getvalue()


def paste_definition(model, data):
    reader = serialization.CurrentUnpickler(io.BytesIO(data))
    record = reader.load()
    for material in record['materials']:
        model.AddMaterial(material)
    for definition in record['definitions']:
        model.AddDefinition(definition)
    serialization.restore_sections(reader.sections)
    definition = core.EntityFactory(model).NewComponentDefinition()
    definition.name = '粘贴对象'
    model.AddDefinition(definition)
    for entity in record['entities']:
        definition.AddEntity(entity)
    serialization.restore_curves(model, reader.curves)
    return definition
