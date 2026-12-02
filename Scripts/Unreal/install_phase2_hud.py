"""Install the Production Explore HUD and day cards through Unreal Editor APIs."""

import json
import os
from pathlib import Path
import sys
import traceback

import unreal

sys.path.insert(0, str(Path(unreal.Paths.project_dir()) / "Scripts/Unreal"))
from narrative_graph_helpers import (
    G, L, action, array_len, assign, bool_valid, branch, byname, calc, call, cls,
    evgraph, field, fn, get, invoke, layout, link, outputs, own, param, pin, ret,
    selfref, splice, struct_field, timer, val, valid, visibility,
)
from phase2_ui_style import AMBER, CARD, MUTED, PAPER, color, text_style


ROOT = "/Game/RecordShop/"
FLOW = ROOT + "Core/Flow/BP_GameFlowManager"
INTERACTION = ROOT + "Interaction/Components/BPC_Interaction"
INTERFACE = ROOT + "Interaction/Interfaces/BPI_Interactable"
SHELF = ROOT + "Interaction/Actors/BP_RecordShelf"
TURNTABLE = ROOT + "Interaction/Actors/BP_Turntable"
SCHEDULE = ROOT + "Data/Schedule/BP_WeekScheduleDefinition"
CATALOGUE = ROOT + "Data/Records/BP_RecordCatalogue"
TEMPLATE = ROOT + "UI/Prologue/WBP_Prologue"
EXPLORE = ROOT + "UI/HUD/WBP_ExploreHUD"
TRANSITION = ROOT + "UI/HUD/WBP_DayTransition"
ENGINE = "/Script/Engine."
GS = ENGINE + "GameplayStatics."
UX = "/Script/UMG."


def generated(path):
    return f"{path}.{path.rsplit('/', 1)[-1]}_C"


def value(graph, path, **arguments):
    node = call(graph, path)
    for key, item in arguments.items():
        if hasattr(item, "is_valid"):
            link(item, pin(node, key))
        else:
            val(pin(node, key), item)
    return pin(node, "ReturnValue", True)


def to_text(graph, string):
    return value(graph, ENGINE + "KismetTextLibrary.Conv_StringToText", InString=string)


def select_string(graph, condition, yes, no):
    return value(graph, ENGINE + "KismetMathLibrary.SelectString", A=yes, B=no, bPickA=condition)


def concat(graph, first, *rest):
    for item in rest:
        first = calc(graph, "Concat_StrStr", A=first, B=item)
    return first


def add_widget(bp, kind, name, parent):
    source = unreal.EditorUtilityLibrary.add_source_widget(bp, kind, name, parent)
    assert source and source.get_name() == name, (bp.get_name(), name)
    return source


def base_widget(path):
    bp = unreal.load_asset(path)
    if bp:
        return bp, False
    bp = unreal.EditorAssetLibrary.duplicate_asset(TEMPLATE, path)
    assert bp, path
    graph = evgraph(bp)
    graph.remove_nodes([
        node for node in graph.list_all_nodes()
        if not (node.get_class().get_name() == "K2Node_Event"
                and "initialized" in str(node.get_node_title()).lower())
    ])
    for graph_name in [graph.get_name() for graph in L.list_graphs(bp)]:
        if graph_name.startswith(("Set", "Configure", "OnKeyDown")):
            L.remove_function_graph(bp, graph_name)
    assert graph.remove_member_variable("FlowRef")
    panel = unreal.EditorUtilityLibrary.find_source_widget_by_name(bp, "ResultPanel")
    assert panel and isinstance(panel.get_parent(), unreal.CanvasPanel)
    panel.set_visibility(unreal.SlateVisibility.COLLAPSED)
    return bp, True


def card(bp, name, anchors, alignment, ink=CARD):
    template_panel = unreal.EditorUtilityLibrary.find_source_widget_by_name(bp, "ResultPanel")
    panel = add_widget(bp, unreal.Border, name, template_panel.get_parent().get_name())
    slot = panel.slot
    slot.set_anchors(unreal.Anchors(unreal.Vector2D(*anchors), unreal.Vector2D(*anchors)))
    slot.set_alignment(unreal.Vector2D(*alignment))
    slot.set_position(unreal.Vector2D(0, 0))
    slot.set_auto_size(True)
    panel.set_brush_color(color(ink, 0.95))
    panel.set_padding(unreal.Margin(15, 9, 15, 10))
    panel.set_visibility(unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    box = add_widget(bp, unreal.VerticalBox, name + "Stack", name)
    return panel, box


def label(bp, name, box, sample, size, ink=PAPER, align=unreal.TextJustify.LEFT, gap=0):
    row = add_widget(bp, unreal.RichTextBlock, name, box.get_name())
    row.set_text(sample)
    text_style(row, size, ink, wrap=False)
    row.set_editor_property("justification", align)
    row.slot.set_padding(unreal.Margin(0, gap, 0, 0))
    return row


def setter(bp, name, text_fields):
    graph = fn(bp, name)
    end = graph.find_graph_entry_pin()
    for argument, member in text_fields:
        text = param(graph, argument, L.get_basic_type_by_name("text"))
        end = invoke(graph, end, UX + "RichTextBlock.SetText", self=get(graph, member), InText=text)[0]
    return graph, end


def build_widgets():
    explore, fresh = base_widget(EXPLORE)
    if fresh:
        _, goal = card(explore, "GoalCard", (0.032, 0.045), (0, 0))
        label(explore, "GoalText", goal, "손님을 기다리세요", 22)
        hint = label(explore, "InteractionText", goal, "E  음반 고르기", 18, AMBER, gap=4)
        hint.set_visibility(unreal.SlateVisibility.COLLAPSED)
        _, schedule = card(explore, "DayCard", (0.968, 0.045), (1, 0))
        label(explore, "DayText", schedule, "DAY 1 / 07", 20, AMBER, unreal.TextJustify.RIGHT)
        label(explore, "ProgressText", schedule, "응대 0 / 2 완료", 16, MUTED,
              unreal.TextJustify.RIGHT, gap=3)
        track_panel, track = card(explore, "TrackCard", (0.968, 0.952), (1, 1))
        track_panel.set_visibility(unreal.SlateVisibility.COLLAPSED)
        label(explore, "PlaybackStatusText", track, "매장 음악 · 재생 중", 15, MUTED,
              unreal.TextJustify.RIGHT)
        label(explore, "TrackText", track, "", 20, PAPER, unreal.TextJustify.RIGHT, gap=4)
        assert L.compile_blueprint(explore), EXPLORE

    graph, _ = setter(explore, "SetShopProgress", (("Day", "DayText"), ("Progress", "ProgressText")))
    layout(graph)
    graph, end = setter(explore, "SetShopGoal", (("Goal", "GoalText"), ("Interaction", "InteractionText")))
    show = param(graph, "ShowInteraction", L.get_basic_type_by_name("bool"))
    yes, no = branch(graph, end, show)
    visibility(graph, yes, get(graph, "InteractionText"), "HitTestInvisible")
    visibility(graph, no, get(graph, "InteractionText"), "Collapsed")
    layout(graph)
    graph, end = setter(explore, "SetStoreTrack", (("Track", "TrackText"),))
    active = param(graph, "Playing", L.get_basic_type_by_name("bool"))
    yes, no = branch(graph, end, active)
    stack = value(graph, UX + "Widget.GetParent", self=get(graph, "TrackText"))
    track_panel = value(graph, UX + "Widget.GetParent", self=stack)
    visibility(graph, yes, track_panel, "HitTestInvisible")
    visibility(graph, no, track_panel, "Collapsed")
    layout(graph)
    assert L.compile_blueprint(explore), EXPLORE

    transition, fresh = base_widget(TRANSITION)
    if fresh:
        panel, content = card(transition, "TransitionCard", (0.5, 0.135), (0.5, 0))
        panel.set_padding(unreal.Margin(24, 13, 24, 15))
        label(transition, "TransitionDay", content, "DAY 1 / 07", 19, AMBER, unreal.TextJustify.CENTER)
        label(transition, "TransitionHeading", content, "영업 시작", 27, PAPER,
              unreal.TextJustify.CENTER, gap=4)
        label(transition, "TransitionBody", content, "손님 2명 방문 예정", 17, MUTED,
              unreal.TextJustify.CENTER, gap=5)
        assert L.compile_blueprint(transition), TRANSITION
    graph, _ = setter(transition, "SetDayCard", (("Day", "TransitionDay"),
                      ("Heading", "TransitionHeading"), ("Body", "TransitionBody")))
    layout(graph)
    assert L.compile_blueprint(transition), TRANSITION
    return explore, transition


def build_interaction_probe(bp):
    graph = fn(bp, "GetInteractTarget")
    outputs(graph, [("Target", L.get_object_reference_type(unreal.Actor))])
    end = graph.find_graph_entry_pin()
    owner = value(graph, ENGINE + "ActorComponent.GetOwner", self=selfref(graph))
    start = value(graph, ENGINE + "Actor.K2_GetActorLocation", self=owner)
    forward = value(graph, ENGINE + "Actor.GetActorForwardVector", self=owner)
    distance = calc(graph, "Multiply_VectorFloat", A=forward, B=get(graph, "TraceDistance"))
    trace_end = calc(graph, "Add_VectorVector", A=start, B=distance)
    end, trace = invoke(
        graph, end, ENGINE + "KismetSystemLibrary.SphereTraceSingle", Start=start, End=trace_end,
        Radius=get(graph, "TraceRadius"), TraceChannel="TraceTypeQuery3", bTraceComplex="false",
        DrawDebugType="None", bIgnoreSelf="true",
    )
    hit, missed = branch(graph, end, pin(trace, "ReturnValue", True))
    hit_event = call(graph, GS + "BreakHitResult")
    link(pin(trace, "OutHit", True), pin(hit_event, "Hit"))
    hit_actor = pin(hit_event, "HitActor", True)
    implements_interface = value(graph, ENGINE + "KismetSystemLibrary.DoesImplementInterface",
                                 TestObject=hit_actor, Interface=generated(INTERFACE))
    target, invalid = branch(graph, hit, implements_interface)
    ret(graph, target, Target=hit_actor)
    ret(graph, missed, Target="None")
    ret(graph, invalid, Target="None")
    layout(graph)
    assert L.compile_blueprint(bp), INTERACTION

    graph = G.get_graph_editor_by_name(bp, "TryInteract")
    message = byname(graph, "K2Node_Message_0")
    old_trace = [node for node in graph.list_all_nodes() if "Sphere Trace" in str(node.get_node_title())]
    if not old_trace:
        assert any("GetInteractTarget" in str(node.get_node_title()).replace(" ", "")
                   for node in graph.list_all_nodes()), "TryInteract lost its targeting probe"
        return
    trace, = old_trace
    inputs = list(trace.find_execute_pin().list_connected_pins())
    assert len(inputs) == 2, "The original presentation and modal guards must be preserved"
    old_nodes = (
        "K2Node_CallFunction_0", "K2Node_CallFunction_1", "K2Node_CallFunction_2",
        "K2Node_PromotableOperator_0", "K2Node_PromotableOperator_1",
        "K2Node_VariableGet_0", "K2Node_VariableGet_1", "K2Node_CallFunction_3",
        "K2Node_IfThenElse_0", "K2Node_CallFunction_4", "K2Node_CallFunction_5", "K2Node_IfThenElse_1",
    )
    graph.remove_nodes([byname(graph, name) for name in old_nodes])
    probe = call(graph, generated(INTERACTION) + ":GetInteractTarget")
    for previous in inputs:
        link(previous, probe.find_execute_pin())
    actor = pin(probe, "Target", True)
    end, _ = valid(graph, actor, probe.find_then_pin())
    link(end, message.find_execute_pin())
    link(actor, pin(message, "self"))
    layout(graph)
    assert L.compile_blueprint(bp), INTERACTION


def widget_call(graph, end, path, member, name, **arguments):
    return own(graph, end, generated(path), name, self=get(graph, member), **arguments)


def create_widget(graph, end, path, member, z_order):
    create = action(graph, "Create Widget")
    val(pin(create, "Class"), generated(path))
    link(value(graph, GS + "GetPlayerController"), pin(create, "OwningPlayer"))
    link(end, create.find_execute_pin())
    end = assign(graph, create.find_then_pin(), member, pin(create, "ReturnValue", True))
    end = visibility(graph, end, get(graph, member), "HitTestInvisible")
    return invoke(graph, end, UX + "UserWidget.AddToViewport", self=get(graph, member), ZOrder=z_order)[0]


def calendar(graph):
    day = get(graph, "CurrentDay")
    days = field(graph, get(graph, "WeekSchedule"), "Days", generated(SCHEDULE))
    total = array_len(graph, days)
    zero = select_string(graph, calc(graph, "Less_IntInt", A=total, B=10), "0", "")
    return to_text(graph, concat(graph, "DAY ", calc(graph, "Conv_IntToString", InInt=day),
                  " / ", zero, calc(graph, "Conv_IntToString", InInt=total)))


def call_flow(graph, end, name, **arguments):
    return own(graph, end, generated(FLOW), name, **arguments)


def has_phase(graph, phase):
    return calc(graph, "EqualEqual_NameName", A=get(graph, "DayPhase"), B=phase)


def state_is(graph, state):
    return calc(graph, "EqualEqual_ByteByte", A=get(graph, "CurrentState"), B=state)


def build_flow(bp):
    members = set(map(str, L.list_member_variable_names(bp, False)))
    for name, path in (("ExploreHudRef", EXPLORE), ("DayTransitionRef", TRANSITION)):
        if name not in members:
            assert L.add_member_variable(bp, name, L.get_object_reference_type(cls(path))), name

    graph = fn(bp, "ProbeShopInteraction")
    outputs(graph, [("Target", L.get_object_reference_type(unreal.Actor))])
    graph = fn(bp, "RefreshExploreHUD")
    graph = fn(bp, "RefreshExploreBGM")
    graph = fn(bp, "EnsureExploreHUD")
    assert L.compile_blueprint(bp), FLOW

    graph = fn(bp, "ProbeShopInteraction")
    pawn = value(graph, GS + "GetPlayerPawn")
    end, missing_pawn = valid(graph, pawn, graph.find_graph_entry_pin())
    component = value(graph, ENGINE + "Actor.GetComponentByClass", self=pawn,
                      ComponentClass=generated(INTERACTION))
    end, missing_component = valid(graph, component, end)
    end, probe = invoke(graph, end, generated(INTERACTION) + ":GetInteractTarget", self=component)
    ret(graph, end, Target=pin(probe, "Target", True))
    ret(graph, missing_pawn, Target="None")
    ret(graph, missing_component, Target="None")
    layout(graph)

    graph = fn(bp, "RefreshExploreBGM")
    requested, silent = branch(graph, graph.find_graph_entry_pin(), get(graph, "StoreBGMRequested"))
    source = get(graph, "StoreBGMRef")
    end, no_audio = valid(graph, source, requested)
    playing = value(graph, ENGINE + "AudioComponent.IsPlaying", self=source)
    end, stopped = branch(graph, end, playing)
    catalogue = get(graph, "RecordCatalogue")
    end, no_catalogue = valid(graph, catalogue, end)
    lookup = call(graph, generated(CATALOGUE) + ":ResolveRecord")
    link(catalogue, pin(lookup, "self"))
    link(get(graph, "CurrentStoreBGMRecordID"), pin(lookup, "RecordID"))
    resolved, missing = branch(graph, end, pin(lookup, "Found", True))
    record = pin(lookup, "Record", True)
    parts = action(graph, "Break ST Record Data", [record])
    link(record, pin(parts, "ST_RecordData"))
    widget_call(graph, resolved, EXPLORE, "ExploreHudRef", "SetStoreTrack",
                Track=struct_field(parts, "Title"), Playing="true")
    hide = call(graph, generated(EXPLORE) + ":SetStoreTrack")
    val(pin(hide, "Track"), "")
    val(pin(hide, "Playing"), "false")
    link(get(graph, "ExploreHudRef"), pin(hide, "self"))
    for previous in (silent, no_audio, stopped, no_catalogue, missing):
        link(previous, hide.find_execute_pin())
    layout(graph)

    graph = fn(bp, "RefreshExploreHUD")
    widget = get(graph, "ExploreHudRef")
    end, _ = valid(graph, widget, graph.find_graph_entry_pin())
    end, frontend = branch(graph, end, calc(graph, "EqualEqual_NameName",
                                          A=get(graph, "PresentationPhase"), B="Playing"))
    end, tutorial = branch(graph, end, get(graph, "TutorialComplete"))
    end, no_schedule = valid(graph, get(graph, "WeekSchedule"), end)
    end, transition = branch(graph, end, calc(graph, "Not_PreBool",
                                              A=bool_valid(graph, get(graph, "DayTransitionRef"))))
    end, modal = branch(graph, end, calc(graph, "Not_PreBool",
                                         A=bool_valid(graph, get(graph, "GameplayModalWidget"))))
    can_explore = calc(graph, "BooleanOR", A=state_is(graph, 0),
                       B=calc(graph, "BooleanOR", A=state_is(graph, 2), B=state_is(graph, 3)))
    end, busy = branch(graph, end, can_explore)
    hide = call(graph, UX + "Widget.SetVisibility")
    val(pin(hide, "InVisibility"), "Collapsed")
    link(widget, pin(hide, "self"))
    for previous in (frontend, tutorial, no_schedule, transition, modal, busy):
        link(previous, hide.find_execute_pin())
    end = visibility(graph, end, widget, "HitTestInvisible")
    count = calc(graph, "Conv_IntToString", InInt=array_len(graph, get(graph, "CustomerQueue")))
    current = calc(graph, "Conv_IntToString", InInt=get(graph, "CurrentCustomerIndex"))
    end = widget_call(graph, end, EXPLORE, "ExploreHudRef", "SetShopProgress", Day=calendar(graph),
                      Progress=to_text(graph, concat(graph, "응대 ", current, " / ", count, " 완료")))
    end = call_flow(graph, end, "RefreshExploreBGM")

    select, other = branch(graph, end, state_is(graph, 2))
    play, wait = branch(graph, other, state_is(graph, 3))
    wait_goal = select_string(graph, bool_valid(graph, get(graph, "ActiveCustomer")),
                              "손님이 들어오고 있어요", "다음 손님을 기다리세요")
    widget_call(graph, wait, EXPLORE, "ExploreHudRef", "SetShopGoal", Goal=to_text(graph, wait_goal),
                Interaction="", ShowInteraction="false")

    select, probe = invoke(graph, select, generated(FLOW) + ":ProbeShopInteraction")
    target = pin(probe, "Target", True)
    target_class = value(graph, GS + "GetObjectClass", Object=target)
    shelf_target = calc(graph, "ClassIsChildOf", TestClass=target_class, ParentClass=generated(SHELF))
    widget_call(graph, select, EXPLORE, "ExploreHudRef", "SetShopGoal", Goal="진열장에서 음반을 고르세요",
                Interaction="E  음반 고르기", ShowInteraction=shelf_target)

    table = get(graph, "TurntableRef")
    play, no_table = valid(graph, table, play)
    play, no_record = branch(graph, play, field(graph, table, "HasRecord", generated(TURNTABLE)))
    play, probe = invoke(graph, play, generated(FLOW) + ":ProbeShopInteraction")
    table_target = calc(graph, "EqualEqual_ObjectObject", A=pin(probe, "Target", True), B=table)
    widget_call(graph, play, EXPLORE, "ExploreHudRef", "SetShopGoal", Goal="턴테이블에서 음반을 재생하세요",
                Interaction="E  턴테이블 조작", ShowInteraction=table_target)
    for previous in (no_table, no_record):
        widget_call(graph, previous, EXPLORE, "ExploreHudRef", "SetShopGoal", Goal="먼저 음반을 고르세요",
                    Interaction="", ShowInteraction="false")
    layout(graph)

    graph = fn(bp, "EnsureExploreHUD")
    _, missing = valid(graph, get(graph, "ExploreHudRef"), graph.find_graph_entry_pin())
    end = create_widget(graph, missing, EXPLORE, "ExploreHudRef", -5)
    end = visibility(graph, end, get(graph, "ExploreHudRef"), "Collapsed")
    timer(graph, end, "RefreshExploreHUD", 0.12, loop=True)
    layout(graph)

    graph = fn(bp, "ShowDayPresentation")
    end = call_flow(graph, graph.find_graph_entry_pin(), "EnsureExploreHUD")
    exists, missing = valid(graph, get(graph, "DayTransitionRef"), end)
    created = create_widget(graph, missing, TRANSITION, "DayTransitionRef", 10)
    join = call(graph, generated(FLOW) + ":RefreshExploreHUD")
    for previous in (exists, created):
        link(previous, join.find_execute_pin())
    end = join.find_then_pin()
    bad, end = branch(graph, end, has_phase(graph, "InvalidSchedule"))
    widget_call(graph, bad, TRANSITION, "DayTransitionRef", "SetDayCard", Day="",
                Heading="방문 일정 오류", Body="방문 일정 데이터를 확인해 주세요.")
    closing = calc(graph, "BooleanOR", A=has_phase(graph, "DayEnding"),
                   B=has_phase(graph, "FinalStoryEvent"))
    close_day, open_day = branch(graph, end, closing)
    count = calc(graph, "Conv_IntToString", InInt=array_len(graph, get(graph, "CustomerQueue")))
    widget_call(graph, close_day, TRANSITION, "DayTransitionRef", "SetDayCard", Day=calendar(graph),
                Heading="오늘 영업 종료", Body=to_text(graph, concat(graph, "손님 ", count, "명 응대 완료")))
    widget_call(graph, open_day, TRANSITION, "DayTransitionRef", "SetDayCard", Day=calendar(graph),
                Heading="영업 시작", Body=to_text(graph, concat(graph, "손님 ", count, "명 방문 예정")))
    layout(graph)

    graph = fn(bp, "HideDayPresentation")
    end, _ = valid(graph, get(graph, "DayTransitionRef"), graph.find_graph_entry_pin())
    end = invoke(graph, end, UX + "Widget.RemoveFromParent", self=get(graph, "DayTransitionRef"))[0]
    end = assign(graph, end, "DayTransitionRef", "None")
    call_flow(graph, end, "RefreshExploreHUD")
    layout(graph)

    graph = fn(bp, "ShowTutorialApproachHint")
    target = param(graph, "Target", L.get_object_reference_type(unreal.Actor))
    near = param(graph, "InteractText", L.get_basic_type_by_name("string"))
    far = param(graph, "ApproachText", L.get_basic_type_by_name("string"))
    end, probe = invoke(graph, graph.find_graph_entry_pin(), generated(FLOW) + ":ProbeShopInteraction")
    target_found, unresolved = valid(graph, pin(probe, "Target", True), end)
    equal = calc(graph, "EqualEqual_ObjectObject", A=target, B=pin(probe, "Target", True))
    call_flow(graph, target_found, "SetTutorialHint", Message=select_string(graph, equal, near, far))
    call_flow(graph, unresolved, "SetTutorialHint", Message=far)
    layout(graph)

    graph = G.get_graph_editor_by_name(bp, "UpdateTutorialHint")
    entry = graph.find_graph_entry_pin()
    existing = list(entry.list_connected_pins())
    if not any("GameplayModalWidget" in str(node.get_node_title()).replace(" ", "")
               for node in graph.list_all_nodes()):
        entry.break_pin_links()
        modal, clear = valid(graph, get(graph, "GameplayModalWidget"), entry)
        call_flow(graph, modal, "SetTutorialHint", Message="")
        for continuation in existing:
            link(clear, continuation)

    graph = G.get_graph_editor_by_name(bp, "SetGameplayModalInput")
    for member in ("K2Node_VariableSet_0", "K2Node_VariableSet_1"):
        previous = byname(graph, member).find_then_pin()
        if not any("RefreshExploreHUD" in str(other.get_owning_node().get_node_title()).replace(" ", "")
                   for other in previous.list_connected_pins()):
            splice(previous, call(graph, generated(FLOW) + ":RefreshExploreHUD"))
    assert L.compile_blueprint(bp), FLOW


def main():
    unreal.InternationalizationLibrary.set_current_language("en", False)
    result = {"complete": False, "pass": False, "saved": []}
    try:
        interact = unreal.load_asset(INTERACTION)
        flow = unreal.load_asset(FLOW)
        assert interact and flow
        widgets = build_widgets()
        build_interaction_probe(interact)
        build_flow(flow)
        for asset in (*widgets, interact, flow):
            assert L.compile_blueprint(asset), asset.get_name()
        for asset in (*widgets, interact, flow):
            assert unreal.EditorAssetLibrary.save_loaded_asset(asset, False), asset.get_name()
            result["saved"].append(asset.get_path_name())
        result["pass"] = True
    except Exception:
        result["error"] = traceback.format_exc()
        unreal.log_error(result["error"])
    finally:
        result["complete"] = True
        Path(os.environ["MVP_RESULT"]).write_text(json.dumps(result, indent=2), encoding="utf-8")


main()
