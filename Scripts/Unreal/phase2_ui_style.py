"""Shared warm paper, walnut, and amber styles for Phase 2 UMG authoring."""

import unreal


DARK = (0.022, 0.015, 0.011)
CARD = (0.048, 0.029, 0.019)
PAPER = (0.96, 0.89, 0.75)
MUTED = (0.73, 0.62, 0.49)
AMBER = (0.99, 0.69, 0.35)
LINE = (0.19, 0.115, 0.068)
FONT = "/Game/RecordShop/UI/Fonts/NanumGothic_Font"


def color(rgb, opacity=1):
    return unreal.LinearColor(*rgb, opacity)


def text_style(widget, size, ink=PAPER, wrap=True, typeface="Default"):
    font = unreal.SlateFontInfo(
        font_object=unreal.load_asset(FONT), typeface_font_name=typeface, size=size,
    )
    tint = unreal.SlateColor(specified_color=color(ink))
    if isinstance(widget, unreal.RichTextBlock):
        widget.set_default_font(font)
        widget.set_default_color_and_opacity(tint)
    else:
        assert isinstance(widget, unreal.TextBlock), widget.get_name()
        widget.set_font(font)
        widget.set_color_and_opacity(tint)
    widget.set_auto_wrap_text(wrap)


def button_style(button, secondary=False):
    backgrounds = (
        (CARD, (0.135, 0.079, 0.043), (0.21, 0.13, 0.065), DARK)
        if secondary else
        ((0.21, 0.12, 0.056), (0.34, 0.205, 0.10), (0.41, 0.255, 0.128), DARK)
    )
    style = button.get_editor_property("widget_style")
    for state, ink in zip(("normal", "hovered", "pressed", "disabled"), backgrounds):
        brush = style.get_editor_property(state)
        brush.set_editor_property("tint_color", unreal.SlateColor(specified_color=color(ink)))
        style.set_editor_property(state, brush)
    style.set_editor_property("normal_padding", unreal.Margin(12, 8, 12, 8))
    style.set_editor_property("pressed_padding", unreal.Margin(12, 9, 12, 7))
    button.set_style(style)
    button.set_background_color(color((1, 1, 1)))


def card_style(panel, ink=CARD, opacity=0.97):
    brush = unreal.SlateBrush()
    brush.set_editor_property("draw_as", unreal.SlateBrushDrawType.ROUNDED_BOX)
    brush.set_editor_property("tint_color", unreal.SlateColor(specified_color=color((1, 1, 1))))
    outline = unreal.SlateBrushOutlineSettings()
    outline.set_editor_property("rounding_type", unreal.SlateBrushRoundingType.FIXED_RADIUS)
    outline.set_editor_property("corner_radii", unreal.Vector4(4, 4, 4, 4))
    outline.set_editor_property("color", unreal.SlateColor(specified_color=color(LINE)))
    outline.set_editor_property("width", 1.0)
    brush.set_editor_property("outline_settings", outline)
    panel.set_brush(brush)
    panel.set_brush_color(color(ink, opacity))


def bottom_card(panel, left, right, bottom=0.95):
    slot = panel.slot
    assert isinstance(slot, unreal.CanvasPanelSlot), panel.get_name()
    slot.set_anchors(unreal.Anchors(
        unreal.Vector2D(left, bottom), unreal.Vector2D(right, bottom),
    ))
    slot.set_alignment(unreal.Vector2D(0, 1))
    slot.set_offsets(unreal.Margin(0, 0, 0, 0))
    slot.set_auto_size(True)
    card_style(panel)


def widget_map(bp):
    tree = next(tree for tree in unreal.ObjectIterator(unreal.WidgetTree) if tree.get_outer() == bp)
    return {
        widget.get_name(): widget
        for widget in unreal.ObjectIterator(unreal.Widget)
        if widget.get_outer() == tree
    }
