"""Assign stable D and H necktie variants on the shared C01 presentation."""

import hashlib
import json
import os
from pathlib import Path
import sys
import traceback

import unreal

ROOT = Path(unreal.Paths.project_dir())
sys.path.insert(0, str(ROOT / "Scripts/Unreal"))
from narrative_graph_helpers import (
    G, L, branch, calc, call, check, cls, field, fn, get, invoke, layout, link, pin,
    splice, val, valid,
)


SHOP = "/Game/RecordShop/"
C01 = SHOP + "Characters/Customers/Customer01/"
MATERIALS = C01 + "Materials/"
ORIGINAL = MATERIALS + "M_C01_Body"
TIE_MASK = C01 + "Textures/T_C01_TieMask"
C01_ACTOR = C01 + "Blueprints/BP_Customer01"
SCHEDULE = SHOP + "Data/Schedule/"
VC = SCHEDULE + "BP_CustomerVisitDefinition.BP_CustomerVisitDefinition_C"
FLOW = SHOP + "Core/Flow/BP_GameFlowManager"
FC = FLOW + ".BP_GameFlowManager_C"
ENGINE = "/Script/Engine."
FUNCTION = "ApplyPhase3CustomerAttire"
MEL = unreal.MaterialEditingLibrary
ASSETS = unreal.EditorAssetLibrary
BASE_COLOR = unreal.MaterialProperty.MP_BASE_COLOR
VARIANTS = {
    "D": ("M_C01_D_NavyTie", (0.20, 0.82, 2.45)),
    "H": ("M_C01_H_WineTie", (1.23, 0.32, 0.64)),
}


def visit_classes():
    customer = cls(C01_ACTOR)
    for key in ("D_1", "D_2", "H_1"):
        visit = unreal.load_asset(SCHEDULE + "DA_Visit_" + key)
        assert visit and visit.get_editor_property("CustomerClass") == customer, key
        assert str(visit.get_editor_property("CustomerID")) == key[0], key


def tie_variant(name, color, original, mask):
    path = MATERIALS + name
    material = unreal.load_asset(path) if ASSETS.does_asset_exist(path) else ASSETS.duplicate_asset(ORIGINAL, path)
    assert material and material != original, path
    base = MEL.get_material_property_input_node(material, BASE_COLOR)
    assert base, path
    if base.get_editor_property("desc") == name:
        return material
    source_base = MEL.get_material_property_input_node(original, BASE_COLOR)
    assert base.get_class() == source_base.get_class(), "Unexpected base color on " + path
    output = MEL.get_material_property_input_node_output_name(material, BASE_COLOR)
    masked_tie, = [node for node in MEL.get_material_expressions(material)
                   if isinstance(node, unreal.MaterialExpressionTextureSample)
                   and node.get_editor_property("texture") == mask]
    tint = MEL.create_material_expression(material, unreal.MaterialExpressionConstant3Vector, -520, 560)
    tint.set_editor_property("constant", unreal.LinearColor(*color, 1))
    multiply = MEL.create_material_expression(material, unreal.MaterialExpressionMultiply, -310, 560)
    blend = MEL.create_material_expression(material, unreal.MaterialExpressionLinearInterpolate, -90, 530)
    blend.set_editor_property("desc", name)
    for before, out_pin, after, in_pin in (
        (base, output, multiply, "A"), (tint, "", multiply, "B"),
        (base, output, blend, "A"), (multiply, "", blend, "B"), (masked_tie, "R", blend, "Alpha"),
    ):
        assert MEL.connect_material_expressions(before, out_pin, after, in_pin), (path, in_pin)
    assert MEL.connect_material_property(blend, "", BASE_COLOR), path
    errors = list(MEL.recompile_material(material))
    assert not errors, (path, errors)
    return material


def install_hook(flow, variants, slot, original):
    graph = fn(flow, FUNCTION)
    assert L.compile_blueprint(flow), FUNCTION
    visit = get(graph, "ActiveVisit")
    end, _ = valid(graph, visit, graph.find_graph_entry_pin())
    identity = field(graph, visit, "CustomerID", VC)
    d = calc(graph, "EqualEqual_NameName", A=identity, B="D")
    h = calc(graph, "EqualEqual_NameName", A=identity, B="H")
    end = check(graph, end, calc(graph, "BooleanOR", A=d, B=h))
    customer = get(graph, "ActiveCustomer")
    end, _ = valid(graph, customer, end)
    component = call(graph, ENGINE + "Actor.GetComponentByClass")
    link(customer, pin(component, "self"))
    val(pin(component, "ComponentClass"), ENGINE + "SkeletalMeshComponent")
    mesh = pin(component, "ReturnValue", True)
    end, _ = valid(graph, mesh, end)
    material = call(graph, ENGINE + "PrimitiveComponent.GetMaterial")
    link(mesh, pin(material, "self"))
    val(pin(material, "ElementIndex"), slot)
    end = check(graph, end, calc(graph, "EqualEqual_ObjectObject",
                                A=pin(material, "ReturnValue", True), B=original.get_path_name()))
    d_end, h_end = branch(graph, end, d)
    for identity, previous in (("D", d_end), ("H", h_end)):
        invoke(graph, previous, ENGINE + "PrimitiveComponent.SetMaterial", self=mesh,
               ElementIndex=slot, Material=variants[identity].get_path_name())
    layout(graph)
    context = G.get_graph_editor_by_name(flow, "ApplyVisitContext")
    entry = context.find_graph_entry_pin()
    assert len(entry.list_connected_pins()) == 1, "Unexpected visit context entry"
    splice(entry, call(context, FC + ":" + FUNCTION))


def main():
    result = {"complete": False, "pass": False, "saved": []}
    try:
        unreal.InternationalizationLibrary.set_current_language("en", False)
        flow = unreal.load_asset(FLOW)
        assert flow and FUNCTION not in {graph.get_name() for graph in L.list_graphs(flow)}
        visit_classes()
        original = unreal.load_asset(ORIGINAL)
        mask = unreal.load_asset(TIE_MASK)
        mesh = unreal.load_asset(C01 + "Mesh/SKM_C01")
        assert original and mask and mesh, "C01 material source"
        slots = list(mesh.get_editor_property("materials"))
        slot, = [i for i, material in enumerate(slots)
                 if material.get_editor_property("material_interface") == original]
        protected = [ROOT / ("Content" + path[len("/Game"):] + ".uasset")
                     for path in (ORIGINAL, TIE_MASK, C01_ACTOR, C01 + "Mesh/SKM_C01")]
        before = [hashlib.sha256(path.read_bytes()).digest() for path in protected]
        variants = {identity: tie_variant(*choice, original, mask) for identity, choice in VARIANTS.items()}
        install_hook(flow, variants, slot, original)
        assert L.compile_blueprint(flow), FLOW
        for asset in (*variants.values(), flow):
            assert ASSETS.save_loaded_asset(asset, False), asset.get_path_name()
            result["saved"].append(asset.get_path_name())
        assert [hashlib.sha256(path.read_bytes()).digest() for path in protected] == before
        result.update({"pass": True, "variants": {key: value.get_name() for key, value in variants.items()},
                       "slot": slot, "visits": ["D1", "D2", "H1"]})
    except Exception:
        result["fatal"] = traceback.format_exc()
        unreal.log_error(result["fatal"])
    finally:
        result["complete"] = True
        Path(os.environ["MVP_RESULT"]).write_text(json.dumps(result, indent=2), encoding="utf-8")


main()
