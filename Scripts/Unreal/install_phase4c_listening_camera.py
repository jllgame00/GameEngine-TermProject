"""Hold the live turntable shot at playback start, then resume the customer shot."""

import json
import os
from pathlib import Path
import sys
import traceback

import unreal

sys.path.insert(0, str(Path(unreal.Paths.project_dir()) / "Scripts/Unreal"))
from narrative_graph_helpers import (  # noqa: E402
    G, L, calc, call, check, clear_timer, evgraph, get, invoke, link, pin, timer, valid,
)


FLOW = "/Game/RecordShop/Core/Flow/BP_GameFlowManager"
FC = FLOW + ".BP_GameFlowManager_C"
VIEW = "/Script/Engine.PlayerController.SetViewTargetWithBlend"
FINISH = "FinishListeningCameraIntro"
INTRO_SECONDS = 1.35


def title(node):
    return str(node.get_node_title()).partition("\n")[0].replace(" ", "").lower()


def linked(graph_pin):
    connection, = graph_pin.list_connected_pins()
    return connection


def clear_after(graph, before):
    after = list(before.list_connected_pins())
    before.break_pin_links()
    cleared = clear_timer(graph, before, FINISH)
    for destination in after:
        link(cleared, destination)


def install(result):
    bp = unreal.load_asset(FLOW)
    assert bp, FLOW
    event = evgraph(bp)
    assert not any(title(node) == FINISH.lower() for node in event.list_all_nodes())

    # The listening shot follows the pawn-hide call and validates DialogueCamera.
    customer_shots = []
    for node in event.list_all_nodes():
        if title(node) != "setviewtargetwithblend":
            continue
        targets = list(pin(node, "NewViewTarget").list_connected_pins())
        if [str(p.get_pin_name()) for p in targets] != ["DialogueCamera"]:
            continue
        incoming = linked(node.find_execute_pin())
        if str(incoming.get_pin_name()) != "Is Valid":
            continue
        guard = incoming.get_owning_node()
        guard_entry = pin(guard, "exec")
        before = linked(guard_entry)
        if title(before.get_owning_node()) == "setactorhiddeningame":
            customer_shots.append((node, guard_entry, before))
    (customer_shot, customer_guard, intro_start), = customer_shots
    assert pin(intro_start.get_owning_node(), "bNewHidden").get_pin_value().lower() == "true"
    assert float(pin(customer_shot, "BlendTime").get_pin_value()) == 0.25

    end = G.get_graph_editor_by_name(bp, "EndListeningWindow")
    marked, = [node for node in end.list_all_nodes()
               if node.get_class().get_name() == "K2Node_VariableSet"
               and node.find_input_pin("ListeningEndRequested").is_valid()]
    assert pin(marked, "ListeningEndRequested").get_pin_value().lower() == "true"

    player = linked(pin(customer_shot, "self"))
    table = get(event, "TurntableRef")
    intro_start.break_pin_links()
    cut, _ = invoke(event, intro_start, VIEW, self=player, NewViewTarget=table, BlendTime=0)
    timer(event, cut, FINISH, INTRO_SECONDS)

    # A late timer cannot take over Result, Explore, or a different view target.
    switch = event.add_custom_event_node(FINISH)
    assert switch, FINISH
    condition = pin(call(event, FC + ":IsGameplayPresentation"), "Allowed", True)
    ready = check(event, switch.find_then_pin(), condition)
    ready = check(event, ready, calc(event, "EqualEqual_ByteByte", A=get(event, "CurrentState"), B=4))
    ready = check(event, ready, calc(event, "Not_PreBool", A=get(event, "ListeningEndRequested")))
    for reference in (get(event, "ActiveCustomer"), table, player):
        ready, _ = valid(event, reference, ready)
    widget = get(event, "ListeningWidgetRef")
    ready, _ = valid(event, widget, ready)
    viewport = call(event, "/Script/UMG.Widget.IsInViewport")
    link(widget, pin(viewport, "self"))
    ready = check(event, ready, pin(viewport, "ReturnValue", True))
    view_target = call(event, "/Script/Engine.Controller.GetViewTarget")
    link(player, pin(view_target, "self"))
    ready = check(event, ready, calc(event, "EqualEqual_ObjectObject",
                                    A=pin(view_target, "ReturnValue", True), B=table))
    link(ready, customer_guard)

    clear_after(end, marked.find_then_pin())
    for graph_name in ("CloseListeningPresentation", "ClearPresentationTimers"):
        graph = G.get_graph_editor_by_name(bp, graph_name)
        clear_after(graph, graph.find_graph_entry_pin())

    assert L.compile_blueprint(bp), FLOW
    assert unreal.EditorAssetLibrary.save_loaded_asset(bp, False), FLOW
    result.update(saved=[bp.get_path_name()], intro_seconds=INTRO_SECONDS, customer_blend_seconds=0.25)


def main():
    result = {"complete": False, "pass": False, "saved": []}
    try:
        unreal.InternationalizationLibrary.set_current_language("en", False)
        install(result)
        result["pass"] = True
    except Exception:
        result["fatal"] = traceback.format_exc()
        unreal.log_error(result["fatal"])
    result["complete"] = True
    if output := os.environ.get("MVP_RESULT"):
        Path(output).write_text(json.dumps(result, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
