"""Apply the Phase 2 layout to the existing Production presentation widgets."""

import json
import os
from pathlib import Path
import sys
import traceback

import unreal

ROOT = Path(unreal.Paths.project_dir())
sys.path.insert(0, str(ROOT / "Scripts/Unreal"))
from narrative_graph_helpers import G, L, byname, call, fn, get, invoke, layout, link, param, pin, val
from phase2_ui_style import AMBER, DARK, MUTED, PAPER, bottom_card, button_style, card_style, text_style, widget_map

UI = "/Game/RecordShop/UI/"
TEXT_CALL = "/Script/UMG.RichTextBlock.SetText"
AUTO = unreal.SlateChildSize(1, unreal.SlateSizeRule.AUTOMATIC)
VISIBILITY = unreal.SlateVisibility


def apply_card(panel, left, right, bottom=0.95, inset=(18, 14, 18, 14)):
    bottom_card(panel, left, right, bottom)
    panel.set_padding(unreal.Margin(*inset))


def stack_space(widget, bottom=0, top=0):
    slot = widget.slot
    assert isinstance(slot, unreal.VerticalBoxSlot), widget.get_name()
    slot.set_padding(unreal.Margin(0, top, 0, bottom))
    slot.set_size(AUTO)


def action_button(button, secondary=False, size=19):
    button_style(button, secondary)
    label = button.get_content()
    text_style(label, size, MUTED if secondary else PAPER, wrap=False)


def add_rich_text(bp, name, parent):
    widget = unreal.EditorUtilityLibrary.find_source_widget_by_name(bp, name)
    if widget is None:
        widget = unreal.EditorUtilityLibrary.add_source_widget(
            bp, unreal.RichTextBlock, name, parent.get_name(),
        )
    assert widget and widget.get_parent() == parent, name
    return widget


def move_to_end(parent, widget):
    widget.remove_from_parent()
    assert parent.add_child_to_vertical_box(widget), widget.get_name()


def anchor_defaults(bp, graph_name, rectangles):
    graph = G.get_graph_editor_by_name(bp, graph_name)
    setters = [node for node in graph.list_all_nodes() if str(node.get_node_title()) == "SetAnchors"]
    assert len(setters) == len(rectangles), (graph_name, len(setters))
    setters.sort(key=lambda node: int(node.get_name().rsplit("_", 1)[-1]))
    for node, (left, right, bottom) in zip(setters, rectangles):
        value = f"(Minimum=(X={left},Y={bottom}),Maximum=(X={right},Y={bottom}))"
        val(pin(node, "InAnchors"), value)


def title(bp, ws):
    panel = ws["ResultPanel"]
    apply_card(panel, 0.064, 0.405, 0.87, inset=(27, 22, 27, 19))
    card_style(panel, DARK, 0.96)
    name = ws["RecordTitle"]
    text_style(name, 49, PAPER, wrap=False)
    stack_space(name, bottom=19)
    action_button(ws["Continue"], size=21)
    stack_space(ws["Continue"], bottom=7)
    action_button(ws["Quit"], secondary=True, size=18)
    stack_space(ws["Quit"])


def note_card(ws):
    text_style(ws["RecordTitle"], 29, AMBER)
    stack_space(ws["RecordTitle"], bottom=7)
    text_style(ws["ScoreStatus"], 20)
    ws["ScoreStatus"].set_editor_property("line_height_percentage", 1.12)
    stack_space(ws["ScoreStatus"], bottom=10)
    action_button(ws["Continue"])
    stack_space(ws["Continue"])


def prologue(bp, ws):
    apply_card(ws["ResultPanel"], 0.51, 0.95, 0.95)
    note_card(ws)
    note = (0.51, 0.95, 0.95)
    anchor_defaults(bp, "SetOpeningCardPage", (note, note))
    # All three routes share this widget. Keep move-only and shop hints in their top-left lane.
    anchor_defaults(bp, "SetOpeningMoveHintLayout", ((0.038, 0.25, 0.144), (0.038, 0.44, 0.26)))
    anchor_defaults(bp, "ConfigureHint", ((0.038, 0.44, 0.26),))


def dialogue(bp, ws):
    apply_card(ws["DialoguePanel"], 0.17, 0.83, 0.948, inset=(20, 13, 20, 12))
    text_style(ws["Speaker"], 22, AMBER)
    stack_space(ws["Speaker"], bottom=4)
    text_style(ws["DialogueText"], 22)
    ws["DialogueText"].set_editor_property("line_height_percentage", 1.12)
    stack_space(ws["DialogueText"], bottom=8)
    action_button(ws["Next"])
    ws["NextLabel"].set_min_desired_width(92)
    ws["NextLabel"].set_editor_property("justification", unreal.TextJustify.CENTER)
    stack_space(ws["Next"])
    ws["Next"].slot.set_horizontal_alignment(unreal.HorizontalAlignment.H_ALIGN_RIGHT)


def turntable(bp, ws):
    panel = ws["PhysicalHintPanel"]
    apply_card(panel, 0.24, 0.76, 0.962, inset=(12, 8, 12, 8))
    text_style(ws["PhysicalHint"], 19)
    assert panel.get_visibility() == VISIBILITY.HIT_TEST_INVISIBLE


def listening(bp, ws):
    apply_card(ws["ResultPanel"], 0.038, 0.395, 0.95, inset=(17, 13, 17, 13))
    column = ws["ResultLayout"]
    artist = add_rich_text(bp, "ListeningArtist", column)
    text_style(ws["RecordTitle"], 26, AMBER)
    text_style(artist, 18)
    text_style(ws["ListeningMode"], 16, MUTED)
    for item, spacing in ((ws["RecordTitle"], 3), (artist, 4), (ws["ListeningMode"], 10), (ws["ListeningActions"], 0)):
        move_to_end(column, item)
        stack_space(item, bottom=spacing)
    action_button(ws["ListenThrough"], secondary=True, size=18)
    action_button(ws["FinishListening"], size=18)

    assert L.compile_blueprint(bp), bp.get_name()
    graph = fn(bp, "SetListeningRecord")
    text_type = L.get_basic_type_by_name("text")
    title_input = param(graph, "Title", text_type)
    artist_input = param(graph, "Artist", text_type)
    end, _ = invoke(graph, graph.find_graph_entry_pin(), TEXT_CALL, self=get(graph, "RecordTitle"), InText=title_input)
    invoke(graph, end, TEXT_CALL, self=get(graph, "ListeningArtist"), InText=artist_input)
    layout(graph)


def result(bp, ws):
    apply_card(ws["ResultPanel"], 0.036, 0.342, 0.95, inset=(16, 13, 16, 13))
    column = ws["ResultLayout"]
    feedback = ws["ScoreStatus"]
    grade = add_rich_text(bp, "ResultOutcome", column)
    reaction = add_rich_text(bp, "ResultReaction", column)
    text_style(ws["RecordTitle"], 24, AMBER)
    stack_space(ws["RecordTitle"], bottom=6)
    text_style(reaction, 20)
    reaction.set_editor_property("line_height_percentage", 1.1)
    stack_space(reaction, bottom=7)
    text_style(grade, 16, MUTED)
    move_to_end(column, grade)
    stack_space(grade, bottom=10)
    action_button(ws["Continue"])
    move_to_end(column, ws["Continue"])
    stack_space(ws["Continue"])
    ws["Continue"].slot.set_horizontal_alignment(unreal.HorizontalAlignment.H_ALIGN_LEFT)
    feedback.set_visibility(VISIBILITY.COLLAPSED)

    # Retain the canonical full ScoreStatus for legacy consumers and present its authored lines separately.
    assert L.compile_blueprint(bp), bp.get_name()
    graph = G.get_graph_editor_by_name(bp, "SetRawScoreDisplay")
    if any(str(n.get_node_title()) == "Get ResultReaction" for n in graph.list_all_nodes()):
        return
    setter = byname(graph, "K2Node_CallFunction_3")
    assert str(setter.get_node_title()) == "SetText"
    text_converter, = pin(setter, "InText").list_connected_pins()
    source, = pin(text_converter.get_owning_node(), "InString").list_connected_pins()
    split = call(graph, "/Script/Engine.KismetStringLibrary.Split")
    link(source, pin(split, "SourceString"))
    val(pin(split, "InStr"), "\n")
    has_reaction = pin(split, "ReturnValue", True)
    grade_text = call(graph, "/Script/Engine.KismetMathLibrary.SelectString")
    link(pin(split, "LeftS", True), pin(grade_text, "A"))
    link(source, pin(grade_text, "B"))
    link(has_reaction, pin(grade_text, "bPickA"))
    end = setter.find_then_pin()
    for target, source_text in (("ResultReaction", pin(split, "RightS", True)), ("ResultOutcome", pin(grade_text, "ReturnValue", True))):
        convert = call(graph, "/Script/Engine.KismetTextLibrary.Conv_StringToText")
        link(source_text, pin(convert, "InString"))
        end, _ = invoke(graph, end, TEXT_CALL, self=get(graph, target), InText=pin(convert, "ReturnValue", True))
    layout(graph)


def ending(bp, ws):
    apply_card(ws["ResultPanel"], 0.55, 0.95, 0.946)
    note_card(ws)
    text_style(ws["Heading"], 17, MUTED)
    stack_space(ws["Heading"], bottom=5)
    action_button(ws["SkipCredits"], secondary=True, size=18)
    stack_space(ws["SkipCredits"], top=6)
    anchor_defaults(bp, "SetEndingCardPage", tuple(
        (left, 0.95, 0.946) for left in (0.55, 0.57, 0.57, 0.55, 0.51, 0.49, 0.49, 0.54, 0.55)
    ))
    anchor_defaults(bp, "SetCreditsCardExpanded", ((0.49, 0.95, 0.946), (0.54, 0.95, 0.946)))


def main():
    unreal.InternationalizationLibrary.set_current_language("en", False)
    path = Path(os.environ["MVP_RESULT"])
    response = {"complete": False, "pass": False, "saved": [], "compiled": []}
    configurations = (
        ("Title/WBP_Title", title),
        ("Prologue/WBP_Prologue", prologue),
        ("Dialogue/WBP_Dialogue", dialogue),
        ("Turntable/WBP_Turntable", turntable),
        ("Listening/WBP_Listening", listening),
        ("Result/WBP_Result_IntegrationFallback", result),
        ("Ending/WBP_Ending", ending),
    )
    try:
        assets = []
        for name, apply in configurations:
            response["working_on"] = name
            asset = unreal.load_asset(UI + name)
            assert asset, name
            apply(asset, widget_map(asset))
            assert L.compile_blueprint(asset), name
            assets.append(asset)
            response["compiled"].append(asset.get_path_name())
        for asset in assets:
            assert unreal.EditorAssetLibrary.save_loaded_asset(asset, False), asset.get_path_name()
            response["saved"].append(asset.get_path_name())
        response.pop("working_on", None)
        response["pass"] = True
    except Exception:
        response["fatal"] = traceback.format_exc()
    response["complete"] = True
    path.write_text(json.dumps(response, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
