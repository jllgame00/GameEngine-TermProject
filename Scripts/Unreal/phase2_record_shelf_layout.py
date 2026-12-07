"""Responsive two-column shelf with album sleeves as the primary controls."""
import unreal

from install_listening_presentation import add_widget, widget
from phase2_ui_style import AMBER, CARD, DARK, MUTED, PAPER, button_style, color, text_style


VISIBLE = unreal.SlateVisibility.HIT_TEST_INVISIBLE
PAD = unreal.Margin


def label(bp, parent, name, value, size, ink=PAPER):
    w = add_widget(bp, unreal.RichTextBlock, name, parent.get_name())
    w.set_text(value)
    text_style(w, size, ink)
    w.set_visibility(VISIBLE)
    return w


def fill(widget, weight=1):
    widget.slot.set_size(unreal.SlateChildSize(weight, unreal.SlateSizeRule.FILL))


def cover_box(bp, parent, name, existing=None):
    scale = add_widget(bp, unreal.ScaleBox, name+'Scale', parent.get_name())
    scale.set_stretch(unreal.Stretch.SCALE_TO_FIT)
    scale.slot.set_padding(PAD(0, 0, 0, 4))
    fill(scale)
    image = existing or add_widget(bp, unreal.Image, name, scale.get_name())
    if existing:
        image.remove_from_parent()
        assert scale.add_child(image)
    texture = unreal.load_asset('/Game/RecordShop/Art/Records/Covers/T_RS004_Cover')
    image.set_brush(unreal.WidgetLibrary.make_brush_from_texture(texture, 160, 160))
    image.set_brush_from_texture(None, False)
    image.set_visibility(VISIBLE)
    return image


def action_button(bp, box, name, caption):
    control = add_widget(bp, unreal.Button, name, box.get_name())
    button_style(control, secondary=name!='RecommendButton')
    fill(control)
    control.slot.set_padding(PAD(4, 0, 4, 0))
    text = label(bp, control, name+'Label', caption, 19)
    text.set_editor_property('justification', unreal.TextJustify.CENTER)
    return control


def polish_shelf_layout(bp):
    for i in range(1,7):
        button = widget(bp, f'BTN_LP0{i}')
        slot = button.get_content().slot
        slot.set_horizontal_alignment(unreal.HorizontalAlignment.H_ALIGN_FILL)
        slot.set_vertical_alignment(unreal.VerticalAlignment.V_ALIGN_FILL)
        widget(bp, f'RecordCover{i}').set_desired_size_override(unreal.Vector2D(246,246))
        text_style(widget(bp, f'SleeveTitle{i}'), 21)
    for name in ('ShelfClose','PreviewButton','RecommendButton'):
        text_style(widget(bp, name+'Label'),19,wrap=False)


def layout_shelf(bp):
    panel = widget(bp, 'PresentationPanel')
    slot = panel.slot
    slot.set_anchors(unreal.Anchors(unreal.Vector2D(.064, .064), unreal.Vector2D(.936, .936)))
    slot.set_alignment(unreal.Vector2D(0, 0))
    slot.set_offsets(PAD(0, 0, 0, 0))
    slot.set_auto_size(False)
    panel.set_padding(PAD(23, 16, 23, 16))
    panel.set_brush_color(color(CARD, .98))
    content = widget(bp, 'PresentationContent')
    heading = widget(bp, 'TextBlock_0')
    heading_row = add_widget(bp, unreal.HorizontalBox, 'ShelfHeader', content.get_name())
    heading.remove_from_parent()
    assert heading_row.add_child_to_horizontal_box(heading)
    heading.set_text('LP 진열장')
    text_style(heading, 34)
    fill(heading)
    close = action_button(bp, heading_row, 'ShelfClose', '닫기  ·  Esc')
    close.slot.set_size(unreal.SlateChildSize(1, unreal.SlateSizeRule.AUTOMATIC))
    quote = label(bp, content, 'ShelfQuote', '', 20, AMBER)
    quote.slot.set_padding(PAD(2, 4, 2, 12))
    body = add_widget(bp, unreal.HorizontalBox, 'ShelfBody', content.get_name())
    fill(body)
    grid = add_widget(bp, unreal.VerticalBox, 'SleeveGrid', body.get_name())
    fill(grid, .61)
    details_card = add_widget(bp, unreal.Border, 'RecordDetailsPanel', body.get_name())
    fill(details_card, .39)
    details_card.slot.set_padding(PAD(14, 0, 0, 0))
    details_card.set_padding(PAD(16, 12, 16, 12))
    details_card.set_brush_color(color(DARK))
    details = add_widget(bp, unreal.VerticalBox, 'RecordDetails', details_card.get_name())
    # Detached source widgets still have GUIDs in this WidgetBlueprint. Keep the
    # original containers attached through all structural Editor mutations.
    original_cards = add_widget(bp, unreal.VerticalBox, 'OriginalCardContainers', content.get_name())
    original_cards.set_visibility(unreal.SlateVisibility.COLLAPSED)
    for i in range(1, 7):
        if i in (1, 4):
            row = add_widget(bp, unreal.HorizontalBox, f'SleeveRow{i}', grid.get_name())
            fill(row)
        if i <= 3:
            button = widget(bp, f'BTN_LP0{i}')
            existing_cover = widget(bp, f'RecordCover{i}')
            old_content = button.get_content()
            old_content.remove_from_parent()
            assert original_cards.add_child_to_vertical_box(old_content)
            button.remove_from_parent()
            assert row.add_child_to_horizontal_box(button)
        else:
            button = add_widget(bp, unreal.Button, f'BTN_LP0{i}', row.get_name())
            existing_cover = None
        fill(button)
        button.slot.set_padding(PAD(2, 2, 5, 5))
        button_style(button, secondary=True)
        content_box = add_widget(bp, unreal.VerticalBox, f'Sleeve{i}', button.get_name())
        content_box.set_visibility(unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
        cover_box(bp, content_box, f'RecordCover{i}', existing_cover)
        title = label(bp, content_box, f'SleeveTitle{i}', '', 17)
        title.set_editor_property('justification', unreal.TextJustify.CENTER)
        mark = label(bp, content_box, f'SleeveSelected{i}', '선택한 음반', 13, AMBER)
        mark.set_editor_property('justification', unreal.TextJustify.CENTER)
        mark.set_visibility(unreal.SlateVisibility.HIDDEN)
    cover_box(bp, details, 'DetailCover')
    label(bp, details, 'DetailTitle', '', 29, PAPER)
    label(bp, details, 'DetailArtist', '', 18, MUTED)
    genre = label(bp, details, 'DetailGenre', '', 16, AMBER)
    genre.slot.set_padding(PAD(0, 4, 0, 1))
    description = label(bp, details, 'DetailDescription', '', 18)
    description.slot.set_padding(PAD(0, 3, 0, 10))
    actions = add_widget(bp, unreal.HorizontalBox, 'RecordActions', details.get_name())
    action_button(bp, actions, 'PreviewButton', '미리 듣기')
    action_button(bp, actions, 'RecommendButton', '이 음반 추천하기')
    polish_shelf_layout(bp)
