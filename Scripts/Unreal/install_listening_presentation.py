"""Author the Phase 1C gameplay widgets through Unreal Editor's public APIs.

Run via run_mvp_validation.py in an Editor session. The widget raises requests
and the GameFlow owns playback, focus, and teardown.
"""

import json
import os
from pathlib import Path
import sys
import traceback

import unreal

ROOT = Path(unreal.Paths.project_dir())
sys.path.insert(0, str(ROOT / "Scripts/Unreal"))
from narrative_graph_helpers import (  # noqa: E402
    L,
    action,
    call,
    dispatch,
    evgraph,
    fn,
    get,
    invoke,
    layout,
    link,
    param,
    pin,
    selfref,
    splice,
    val,
    visibility,
)

UI = "/Game/RecordShop/UI"
LISTENING = UI + "/Listening/WBP_Listening"
RESULT = UI + "/Result/WBP_Result_IntegrationFallback"
TURNTABLE = UI + "/Turntable/WBP_Turntable"
PROLOGUE = UI + "/Prologue/WBP_Prologue"
FONT = UI + "/Fonts/NanumGothic_Font"
WIDGET_VISIBILITY = unreal.SlateVisibility
LIGHT = unreal.LinearColor(0.96, 0.92, 0.84, 1)
MUTED = unreal.LinearColor(0.83, 0.78, 0.69, 1)
ACCENT = unreal.LinearColor(0.99, 0.82, 0.56, 1)
DARK = unreal.LinearColor(0.025, 0.019, 0.014, 0.94)
RECORD_CONTROLS = (
    "BTN_OpenLid", "BTN_PlaceRecord", "BTN_SelectRPM", "BTN_MoveTonearm",
    "BTN_Play", "VB_RPMOptions", "BTN_RPM33", "BTN_RPM45", "BTN_RPM78",
)
LISTENING_ACTIONS = (
    ("ListenThrough", "끝까지 듣기", "OnListenThrough"),
    ("FinishListening", "감상 마치기", "OnFinishListening"),
)


def widget(bp, name):
    source = unreal.EditorUtilityLibrary.find_source_widget_by_name(bp, name)
    assert source, (bp.get_name(), name)
    return source


def add_widget(bp, kind, name, parent):
    source = unreal.EditorUtilityLibrary.add_source_widget(bp, kind, name, parent)
    assert source and source.get_name() == name, (bp.get_name(), name)
    return source


def font(widget_object, size, color):
    info = unreal.SlateFontInfo(
        font_object=unreal.load_asset(FONT), typeface_font_name="Default", size=size,
    )
    slate_color = unreal.SlateColor(specified_color=color)
    if isinstance(widget_object, unreal.RichTextBlock):
        widget_object.set_default_font(info)
        widget_object.set_default_color_and_opacity(slate_color)
    else:
        assert isinstance(widget_object, unreal.TextBlock), widget_object.get_name()
        widget_object.set_font(info)
        widget_object.set_color_and_opacity(slate_color)


def bottom_card(panel, left, right, bottom=0.955):
    slot = panel.slot
    assert isinstance(slot, unreal.CanvasPanelSlot), panel.get_name()
    slot.set_anchors(unreal.Anchors(
        unreal.Vector2D(left, bottom), unreal.Vector2D(right, bottom),
    ))
    slot.set_alignment(unreal.Vector2D(0, 1))
    slot.set_offsets(unreal.Margin(0, 0, 0, 0))
    slot.set_auto_size(True)
    panel.set_brush_color(DARK)


def caption(bp, name, parent, value, size, color=LIGHT):
    label = add_widget(bp, unreal.RichTextBlock, name, parent)
    label.set_text(value)
    label.set_auto_wrap_text(True)
    font(label, size, color)
    return label


def compact_button(button, secondary):
    colors = (
        ((0.09, 0.065, 0.043), (0.22, 0.14, 0.07), (0.33, 0.20, 0.09))
        if secondary else
        ((0.16, 0.105, 0.052), (0.28, 0.174, 0.077), (0.38, 0.24, 0.12))
    )
    style = button.get_editor_property("widget_style")
    for state, color in zip(("normal", "hovered", "pressed"), colors):
        brush = style.get_editor_property(state)
        brush.set_editor_property(
            "tint_color", unreal.SlateColor(specified_color=unreal.LinearColor(*color, 1)),
        )
        style.set_editor_property(state, brush)
    style.set_editor_property("normal_padding", unreal.Margin(12, 9, 12, 9))
    style.set_editor_property("pressed_padding", unreal.Margin(12, 10, 12, 8))
    button.set_style(style)
    button.set_background_color(unreal.LinearColor(1, 1, 1, 1))


def set_caption_function(bp, function_name, argument, member):
    graph = fn(bp, function_name)
    value = param(graph, argument, L.get_basic_type_by_name("text"))
    invoke(
        graph, graph.find_graph_entry_pin(), "/Script/UMG.RichTextBlock.SetText",
        self=get(graph, member), InText=value,
    )
    layout(graph)


def configure_listening():
    bp = unreal.load_asset(LISTENING)
    if not bp:
        bp = unreal.EditorAssetLibrary.duplicate_asset(PROLOGUE, LISTENING)
    assert bp, LISTENING

    if unreal.EditorUtilityLibrary.find_source_widget_by_name(bp, "ListenThrough"):
        assert widget(bp, "FinishListening")
        assert "SetListeningTitle" in {graph.get_name() for graph in L.list_graphs(bp)}
        return bp

    graph = evgraph(bp)
    init, = [
        node for node in graph.list_all_nodes()
        if node.get_class().get_name() == "K2Node_Event"
        and "initialized" in str(node.get_node_title()).lower()
    ]
    graph.remove_nodes([
        node for node in graph.list_all_nodes() if node.get_name() != init.get_name()
    ])
    for name in [node.get_name() for node in L.list_graphs(bp)]:
        if name.startswith(("Set", "Configure", "OnKeyDown")):
            L.remove_function_graph(bp, name)
    assert graph.remove_member_variable("FlowRef")

    panel = widget(bp, "ResultPanel")
    bottom_card(panel, 0.035, 0.38)
    panel.set_padding(unreal.Margin(16, 12, 16, 12))
    panel.set_render_translation(unreal.Vector2D(0, 0))
    panel.set_render_opacity(1)
    panel.set_visibility(WIDGET_VISIBILITY.SELF_HIT_TEST_INVISIBLE)
    container = widget(bp, "ResultLayout")
    container.set_visibility(WIDGET_VISIBILITY.SELF_HIT_TEST_INVISIBLE)
    for name in ("Heading", "Continue", "ScoreStatus", "RecordID"):
        widget(bp, name).set_visibility(WIDGET_VISIBILITY.COLLAPSED)

    mode = add_widget(bp, unreal.RichTextBlock, "ListeningMode", container.get_name())
    mode.set_text("짧게 듣기 · 약 10초")
    font(mode, 15, MUTED)
    title = widget(bp, "RecordTitle")
    title.remove_from_parent()
    container.add_child_to_vertical_box(title)
    title.slot.set_padding(unreal.Margin(0, 3, 0, 8))
    title.set_text("재생 중")
    title.set_auto_wrap_text(True)
    font(title, 23, ACCENT)

    actions = add_widget(bp, unreal.HorizontalBox, "ListeningActions", container.get_name())
    for index, (button_name, label, dispatcher) in enumerate(LISTENING_ACTIONS):
        button = add_widget(bp, unreal.Button, button_name, actions.get_name())
        button.set_style(widget(bp, "Continue").get_editor_property("widget_style"))
        compact_button(button, secondary=(index == 0))
        button.slot.set_size(unreal.SlateChildSize(1, unreal.SlateSizeRule.FILL))
        if index == 0:
            button.slot.set_padding(unreal.Margin(0, 0, 8, 0))
        caption(bp, button_name + "Label", button_name, label, 17)
        assert L.add_event_dispatcher(bp, dispatcher)

    assert L.compile_blueprint(bp), LISTENING
    previous = init.find_then_pin()
    for name, _, dispatcher in LISTENING_ACTIONS:
        button_ref = get(graph, name)
        handler = graph.add_custom_event_node("Request" + name)
        assert handler
        dispatch(graph, handler.find_then_pin(), dispatcher)
        binder = action(graph, "Bind Event to OnClicked", [button_ref], unreal.Button)
        link(button_ref, pin(binder, "self"))
        link(pin(handler, "OutputDelegate", True), pin(binder, "Delegate"))
        link(previous, binder.find_execute_pin())
        previous = binder.find_then_pin()
    layout(graph)

    set_caption_function(bp, "SetListeningTitle", "Title", "RecordTitle")
    graph = fn(bp, "SetListeningFullTrack")
    end, _ = invoke(
        graph, graph.find_graph_entry_pin(), "/Script/UMG.RichTextBlock.SetText",
        self=get(graph, "ListeningMode"), InText="곡이 끝날 때까지",
    )
    end = visibility(graph, end, get(graph, "ListenThrough"), "Collapsed")
    invoke(graph, end, "/Script/UMG.Widget.SetKeyboardFocus", self=get(graph, "FinishListening"))
    layout(graph)
    return bp


def configure_result():
    bp = unreal.load_asset(RESULT)
    assert bp, RESULT
    panel = widget(bp, "ResultPanel")
    bottom_card(panel, 0.035, 0.349)
    panel.set_padding(unreal.Margin(16, 13, 16, 13))
    widget(bp, "Heading").set_visibility(WIDGET_VISIBILITY.COLLAPSED)

    title = widget(bp, "RecordTitle")
    title.slot.set_padding(unreal.Margin(0, 0, 0, 6))
    title.set_auto_wrap_text(True)
    font(title, 24, ACCENT)

    feedback = widget(bp, "ScoreStatus")
    feedback.slot.set_size(unreal.SlateChildSize(1, unreal.SlateSizeRule.AUTOMATIC))
    feedback.set_auto_wrap_text(True)
    feedback.set_editor_property("line_height_percentage", 1.12)
    font(feedback, 17, LIGHT)

    button = widget(bp, "Continue")
    button.slot.set_padding(unreal.Margin(0, 10, 0, 0))
    compact_button(button, secondary=False)
    font(button.get_content(), 17, LIGHT)
    return bp


def configure_turntable_hint():
    bp = unreal.load_asset(TURNTABLE)
    assert bp, TURNTABLE
    if unreal.EditorUtilityLibrary.find_source_widget_by_name(bp, "PhysicalHint"):
        assert "SetPhysicalHint" in {graph.get_name() for graph in L.list_graphs(bp)}
        return bp

    old_panel = widget(bp, "BTN_OpenLid").get_parent().get_parent()
    canvas = old_panel.get_parent()
    assert isinstance(old_panel, unreal.Border) and isinstance(canvas, unreal.CanvasPanel)
    for name in RECORD_CONTROLS:
        widget(bp, name).set_visibility(WIDGET_VISIBILITY.COLLAPSED)
    old_panel.set_visibility(WIDGET_VISIBILITY.COLLAPSED)
    canvas.set_visibility(WIDGET_VISIBILITY.SELF_HIT_TEST_INVISIBLE)
    if canvas.get_parent():
        canvas.get_parent().set_visibility(WIDGET_VISIBILITY.SELF_HIT_TEST_INVISIBLE)

    hint_panel = add_widget(bp, unreal.Border, "PhysicalHintPanel", canvas.get_name())
    bottom_card(hint_panel, 0.28, 0.72)
    hint_panel.set_padding(unreal.Margin(14, 8, 14, 8))
    hint_panel.set_visibility(WIDGET_VISIBILITY.HIT_TEST_INVISIBLE)
    hint = caption(
        bp, "PhysicalHint", hint_panel.get_name(), "턴테이블 앞으로 이동 중 · Esc 취소", 19, ACCENT,
    )
    hint.set_editor_property("justification", unreal.TextJustify.CENTER)

    assert L.compile_blueprint(bp), TURNTABLE
    set_caption_function(bp, "SetPhysicalHint", "Hint", "PhysicalHint")
    graph = evgraph(bp)
    construct, = [
        node for node in graph.list_all_nodes()
        if node.get_class().get_name() == "K2Node_Event"
        and str(node.get_node_title()).lower().strip() in ("event construct", "construct")
    ]
    node = call(graph, "/Script/UMG.Widget.SetVisibility")
    link(selfref(graph), pin(node, "self"))
    val(pin(node, "InVisibility"), "SelfHitTestInvisible")
    splice(construct.find_then_pin(), node)
    return bp


def main():
    unreal.InternationalizationLibrary.set_current_language("en", False)
    output = Path(os.environ["MVP_RESULT"])
    response = {"complete": False, "pass": False, "saved": []}
    try:
        assets = (configure_listening(), configure_result(), configure_turntable_hint())
        for asset in assets:
            assert L.compile_blueprint(asset), asset.get_path_name()
        for asset in assets:
            assert unreal.EditorAssetLibrary.save_loaded_asset(asset, False), asset.get_path_name()
            response["saved"].append(asset.get_path_name())
        response["pass"] = True
    except Exception:
        response["fatal"] = traceback.format_exc()
    response["complete"] = True
    output.write_text(json.dumps(response, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
