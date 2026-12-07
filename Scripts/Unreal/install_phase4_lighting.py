"""Tune the existing day sublevels without rebuilding lights or streaming links."""
import json
import os
import traceback
from pathlib import Path

import unreal


PRESETS = {
    "Morning": {"sun": (1.0, .95, .86), "sky": (1.0, .96, .89), "temp": 6200, "sat": (1.0, 1.0, 1.0)},
    "Rain": {"sun": (.70, .82, 1.0), "sky": (.76, .86, 1.0), "temp": 6800, "sat": (.86, .91, .97),
             "fog": (.23, .32, .47)},
    "Sunset": {"sun": (1.0, .48, .23), "sky": (1.0, .89, .78), "temp": 5350, "sat": (1.08, 1.02, .96),
               "fog": (.68, .40, .30)},
}

editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actor_editor = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
result = {"complete": False, "pass": False, "saved": {}}


def tint(component, rgb):
    component.modify()
    component.set_light_color(unreal.LinearColor(*rgb, 1.0))


try:
    for preset, recipe in PRESETS.items():
        path = "/Game/RecordShop/Maps/Greybox/L_RecordShop_Light_" + preset
        assert editor.load_level(path), path
        prefix = "LGT_" + preset + "_"
        actors = {a.get_actor_label(): a for a in actor_editor.get_all_level_actors()}
        assert all(prefix + name in actors for name in ("Sun", "SkyLight", "Grade", "Fog")), path
        with unreal.ScopedEditorTransaction("Tune RecordShop " + preset):
            tint(actors[prefix + "Sun"].light_component, recipe["sun"])
            tint(actors[prefix + "SkyLight"].light_component, recipe["sky"])
            grade = actors[prefix + "Grade"]
            grade.modify()
            settings = grade.get_editor_property("settings")
            settings.set_editor_property("white_temp", float(recipe["temp"]))
            settings.set_editor_property("color_saturation", unreal.Vector4(*recipe["sat"], 1.0))
            grade.set_editor_property("settings", settings)
            assert settings.get_editor_property("override_white_temp")
            assert settings.get_editor_property("override_color_saturation")
            if "fog" in recipe:
                fog = actors[prefix + "Fog"].component
                fog.modify()
                fog.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(*recipe["fog"], 1.0))
        assert editor.save_current_level(), path
        result["saved"][path] = recipe
    result["pass"] = len(result["saved"]) == len(PRESETS)
except Exception:
    result["fatal"] = traceback.format_exc()
finally:
    result["complete"] = True
    Path(os.environ["MVP_RESULT"]).write_text(json.dumps(result, indent=2), encoding="utf8")
