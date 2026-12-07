"""Inspect the Phase 3 production day widget and the spawned customer presentation."""

import json
from pathlib import Path

import unreal

CONTENT = json.loads(Path(__file__).with_name("phase3_day_content.json").read_text(encoding="utf-8"))
MATERIALS = {"D": "M_C01_D_NavyTie", "H": "M_C01_H_WineTie"}


def check_day_card(flow, phase, selected_title=None):
    assert phase in ("opening", "closing"), phase
    assert str(flow.get_editor_property("DayPhase")) == ("DayStarting" if phase == "opening" else "DayEnding")
    day = flow.get_editor_property("CurrentDay")
    count = len(flow.get_editor_property("CustomerQueue"))
    card = flow.get_editor_property("DayTransitionRef")
    assert card and card.is_in_viewport() and not card.has_keyboard_focus(), (phase, day)
    assert card.get_visibility() == unreal.SlateVisibility.HIT_TEST_INVISIBLE, (phase, day)
    assert not flow.get_editor_property("ExploreHudRef").is_visible()
    displayed, heading, body = (
        str(card.get_editor_property("Transition" + name).get_text())
        for name in ("Day", "Heading", "Body")
    )
    last_day = len(flow.get_editor_property("WeekSchedule").get_editor_property("Days"))
    assert displayed == f"DAY {day} / {last_day:02d}", displayed
    if phase == "opening":
        assert heading == CONTENT["opening"][str(day)], (day, heading)
        assert body == f"손님 {count}명 방문 예정", (day, body)
    else:
        assert heading == "오늘 영업 종료", (day, heading)
        lines = [f"손님 {count}명 응대 완료"]
        reflection = CONTENT["reflections"].get(str(day))
        if reflection:
            lines.append(reflection)
        if selected_title and day < last_day:
            lines.append(f"마지막으로 흐른 곡 · {selected_title}")
        assert body == "\n".join(lines), (day, body, lines)
    return {"day": day, "phase": phase, "heading": heading, "body": body}


def check_customer_attire(customer, identity):
    component = customer.get_component_by_class(unreal.SkeletalMeshComponent)
    assert component, identity
    materials = {material.get_name() for material in component.get_materials() if material}
    matches = materials.intersection(MATERIALS.values())
    if identity not in MATERIALS:
        assert not matches, (identity, matches)
        return None
    expected = MATERIALS[identity]
    mesh = component.get_editor_property("skeletal_mesh_asset")
    anim = component.get_anim_instance()
    assert matches == {expected}, (identity, materials)
    assert mesh.get_name() == "SKM_C01" and anim.get_class().get_name() == "ABP_C01_C", identity
    return {"material": expected, "mesh": mesh.get_name(), "anim": anim.get_class().get_name()}
