// Owned Python records, not SDK handles. No SketchUp SDK linkage.
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <openskp/parser.hpp>
namespace py = pybind11;
using namespace pybind11::literals;

static py::dict definition(const openskp::Definition& d) {
    py::list vertices, edges, faces, instances;
    for (const auto& entry : d.vertices) {
        const auto& v = entry.second;
        vertices.append(py::dict("id"_a=entry.first, "position"_a=py::make_tuple(v.x,v.y,v.z)));
    }
    for (const auto& entry : d.edges) {
        const auto& e = entry.second;
        edges.append(py::dict("id"_a=entry.first, "v1"_a=e.v1_id, "v2"_a=e.v2_id,
            "soft"_a=e.soft, "smooth"_a=e.smooth, "hidden"_a=e.hidden));
    }
    for (const auto& entry : d.faces) {
        const auto& f = entry.second;
        py::list loops;
        for (const auto& loop : f.loops) {
            py::list uses;
            for (const auto& use : loop) uses.append(py::make_tuple(use.edge_id,use.orientation));
            loops.append(uses);
        }
        faces.append(py::dict("id"_a=entry.first, "loops"_a=loops, "normal"_a=f.normal,
            "material"_a=f.material_id, "back_material"_a=f.back_material_id,
            "uv"_a=f.uv_transform, "projected"_a=f.uv_projected,
            "hidden"_a=f.hidden, "layer"_a=f.layer));
    }
    for (const auto& i : d.instances)
        instances.append(py::dict("name"_a=i.name, "definition"_a=i.ref_idx,
            "matrix"_a=i.matrix, "material"_a=i.material_id,
            "hidden"_a=i.hidden, "layer"_a=i.layer));
    return py::dict("id"_a=d.id, "name"_a=d.name, "is_image"_a=d.is_image,
        "vertices"_a=vertices, "edges"_a=edges, "faces"_a=faces, "instances"_a=instances,
        "unsupported_entities"_a=(d.section_planes.size()+d.texts.size()+d.dimensions.size()
            +d.construction_lines.size()+d.construction_points.size()));
}

PYBIND11_MODULE(_openskp, m) {
    m.attr("upstream_commit") = "13ae161fa0108647a04ad5730776120bb6fe8c83";
    m.def("read", [](const std::wstring& path) {
        bool legacy = false;
        openskp::ParseOptions options;
        options.progress = [&](const openskp::ParseProgress& progress) {
            if (progress.stage == openskp::ParseStage::legacy_defs) legacy = true;
        };
        auto model = openskp::SkpFile::open(std::filesystem::path(path)).parse(options);
        py::dict definitions;
        for (const auto& entry : model.definitions)
            definitions[py::int_(entry.first)] = definition(entry.second);
        py::list materials, layers;
        const auto material_ids = model.materials_by_id();
        for (const auto& mat : model.materials) {
            py::list ids;
            for (const auto& entry : material_ids)
                if (entry.second == &mat) ids.append(entry.first);
            py::object texture = py::none();
            if (mat.texture) {
                const auto& t = *mat.texture;
                py::object bytes = py::none();
                if (t.data) bytes = py::bytes(reinterpret_cast<const char*>(t.data->data()),t.data->size());
                texture = py::dict("name"_a=t.filename, "width"_a=t.width,
                    "height"_a=t.height, "data"_a=bytes);
            }
            materials.append(py::dict("id"_a=mat.id, "ids"_a=ids, "name"_a=mat.name, "color"_a=mat.color,
                "opacity"_a=mat.transparency, "texture"_a=texture,
                "colorized"_a=mat.colorized, "colorize_type"_a=mat.colorize_type,
                "colorize_type_known"_a=!legacy));
        }
        for (const auto& l : model.layers)
            layers.append(py::dict("name"_a=l.name, "hidden"_a=l.hidden));
        return py::dict("version"_a=model.version, "root"_a=definition(model.root()),
            "definitions"_a=definitions, "materials"_a=materials, "layers"_a=layers);
    });
}
