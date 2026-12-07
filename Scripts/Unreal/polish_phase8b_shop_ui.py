"""Phase 8B UMG styling for in-shop HUD, day cards, turntable prompts, and listening.

Run as an Unreal Editor Python script or commandlet against the specified sandbox
project; only the four listed widget packages are saved.
"""
import json
import os
from pathlib import Path
import sys
import traceback

import unreal

ROOT = Path(unreal.Paths.project_dir()).resolve()
sys.path.insert(0, str(Path(__file__).resolve().parent))
from phase2_ui_style import FONT, widget_map
from phase8b_ui_theme import BRASS, DEEP_TEAL, INK, PAPER, TEAL, WALNUT, rounded_brush, slate



MUTED_INK = "625040"
CREAM = "F2E7D3"
LIGHT_MUTED = "CBBBA7"
LEFT = unreal.TextJustify.LEFT
RIGHT = unreal.TextJustify.RIGHT
CENTER = unreal.TextJustify.CENTER
AUTO = unreal.SlateChildSize(1, unreal.SlateSizeRule.AUTOMATIC)


def caption(widget, size, ink, alignment=LEFT, wrap=False, leading=1.12, tracking=0):
    face = unreal.load_asset(FONT)
    assert face, FONT
    font = unreal.SlateFontInfo(font_object=face, typeface_font_name="Default", size=size)
    font.set_editor_property("letter_spacing", tracking)
    if isinstance(widget, unreal.RichTextBlock):
        widget.set_default_font(font)
        widget.set_default_color_and_opacity(slate(ink))
    else:
        assert isinstance(widget, unreal.TextBlock), widget.get_name()
        widget.set_font(font)
        widget.set_color_and_opacity(slate(ink))
    widget.set_auto_wrap_text(wrap)
    widget.set_editor_property("justification", alignment)
    widget.set_editor_property("line_height_percentage", leading)


def panel(widget, inset, fill=WALNUT, radius=2, rim=None, opacity=1):
    widget.set_brush(rounded_brush(fill, radius, rim, opacity))
    widget.set_brush_color(unreal.LinearColor(1, 1, 1, 1))
    widget.set_padding(unreal.Margin(*inset))


def float_at(widget, left, right, y, align_y, align_x=0):
    slot = widget.slot
    assert isinstance(slot, unreal.CanvasPanelSlot), widget.get_name()
    slot.set_anchors(unreal.Anchors(unreal.Vector2D(left, y), unreal.Vector2D(right, y)))
    slot.set_alignment(unreal.Vector2D(align_x, align_y))
    slot.set_offsets(unreal.Margin(0, 0, 0, 0))
    slot.set_auto_size(True)


def space(widget, bottom=0, top=0):
    assert isinstance(widget.slot, unreal.VerticalBoxSlot), widget.get_name()
    widget.slot.set_size(AUTO)
    widget.slot.set_padding(unreal.Margin(0, top, 0, bottom))


def rule(bp, column, name, color_value):
    widget = unreal.EditorUtilityLibrary.find_source_widget_by_name(bp, name)
    if not widget:
        widget = unreal.EditorUtilityLibrary.add_source_widget(bp, unreal.Image, name, column.get_name())
    assert isinstance(widget, unreal.Image) and widget.get_parent() == column
    line = rounded_brush(color_value, 0)
    size = line.get_editor_property("image_size")
    size.set_editor_property("x", 1.0)
    size.set_editor_property("y", 1.2)
    line.set_editor_property("image_size", size)
    widget.set_brush(line)
    widget.set_visibility(unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    return widget


def arrange(column, rows):
    assert {w.get_name() for w in column.get_all_children()} == {w.get_name() for w, _, _ in rows}
    for widget, top, bottom in rows:
        widget.remove_from_parent()
        assert column.add_child_to_vertical_box(widget)
        space(widget, bottom=bottom, top=top)


def button(widget, secondary=False):
    style = widget.get_editor_property("widget_style")
    fills = ("2D2925", "3F3A34", "201C19", "373330") if secondary else (DEEP_TEAL, TEAL, "263D39", "373330")
    rims = ("786854", "AF9470", "AF9470", "51443A") if secondary else ("70897E", "C3A473", BRASS, "51443A")
    for state, fill, rim in zip(("normal", "hovered", "pressed", "disabled"), fills, rims):
        style.set_editor_property(state, rounded_brush(fill, 2.5, rim))
    style.set_editor_property("normal_padding", unreal.Margin(13, 10, 13, 10))
    style.set_editor_property("pressed_padding", unreal.Margin(13, 11, 13, 9))
    widget.set_style(style)
    widget.set_background_color(unreal.LinearColor(1, 1, 1, 1))
    caption(widget.get_content(), 18, CREAM, CENTER)


def explore(_bp, w):
    goal, day, track = (w[n] for n in ("GoalCard", "DayCard", "TrackCard"))
    float_at(goal, .038, .39, .052, 0)
    float_at(day, .969, .969, .052, 0, 1)
    float_at(track, .966, .966, .944, 1, 1)
    panel(goal, (14, 9, 16, 9), opacity=.96)
    panel(day, (14, 8, 14, 10), opacity=.95)
    panel(track, (14, 8, 14, 9), opacity=.95)
    caption(w["GoalText"], 20, CREAM, wrap=True)
    caption(w["InteractionText"], 19, "E7BF87", wrap=True)
    caption(w["DayText"], 17, CREAM, RIGHT, tracking=60)
    caption(w["ProgressText"], 15, LIGHT_MUTED, RIGHT)
    caption(w["PlaybackStatusText"], 14, LIGHT_MUTED, RIGHT)
    caption(w["TrackText"], 18, CREAM, RIGHT)


def day_review(bp, w):
    stock = w["TransitionCard"]
    float_at(stock, .052, .375, .13, 0)
    panel(stock, (21, 15, 21, 18), PAPER, 1, "AE9371")
    day, heading, entry = (w[k] for k in ("TransitionDay", "TransitionHeading", "TransitionBody"))
    caption(day, 16, MUTED_INK, tracking=95)
    caption(heading, 29, INK, wrap=True)
    caption(entry, 18, INK, wrap=True, leading=1.2)
    column = w["TransitionCardStack"]
    division = rule(bp, column, "LedgerRule", "9C8063")
    arrange(column, [(day, 0, 3), (heading, 1, 4), (division, 4, 9), (entry, 0, 0)])


def turntable(_bp, w):
    hint = w["PhysicalHintPanel"]
    float_at(hint, .285, .715, .962, 1)
    panel(hint, (17, 10, 17, 11), WALNUT, 3, "7E684B", .97)
    caption(w["PhysicalHint"], 21, CREAM, CENTER, wrap=True)
    assert hint.get_visibility() == unreal.SlateVisibility.HIT_TEST_INVISIBLE


def listening(bp, w):
    container = w["ResultPanel"]
    float_at(container, .042, .362, .944, 1)
    panel(container, (17, 14, 17, 14), WALNUT, 3, "695645", .97)
    title, artist, mode, actions = (w[n] for n in ("RecordTitle", "ListeningArtist", "ListeningMode", "ListeningActions"))
    caption(title, 27, CREAM, wrap=True)
    caption(artist, 17, LIGHT_MUTED, wrap=True)
    caption(mode, 16, "E7BF87", wrap=True)
    column = w["ResultLayout"]
    division = rule(bp, column, "PlaybackRule", "796445")
    # The existing title, player mode and both action objects remain bound.
    remaining = [child for child in column.get_all_children()
                 if child not in (title, artist, mode, actions, division)]
    assert all(child.get_visibility() == unreal.SlateVisibility.COLLAPSED for child in remaining)
    arrange(column, [(child, 0, 0) for child in remaining] +
            [(title, 0, 2), (artist, 1, 6), (mode, 0, 5), (division, 0, 10), (actions, 0, 0)])
    button(w["ListenThrough"], secondary=True)
    button(w["FinishListening"])


SCREENS = (
    ("HUD/WBP_ExploreHUD", explore),
    ("HUD/WBP_DayTransition", day_review),
    ("Turntable/WBP_Turntable", turntable),
    ("Listening/WBP_Listening", listening),
)


def main():
    assert ROOT == Path(os.environ["PHASE8B_EXPECTED_PROJECT"]).resolve()
    assert ROOT.name == "IntegrationProject" and ROOT.parent.name == "Phase8B"
    output = Path(os.environ["MVP_RESULT"])
    report = {"complete": False, "pass": False, "saved": [], "compiled": []}
    try:
        blueprints = []
        for rel, edit in SCREENS:
            bp = unreal.load_asset("/Game/RecordShop/UI/" + rel)
            assert bp
            edit(bp, widget_map(bp))
            assert unreal.BlueprintEditorLibrary.compile_blueprint(bp), rel
            blueprints.append(bp)
            report["compiled"].append(rel)
        for bp in blueprints:
            assert unreal.EditorAssetLibrary.save_loaded_asset(bp, False), bp.get_path_name()
            report["saved"].append(bp.get_path_name())
        report["pass"] = True
    except Exception:
        report["fatal"] = traceback.format_exc()
        unreal.log_error(report["fatal"])
    finally:
        report["complete"] = True
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if not report["pass"]:
        raise RuntimeError(report["fatal"])


if __name__ == "__main__":
    main()

