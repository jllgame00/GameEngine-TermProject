"""Extend the existing automatic day cards and leave the ending handoff in place."""

import json
import os
from pathlib import Path
import sys
import traceback

import unreal

SCRIPTS = Path(unreal.Paths.project_dir()) / "Scripts/Unreal"
sys.path.insert(0, str(SCRIPTS))
from narrative_graph_helpers import (
    G, L, action, array_len, assign, calc, call, check, field, fn, get, layout, link,
    pin, setv, splice, struct_field, val, valid,
)


SHOP = "/Game/RecordShop/"
FLOW = SHOP + "Core/Flow/BP_GameFlowManager"
FC = FLOW + ".BP_GameFlowManager_C"
WEEK = SHOP + "Data/Schedule/BP_WeekScheduleDefinition.BP_WeekScheduleDefinition_C"
CATALOGUE = SHOP + "Data/Records/BP_RecordCatalogue.BP_RecordCatalogue_C"
ENGINE = "/Script/Engine."
TRACK_TITLE = "Phase3ClosingTrackTitle"
CAPTURE = "CapturePhase3ClosingTrack"
CONTENT = json.loads((SCRIPTS / "phase3_day_content.json").read_text(encoding="utf-8"))


def value(graph, function, **inputs):
    node = call(graph, ENGINE + function)
    for key, item in inputs.items():
        if hasattr(item, "is_valid"):
            link(item, pin(node, key))
        else:
            val(pin(node, key), item)
    return pin(node, "ReturnValue", True)


def current_day_is(graph, number):
    return calc(graph, "EqualEqual_IntInt", A=get(graph, "CurrentDay"), B=number)


def final_day(graph):
    days = field(graph, get(graph, "WeekSchedule"), "Days", WEEK)
    return current_day_is(graph, array_len(graph, days))


def select(graph, branch, yes, no, kind="String"):
    return value(graph, "KismetMathLibrary.Select" + kind, A=yes, B=no, bPickA=branch)


def day_copy(graph, lines, default):
    for day, text in lines.items():
        default = select(graph, current_day_is(graph, int(day)), text, default)
    return default


def capture_track(bp):
    members = set(map(str, L.list_member_variable_names(bp, False)))
    if TRACK_TITLE not in members:
        assert L.add_member_variable(bp, TRACK_TITLE, L.get_basic_type_by_name("string"))
    graph = fn(bp, CAPTURE)
    assert L.compile_blueprint(bp), CAPTURE
    end = assign(graph, graph.find_graph_entry_pin(), TRACK_TITLE, "")
    end = check(graph, end, calc(graph, "Not_PreBool", A=final_day(graph)))
    end = check(graph, end, get(graph, "StoreBGMRequested"))
    audio = get(graph, "StoreBGMRef")
    end, _ = valid(graph, audio, end)
    end = check(graph, end, value(graph, "AudioComponent.IsPlaying", self=audio))
    catalogue = get(graph, "RecordCatalogue")
    end, _ = valid(graph, catalogue, end)
    lookup = call(graph, CATALOGUE + ":ResolveRecord")
    link(catalogue, pin(lookup, "self"))
    link(get(graph, "CurrentStoreBGMRecordID"), pin(lookup, "RecordID"))
    end = check(graph, end, pin(lookup, "Found", True))
    record = pin(lookup, "Record", True)
    parts = action(graph, "Break ST Record Data", [record])
    link(record, pin(parts, "ST_RecordData"))
    active_sound = field(graph, audio, "Sound", ENGINE + "AudioComponent")
    end, _ = valid(graph, active_sound, end)
    end = check(graph, end, calc(graph, "EqualEqual_ObjectObject",
                                A=active_sound, B=struct_field(parts, "Audio")))
    title = value(graph, "KismetTextLibrary.Conv_TextToString", InText=struct_field(parts, "Title"))
    assign(graph, end, TRACK_TITLE, title)
    layout(graph)


def card_for_heading(graph, heading):
    matches = [node for node in graph.list_all_nodes()
               if str(node.get_node_title()).replace(" ", "") == "SetDayCard"
               and heading in str(pin(node, "Heading").get_pin_value())]
    assert len(matches) == 1, heading
    return matches[0]


def append_line(graph, base, line, prefix):
    empty = calc(graph, "EqualEqual_StrStr", A=line, B="")
    added = calc(graph, "Concat_StrStr", A=prefix, B=line)
    return calc(graph, "Concat_StrStr", A=base, B=select(graph, empty, "", added))


def update_cards(bp):
    graph = G.get_graph_editor_by_name(bp, "ShowDayPresentation")
    opening = card_for_heading(graph, "영업 시작")
    closing = card_for_heading(graph, "오늘 영업 종료")
    opening_heading = day_copy(graph, CONTENT["opening"], "영업 시작")
    heading = value(graph, "KismetTextLibrary.Conv_StringToText", InString=opening_heading)
    link(heading, pin(opening, "Heading"))
    body, = pin(closing, "Body").list_connected_pins()
    body_input = pin(body.get_owning_node(), "InString")
    count, = body_input.list_connected_pins()
    body_input.break_pin_links()
    reflect = day_copy(graph, CONTENT["reflections"], "")
    body = append_line(graph, count, reflect, "\n")
    body = append_line(graph, body, get(graph, TRACK_TITLE), "\n마지막으로 흐른 곡 · ")
    link(body, body_input)
    layout(graph)


def update_closing_flow(bp):
    graph = G.get_graph_editor_by_name(bp, "EndCurrentDay")
    nodes = graph.list_all_nodes()
    audio, = [n for n in nodes if str(n.get_node_title()).replace(" ", "") == "CompleteDayPresentationAudio"]
    previous, = audio.find_execute_pin().list_connected_pins()
    splice(previous, call(graph, FC + ":" + CAPTURE))
    close, = [n for n in nodes if str(n.get_node_title()).replace(" ", "") == "ShowDayPresentation"]
    splice(close.find_then_pin(), setv(graph, TRACK_TITLE, ""))
    timer, = [n for n in nodes if n.find_input_pin("FunctionName").is_valid()
              and str(pin(n, "FunctionName").get_pin_value()) == "FinishDayTransition"]
    duration = pin(timer, "Time")
    assert not list(duration.list_connected_pins()), "The original closing timer must be constant"
    original = float(duration.get_pin_value())
    reflection = day_copy(graph, CONTENT["reflections"], "")
    brief = calc(graph, "EqualEqual_StrStr", A=reflection, B="")
    normal = select(graph, brief, 1.85, 2.75, "Float")
    link(select(graph, final_day(graph), original, normal, "Float"), duration)
    layout(graph)


def main():
    result = {"complete": False, "pass": False, "saved": []}
    try:
        unreal.InternationalizationLibrary.set_current_language("en", False)
        flow = unreal.load_asset(FLOW)
        assert flow, FLOW
        existing = {graph.get_name() for graph in L.list_graphs(flow)}
        assert CAPTURE not in existing, "Phase 3 day presentation is already installed"
        capture_track(flow)
        update_cards(flow)
        update_closing_flow(flow)
        assert L.compile_blueprint(flow), FLOW
        assert unreal.EditorAssetLibrary.save_loaded_asset(flow, False), FLOW
        result["saved"].append(flow.get_path_name())
        result.update({"pass": True, "reflection_days": list(CONTENT["reflections"]),
                       "opening_seconds": "existing", "closing_seconds": [1.85, 2.75],
                       "ending_timer": "existing"})
    except Exception:
        result["fatal"] = traceback.format_exc()
        unreal.log_error(result["fatal"])
    finally:
        result["complete"] = True
        Path(os.environ["MVP_RESULT"]).write_text(json.dumps(result, indent=2), encoding="utf-8")


main()
