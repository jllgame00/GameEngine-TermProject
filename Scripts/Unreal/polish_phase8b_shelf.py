"""Restyle the production record-selection widget in an independent Phase 8B Unreal project."""
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback

import unreal

PROJECT = Path(unreal.Paths.project_dir()).resolve()
sys.path.insert(0, str(Path(__file__).resolve().parent))
from phase2_ui_style import text_style, widget_map
from phase8b_ui_theme import AMBER, BRASS, INK, PAPER, TEAL, WALNUT, rgb, rounded_brush, slate

ASSET = "/Game/RecordShop/UI/RecordSelection/WBP_RecordSelect"
CREAM, LIGHT_INK, PAPER_INK = "F4E8D2", "D7C8AE", "524A40"
WIRE = unreal.BlueprintEditorLibrary
PAD = unreal.Margin
VISUAL = unreal.SlateVisibility.HIT_TEST_INVISIBLE
AUTO = unreal.SlateChildSize(1, unreal.SlateSizeRule.AUTOMATIC)


def brush(fill, line=None, radius=1, opacity=1):
    return rounded_brush(fill, radius, line, opacity)


def panel(box, fill, padding, line=None, radius=1):
    box.set_brush(brush(fill, line, radius))
    box.set_brush_color(unreal.LinearColor(1,1,1,1))
    box.set_padding(PAD(*padding))


def caption(widget, size, color, wrap=False, align=unreal.TextJustify.LEFT, leading=1.08):
    text_style(widget, size, rgb(color), wrap=wrap)
    widget.set_editor_property("justification", align)
    widget.set_editor_property("line_height_percentage", leading)


def image_size(brush_value,x,y):
    # UImage.SetDesiredSizeOverride only affects an already-created live Slate surface.
    size=brush_value.get_editor_property("image_size")
    size.set_editor_property("x",float(x))
    size.set_editor_property("y",float(y))
    brush_value.set_editor_property("image_size",size)
    return brush_value


def action(button, backgrounds, rims, inset, radius=2):
    style = button.get_editor_property("widget_style")
    for state, fill, line in zip(("normal", "hovered", "pressed", "disabled"), backgrounds, rims):
        style.set_editor_property(state, brush(fill, line, radius))
    style.set_editor_property("normal_padding", PAD(*inset))
    l,t,r,b = inset
    style.set_editor_property("pressed_padding", PAD(l,t+1,r,max(0,b-1)))
    button.set_style(style)
    button.set_background_color(unreal.LinearColor(1,1,1,1))


def fill(widget, value=1):
    widget.slot.set_size(unreal.SlateChildSize(value, unreal.SlateSizeRule.FILL))


def ensure(bp, cls, name, parent):
    w = unreal.EditorUtilityLibrary.find_source_widget_by_name(bp,name)
    if not w:
        w = unreal.EditorUtilityLibrary.add_source_widget(bp,cls,name,parent.get_name())
    assert isinstance(w,cls) and w.get_parent() == parent, name
    return w


def paper_memo(bp, w):
    content = w["PresentationContent"]
    quote = w["ShelfQuote"]
    original = list(content.get_all_children())
    paper = ensure(bp, unreal.Border, "ShelfMemoPaper", content)
    if quote.get_parent() == content:
        # Keep every original row after the new paper strip, including legacy collapsed widgets.
        following = original[original.index(quote) + 1:]
        quote.remove_from_parent()
        assert paper.add_child(quote)
        for child in following:
            slot = child.slot
            old = {p:slot.get_editor_property(p) for p in ("size","padding","horizontal_alignment","vertical_alignment")}
            child.remove_from_parent()
            new = content.add_child_to_vertical_box(child)
            for key, value in old.items():
                new.set_editor_property(key,value)
    assert quote.get_parent() == paper
    paper.set_visibility(VISUAL)
    panel(paper, "D5C5A8", (15, 5, 15, 6), radius=0)
    paper.slot.set_padding(PAD(0, 5, 0, 17))
    paper.slot.set_size(AUTO)
    caption(quote, 20, INK, wrap=True, leading=1.12)


def sleeve(bp, w, i):
    container = w[f"Sleeve{i}"]
    button = w[f"BTN_LP{i:02}"]
    rack_caption = ensure(bp, unreal.HorizontalBox, f"ShelfSleeveCaption{i}", container)
    rack_caption.set_visibility(VISUAL)
    title, mark = w[f"SleeveTitle{i}"], w[f"SleeveSelected{i}"]
    if title.get_parent() != rack_caption:
        title.remove_from_parent()
        assert rack_caption.add_child_to_horizontal_box(title)
    mark.remove_from_parent()
    assert container.add_child_to_vertical_box(mark)
    fill(title)
    title.slot.set_padding(PAD(0, 0, 0, 0))
    mark.slot.set_size(AUTO)
    mark.set_text("선택됨")
    caption(title, 20, CREAM, wrap=True)
    caption(mark, 15, "E6BC7B")
    # Hidden markers still reserve their small row. All covers remain equal when a long title is selected.
    mark.slot.set_padding(PAD(34,0,5,0))
    rack_caption.slot.set_padding(PAD(34,5,5,1))
    button.slot.set_padding(PAD(1, 1, 5, 8))
    action(button, (WALNUT,"3D332A","4A3B2D",WALNUT), (None,BRASS,AMBER,None), (7,5,7,4), radius=1)
    scale, image = w[f"RecordCover{i}Scale"],w[f"RecordCover{i}"]
    scale.set_stretch(unreal.Stretch.SCALE_TO_FIT)
    scale.slot.set_padding(PAD(1,1,1,1))
    fill(scale)
    image.set_brush(image_size(image.get_editor_property("brush"),250,250))


def details(bp, w):
    box = w["RecordDetails"]
    card = w["RecordDetailsPanel"]
    panel(card, PAPER, (23,18,23,17), "A58A63")
    card.slot.set_padding(PAD(23,0,0,0))
    fill(card,.39)
    title, artist, genre, description = (w["Detail"+k] for k in ("Title","Artist","Genre","Description"))
    credits = ensure(bp,unreal.HorizontalBox,"ShelfDetailCredits",box)
    credits.set_visibility(VISUAL)
    rule = ensure(bp,unreal.Image,"ShelfDetailRule",box)
    rule.set_brush(image_size(brush("AD9775",radius=0),1,1))
    rule.set_visibility(VISUAL)
    for label in (artist, genre):
        if label.get_parent() != credits:
            label.remove_from_parent()
            assert credits.add_child_to_horizontal_box(label)
    fill(artist)
    artist.slot.set_padding(PAD(0,0,15,0))
    genre.slot.set_size(AUTO)
    caption(artist,19,PAPER_INK,wrap=True)
    caption(genre,17,"445F57",align=unreal.TextJustify.RIGHT)
    cover = w["DetailCoverScale"]
    cover.set_stretch(unreal.Stretch.SCALE_TO_FIT)
    image=w["DetailCover"]
    image.set_brush(image_size(image.get_editor_property("brush"),485,485))
    rows = [(cover, (0,0,0,14)), (title,(0,0,0,2)), (credits,(0,0,0,7)), (description,(0,0,0,12)),
            (rule,(0,0,0,12)), (w["RecordActions"],(0,0,0,0))]
    assert set(box.get_all_children()) == {row for row,_ in rows}
    for row, padding in rows:
        row.remove_from_parent()
        slot = box.add_child_to_vertical_box(row)
        slot.set_padding(PAD(*padding))
        slot.set_size(AUTO)
    fill(cover)
    caption(title,31,INK,wrap=True)
    caption(description,19,INK,wrap=True,leading=1.2)
    preview, confirm = w["PreviewButton"],w["RecommendButton"]
    fill(preview,.44)
    fill(confirm,.56)
    preview.slot.set_padding(PAD(0,0,5,0))
    confirm.slot.set_padding(PAD(5,0,0,0))
    action(preview, ("D6C7AB","EDE2CB","CABB9D","C8BEAA"), ("8F7C5A",BRASS,"78684F","AD9F87"), (6,10,6,10))
    action(confirm, ("374F49",TEAL,"2E423C","807E6F"), ("526B5F",BRASS,AMBER,"A39782"), (6,10,6,10))
    caption(w["PreviewButtonLabel"],18,INK,align=unreal.TextJustify.CENTER)
    caption(w["RecommendButtonLabel"],18,CREAM,align=unreal.TextJustify.CENTER)


def filter_indicator(bp,w,name):
    button,label=w["Filter"+name],w["FilterLabel"+name]
    genres=w["ShelfGenres"]
    container_name="ShelfFilterContent"+name
    overlay=unreal.EditorUtilityLibrary.find_source_widget_by_name(bp,container_name)
    if not overlay:
        overlay=unreal.EditorUtilityLibrary.add_source_widget(bp,unreal.Overlay,container_name,genres.get_name())
    elif overlay.get_parent()!=genres:
        overlay.remove_from_parent()
        assert genres.add_child_to_horizontal_box(overlay)
    # The filter graph disables its active button. The label is a visual-only sibling so it stays legible.
    if button.get_parent()!=overlay:
        button.remove_from_parent()
        assert overlay.add_child_to_overlay(button)
    label.remove_from_parent()
    assert overlay.add_child_to_overlay(label)
    overlay.set_visibility(unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
    fill(overlay)
    overlay.slot.set_padding(PAD(0,0,4,0))
    button.slot.set_padding(PAD(0,0,0,0))
    button.slot.set_horizontal_alignment(unreal.HorizontalAlignment.H_ALIGN_FILL)
    button.slot.set_vertical_alignment(unreal.VerticalAlignment.V_ALIGN_FILL)
    label.set_visibility(VISUAL)
    label.slot.set_horizontal_alignment(unreal.HorizontalAlignment.H_ALIGN_CENTER)
    label.slot.set_vertical_alignment(unreal.VerticalAlignment.V_ALIGN_CENTER)
    label.slot.set_padding(PAD(4,7,4,11))
    line_name="ShelfFilterUnderline"+name
    line=unreal.EditorUtilityLibrary.find_source_widget_by_name(bp,line_name)
    if line and line.get_parent()!=button:
        line.remove_from_parent()
        assert button.add_child(line)
    line=ensure(bp,unreal.Image,line_name,button)
    line.slot.set_horizontal_alignment(unreal.HorizontalAlignment.H_ALIGN_CENTER)
    line.slot.set_vertical_alignment(unreal.VerticalAlignment.V_ALIGN_BOTTOM)
    line.set_visibility(VISUAL)
    stroke=brush("FFFFFF",radius=0)
    stroke.set_editor_property("tint_color",unreal.SlateColor(color_use_rule=unreal.SlateColorStylingMode.USE_COLOR_FOREGROUND))
    line.set_brush(image_size(stroke,32,3))
    # The bracket for the active filter inherits its button's native disabled foreground.
    style=button.get_editor_property("widget_style")
    for state in ("normal_foreground","hovered_foreground","pressed_foreground"):
        style.set_editor_property(state,slate("FFFFFF",0))
    style.set_editor_property("disabled_foreground",slate("FFF5D8"))
    button.set_style(style)


def configure(bp, w):
    frame = w["PresentationPanel"]
    frame.slot.set_anchors(unreal.Anchors(unreal.Vector2D(.06,.052),unreal.Vector2D(.94,.948)))
    frame.slot.set_alignment(unreal.Vector2D(0,0))
    frame.slot.set_offsets(PAD(0,0,0,0))
    frame.slot.set_auto_size(False)
    panel(frame,WALNUT,(25,13,25,20),"897650",radius=2)
    caption(w["TextBlock_0"],36,CREAM)
    action(w["ShelfClose"],(WALNUT,"40382D","352E27",WALNUT),("675C4B",BRASS,AMBER,None),(13,6,13,6))
    caption(w["ShelfCloseLabel"],17,LIGHT_INK,align=unreal.TextJustify.CENTER)
    w["ShelfClose"].slot.set_vertical_alignment(unreal.VerticalAlignment.V_ALIGN_CENTER)
    paper_memo(bp,w)
    fill(w["ShelfList"],.61)
    w["ShelfGenres"].slot.set_padding(PAD(0,0,0,8))
    for name in ("All","Jazz","Electronic","Folk","Classical"):
        b=w["Filter"+name]
        action(b, ("312B26","493E31","4F4031","334B45"), ("5E5141",BRASS,AMBER,"798E7C"), (4,7,4,7))
        caption(w["FilterLabel"+name],17,CREAM,align=unreal.TextJustify.CENTER)
        filter_indicator(bp,w,name)
    scroll=w["ShelfScroll"]
    scroll.set_scrollbar_padding(PAD(4,0,0,0))
    scroll.set_scrollbar_thickness(unreal.Vector2D(5,5))
    for first in (1,4,7,10):
        w[f"ShelfRowHeight{first}"].set_height_override(310)
    # Browsing uses the 2nd and 4th ancestors of the original buttons.
    for i in range(1,13):
        sleeve(bp,w,i)
        ancestor=w[f"BTN_LP{i:02}"]
        for _ in range(4):
            ancestor=ancestor.get_parent()
        assert ancestor==scroll
    details(bp,w)
    assert w["DetailTitle"].get_parent().get_parent()==w["RecordDetailsPanel"]


def graph_signature(bp):
    lines = []
    for graph in WIRE.list_graphs(bp):
        for node in unreal.BlueprintGraphEditor.get_graph_editor(graph).list_all_nodes():
            for pin in node.list_all_pins():
                edges=sorted((p.get_owning_node().get_name(),str(p.get_pin_name())) for p in pin.list_connected_pins())
                lines.append((graph.get_name(),node.get_name(),node.get_class().get_name(),str(pin.get_pin_name()),str(pin.get_pin_value()),edges))
    payload=json.dumps(sorted(lines),ensure_ascii=False).encode("utf8")
    return {"pins":len(lines),"sha256":hashlib.sha256(payload).hexdigest()}


def main():
    report={"complete":False,"pass":False,"saved":[]}
    try:
        expected=Path(os.environ["PHASE8B_EXPECTED_PROJECT"]).resolve()
        assert PROJECT==expected and PROJECT.parent.name=="Phase8B" and PROJECT.parent.parent.name=="Saved"
        assetfile=PROJECT/"Content/RecordShop/UI/RecordSelection/WBP_RecordSelect.uasset"
        assert assetfile.is_file() and assetfile.stat().st_nlink==1 and assetfile.resolve().is_relative_to(PROJECT)
        unreal.InternationalizationLibrary.set_current_language("en",False)
        bp=unreal.load_asset(ASSET)
        before=graph_signature(bp)
        known=set(widget_map(bp))
        configure(bp,widget_map(bp))
        assert WIRE.compile_blueprint(bp)
        assert known <= set(widget_map(bp)) and graph_signature(bp)==before
        assert unreal.EditorAssetLibrary.save_loaded_asset(bp,False)
        report.update({"pass":True,"saved":[bp.get_path_name()],"compiled":True,"graph":before,"original_widget_names_preserved":len(known)})
    except Exception:
        report["fatal"]=traceback.format_exc()
        unreal.log_error(report["fatal"])
    finally:
        report["complete"]=True
        Path(os.environ["MVP_RESULT"]).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
    if not report["pass"]:
        raise RuntimeError(report["fatal"])


if __name__=="__main__":
    main()
