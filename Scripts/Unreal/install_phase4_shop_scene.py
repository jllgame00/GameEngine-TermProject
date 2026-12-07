"""Dress the production shelves and clear the opening and customer sightlines."""

import json
import os
from pathlib import Path
import traceback

import unreal


SHOP = "/Game/RecordShop/"
MAP = SHOP + "Maps/Greybox/L_RecordShop_Greybox"
ART = SHOP + "Art/Environment/ListeningBar/Materials/"
COVERS = SHOP + "Art/Records/Covers/"
DIALOGUE = "Camera_CustomerConversation"
DIALOGUE_LOCATION = (176.0, 365.0, 158.0)
DIALOGUE_TARGET = (73.0, 212.0, 138.0)
DIALOGUE_FOV = 63.0
SHOWCASE = tuple((f"{bay}_{slot}", f"RS{bay * 3 + slot + 1:03d}")
                 for bay in range(2) for slot in range(3))
SPEAKER = "GB_Speaker_L"
SPEAKER_LOCATION = (-42.0, 423.0, 110.4)
SPEAKER_SCALE = 0.68
# The driver and cone offsets are measured from the cabinet center.
SPEAKER_PARTS = (
    (SPEAKER, (0.0, 0.0, 0.0), (.35, .30, .60)),
    ("Shop_GB_Speaker_L_Driver0", (0.0, -16.0, -13.0), (.22, .22, .018)),
    ("Shop_GB_Speaker_L_Cone0", (0.0, -17.2, -13.0), (.165, .165, .012)),
    ("Shop_GB_Speaker_L_Driver1", (0.0, -16.0, 14.0), (.12, .12, .018)),
    ("Shop_GB_Speaker_L_Cone1", (0.0, -17.2, 14.0), (.09, .09, .012)),
)


def mesh(actor):
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    assert component, actor.get_actor_label()
    return component


def material_for(record, texture):
    name = f"M_Shelf_{record}_Cover"
    path = ART + name
    library = unreal.MaterialEditingLibrary
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        material = unreal.load_asset(path)
        color = library.get_material_property_input_node(material, unreal.MaterialProperty.MP_BASE_COLOR)
        assert isinstance(color, unreal.MaterialExpressionTextureSample), path
        assert color.get_editor_property("texture") == texture, path
        return material

    material = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        name, ART.rstrip("/"), unreal.Material, unreal.MaterialFactoryNew())
    assert material, path
    color = library.create_material_expression(material, unreal.MaterialExpressionTextureSample, -420, 0)
    color.set_editor_property("texture", texture)
    assert library.connect_material_property(color, "RGB", unreal.MaterialProperty.MP_BASE_COLOR), path
    matte = library.create_material_expression(material, unreal.MaterialExpressionConstant, -420, 180)
    matte.set_editor_property("r", 0.82)
    assert library.connect_material_property(matte, "", unreal.MaterialProperty.MP_ROUGHNESS), path
    errors = list(library.recompile_material(material))
    assert not errors, (path, errors)
    return material


def dimensions(vector):
    return tuple(round(getattr(vector, axis), 4) for axis in ("x", "y", "z"))


def point_camera(camera):
    location = unreal.Vector(*DIALOGUE_LOCATION)
    rotation = unreal.MathLibrary.find_look_at_rotation(location, unreal.Vector(*DIALOGUE_TARGET))
    component = camera.get_component_by_class(unreal.CameraComponent)
    camera.modify(True)
    component.modify(True)
    camera.set_actor_location_and_rotation(location, rotation, False, True)
    component.set_field_of_view(DIALOGUE_FOV)
    assert dimensions(camera.get_actor_location()) == DIALOGUE_LOCATION
    assert component.get_editor_property("field_of_view") == DIALOGUE_FOV


def place_speaker(actors, walnut):
    station = unreal.Vector(*SPEAKER_LOCATION)
    for label, offset, scale in SPEAKER_PARTS:
        actor = actors[label]
        location = station + unreal.Vector(*offset) * SPEAKER_SCALE
        size = unreal.Vector(*scale) * SPEAKER_SCALE
        actor.modify(True)
        actor.set_actor_location(location, False, True)
        actor.set_actor_scale3d(size)
        assert dimensions(actor.get_actor_location()) == dimensions(location), label
        assert dimensions(actor.get_actor_scale3d()) == dimensions(size), label
    component = mesh(actors[SPEAKER])
    component.modify(True)
    component.set_material(0, walnut)
    counter_origin, counter_extent = actors["Shop_CounterTop"].get_actor_bounds(False)
    speaker_origin, speaker_extent = actors[SPEAKER].get_actor_bounds(False)
    assert abs(speaker_origin.z - speaker_extent.z - counter_origin.z - counter_extent.z) < 0.1
    assert abs(speaker_origin.x - counter_origin.x) + speaker_extent.x < counter_extent.x
    assert abs(speaker_origin.y - counter_origin.y) + speaker_extent.y < counter_extent.y


def install(result):
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    actor_ops = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    assert levels.load_level(MAP), MAP
    world = editor.get_editor_world()
    assert levels.set_current_level_by_name(world.get_name()), MAP
    actors = {actor.get_actor_label(): actor for actor in actor_ops.get_all_level_actors()
              if actor.get_outer().get_path_name().split(":", 1)[0] == world.get_path_name()}

    # Establish the scene prerequisites before authoring any packages.
    flow = actors["BP_GameFlowManager"]
    assert flow.get_editor_property("DialogueCamera") == actors[DIALOGUE]
    assert isinstance(actors[DIALOGUE], unreal.CameraActor)
    walnut = unreal.load_asset(ART + "M_Shop_Walnut")
    assert walnut, ART + "M_Shop_Walnut"
    sleeves = [(actors[f"Shop_FeatureSleeve_{key}"], actors[f"Shop_FeatureDisc_{key}"], record)
               for key, record in SHOWCASE]
    textures = {record: unreal.load_asset(COVERS + f"T_{record}_Cover") for _, _, record in sleeves}
    assert all(isinstance(texture, unreal.Texture2D) for texture in textures.values())
    collision = {label: mesh(actors[label]).get_collision_enabled() for label in (
        *(sleeve.get_actor_label() for sleeve, _, _ in sleeves),
        *(label for label, _, _ in SPEAKER_PARTS),
    )}
    protected = {label: actor.get_actor_transform().export_text() for label, actor in actors.items()
                 if (isinstance(actor, (unreal.CameraActor, unreal.TargetPoint, unreal.PlayerStart))
                     or label == "BP_Turntable") and label != DIALOGUE}

    materials = {record: material_for(record, texture) for record, texture in textures.items()}
    for sleeve, disc, record in sleeves:
        component = mesh(sleeve)
        component.modify(True)
        component.set_material(0, materials[record])
        assert component.get_material(0) == materials[record], record
        overlay = mesh(disc)
        overlay.modify(True)
        overlay.set_visibility(False)
        overlay.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        assert not overlay.is_visible(), disc.get_actor_label()
        assert overlay.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION, disc.get_actor_label()

    place_speaker(actors, walnut)
    point_camera(actors[DIALOGUE])
    assert all(mesh(actors[label]).get_collision_enabled() == mode for label, mode in collision.items())
    assert all(actors[label].get_actor_transform().export_text() == transform
               for label, transform in protected.items())
    assert flow.get_editor_property("DialogueCamera") == actors[DIALOGUE]

    for material in materials.values():
        assert unreal.EditorAssetLibrary.save_loaded_asset(material, False), material.get_path_name()
        result["saved"].append(material.get_path_name())
    assert levels.save_current_level(), MAP
    result["saved"].append(MAP)
    result["covers"] = {sleeve.get_actor_label(): textures[record].get_path_name()
                        for sleeve, _, record in sleeves}
    result["speaker"] = dimensions(actors[SPEAKER].get_actor_location())
    result["dialogue_and_listening"] = {"location": DIALOGUE_LOCATION, "target": DIALOGUE_TARGET,
                                       "field_of_view": DIALOGUE_FOV}
    result["preserved_transforms"] = sorted(protected)


def main():
    result = {"complete": False, "pass": False, "saved": []}
    try:
        install(result)
        result["pass"] = True
    except Exception:
        result["fatal"] = traceback.format_exc()
        unreal.log_error(result["fatal"])
    result["complete"] = True
    if output := os.environ.get("MVP_RESULT"):
        Path(output).write_text(json.dumps(result, indent=2), encoding="utf-8")
    unreal.log(f"[Phase4ShopScene] Result {result['pass']}")


if __name__ == "__main__":
    main()
