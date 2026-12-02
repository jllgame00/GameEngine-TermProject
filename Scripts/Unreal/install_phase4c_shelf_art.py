"""Display RS007–RS012 on the existing Main map's middle shelf ledges."""

import json
import os
from pathlib import Path
import sys
import traceback

import unreal

sys.path.insert(0, str(Path(unreal.Paths.project_dir()) / "Scripts/Unreal"))
from install_phase4_shop_scene import COVERS, MAP, SHOWCASE, dimensions, material_for, mesh

# A thin sleeve fits between the spine faces and the middle board's front edge.
SLEEVE_X = -407.95
SLEEVE_EXTENT = (0.25, 18.5, 18.5)


def shelf_surfaces(shelf):
    component = mesh(shelf)
    model = component.get_editor_property("static_mesh")
    transform = component.get_world_transform()
    for section in range(model.get_num_sections(0)):
        vertices, indices, *_ = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(model, 0, section)
        points = [unreal.MathLibrary.transform_location(transform, vertex) for vertex in vertices]
        for index in range(0, len(indices), 3):
            a, b, c = (points[indices[index + offset]] for offset in range(3))
            area = (b.y - c.y) * (a.x - c.x) + (c.x - b.x) * (a.y - c.y)
            if abs(area) > 1e-6:
                yield a, b, c, area


def surfaces_at(triangles, x, y):
    heights = []
    for a, b, c, area in triangles:
        u = ((b.y - c.y) * (x - c.x) + (c.x - b.x) * (y - c.y)) / area
        v = ((c.y - a.y) * (x - c.x) + (a.x - c.x) * (y - c.y)) / area
        w = 1 - u - v
        if min(u, v, w) >= -1e-4:
            heights.append(u * a.z + v * b.z + w * c.z)
    return heights


def display_bottom(triangles, y, reference):
    dx, dy, dz = SLEEVE_EXTENT
    supports = []
    for x_sample in (SLEEVE_X - dx, SLEEVE_X, SLEEVE_X + dx):
        for y_sample in (y - dy, y, y + dy):
            heights = surfaces_at(triangles, x_sample, y_sample)
            ledge = [height for height in heights if abs(height - reference) < 0.25]
            assert ledge, (x_sample, y_sample, reference, heights)
            top = max(ledge)
            assert not any(top + 0.04 < height < top + 2 * dz + 0.25 for height in heights), (
                x_sample, y_sample, heights
            )
            supports.append(top)
    assert max(supports) - min(supports) < 0.15, (y, supports)
    return max(supports) + 0.01


def install(result):
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actor_ops = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    assert levels.load_level(MAP), MAP
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert levels.set_current_level_by_name(world.get_name()), MAP
    actors = {actor.get_actor_label(): actor for actor in actor_ops.get_all_level_actors()
              if actor.get_outer().get_path_name().split(":", 1)[0] == world.get_path_name()}

    boards = [list(shelf_surfaces(actors[f"GB_RecordShelf_{bay + 1:02d}"])) for bay in range(2)]
    placements = []
    for index, (key, _) in enumerate(SHOWCASE, 7):
        bay = int(key.split("_", 1)[0])
        spine_bounds = [actors[f"Shop_LPSpine_{bay}_1_{slot}"].get_actor_bounds(False) for slot in range(15)]
        dx, _, dz = SLEEVE_EXTENT
        assert max(center.x + extent.x for center, extent in spine_bounds) < SLEEVE_X - dx
        center, extent = spine_bounds[0]
        template = actors[f"Shop_FeatureSleeve_{key}"]
        y = template.get_actor_location().y
        bottom = display_bottom(boards[bay], y, center.z - extent.z)
        record = f"RS{index:03d}"
        texture = unreal.load_asset(COVERS + f"T_{record}_Cover")
        assert isinstance(texture, unreal.Texture2D), record
        placements.append((record, texture, template, unreal.Vector(SLEEVE_X, y, bottom + dz)))

    material_paths = []
    for record, texture, template, location in placements:
        label = f"Shop_MiddleShelf_{record}"
        rotation = template.get_actor_rotation()
        actor = actors.get(label)
        if actor is None:
            actor = actor_ops.spawn_actor_from_class(unreal.StaticMeshActor, location, rotation)
            assert actor, label
            actor.set_actor_label(label)
            actor.set_folder_path("ShopPresentation")
        assert isinstance(actor, unreal.StaticMeshActor), label
        component = mesh(actor)
        actor.modify(True)
        component.modify(True)
        component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        component.set_editor_property("can_ever_affect_navigation", False)
        sleeve_model = mesh(template).get_editor_property("static_mesh")
        component.set_static_mesh(sleeve_model)
        assert component.get_editor_property("static_mesh") == sleeve_model, label
        actor.set_actor_location_and_rotation(location, rotation, False, True)
        actor.set_actor_scale3d(unreal.Vector(*(side * 0.02 for side in SLEEVE_EXTENT)))
        material = material_for(record, texture)
        component.set_material(0, material)
        origin, extent = actor.get_actor_bounds(False)
        assert dimensions(origin) == dimensions(location), label
        assert dimensions(extent) == SLEEVE_EXTENT, label
        assert component.get_material(0) == material, label
        assert component.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION, label
        assert not component.get_editor_property("can_ever_affect_navigation"), label
        material_paths.append(material)
        result["covers"][label] = {"texture": texture.get_path_name(), "location": dimensions(origin)}

    for material in material_paths:
        assert unreal.EditorAssetLibrary.save_loaded_asset(material, False), material.get_path_name()
        result["saved"].append(material.get_path_name())
    assert levels.save_current_level(), MAP
    result["saved"].append(MAP)


def main():
    result = {"complete": False, "pass": False, "saved": [], "covers": {}}
    try:
        install(result)
        result["pass"] = True
    except Exception:
        result["fatal"] = traceback.format_exc()
        unreal.log_error(result["fatal"])
    result["complete"] = True
    if output := os.environ.get("MVP_RESULT"):
        Path(output).write_text(json.dumps(result, indent=2), encoding="utf-8")
    unreal.log(f"[Phase4CShelfArt] Result {result['pass']}")


if __name__ == "__main__":
    main()
