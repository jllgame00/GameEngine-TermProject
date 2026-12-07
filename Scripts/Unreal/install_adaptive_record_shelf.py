"""Install a catalogue-driven shelf with twelve reusable slots on the existing widget."""
import json
import os
from pathlib import Path
import sys
import traceback

import unreal


sys.path.insert(0, str(Path(unreal.Paths.project_dir()) / 'Scripts/Unreal'))
from install_phase2_record_shelf import (
    CAT, CID, INT, KC, NAME, NAMES, RT, TEXT, UC, UI, bind_button, bool_not,
    catalogue_record, join, set_cover, split_record, write,
)
from narrative_graph_helpers import *
from phase2_record_shelf_layout import add_widget, cover_box, fill, label, widget
from phase2_ui_style import AMBER, button_style
from record_preview_content import RECORD_PREVIEWS


SLOTS = range(1, 13)
ROW_STARTS = (1, 4, 7, 10)
ROW_HEIGHT = 340
GENRES = {'All': ('None', '전체'), 'Jazz': ('Jazz', '재즈'), 'Electronic': ('Electronic', '전자음악'),
          'Folk': ('Folk', '포크'), 'Classical': ('Classical', '클래식')}
UMG = '/Script/UMG.'
ARRAY = '/Script/Engine.KismetArrayLibrary.'
MAP = '/Script/Engine.BlueprintMapLibrary.'
WIDGET = UMG + 'Widget.'
READY_ACTIONS = ('PreviewButton', 'RecommendButton')


def sleeve_button(index):
    return f'BTN_LP{index:02}'


def shelf_layout(bp):
    body = widget(bp, 'ShelfBody')
    grid = widget(bp, 'SleeveGrid')
    details = widget(bp, 'RecordDetailsPanel')
    column = add_widget(bp, unreal.VerticalBox, 'ShelfList', body.get_name())
    fill(column, .61)
    genres = add_widget(bp, unreal.HorizontalBox, 'ShelfGenres', column.get_name())
    genres.slot.set_padding(unreal.Margin(2, 0, 5, 9))
    for name, (_, title) in GENRES.items():
        button = add_widget(bp, unreal.Button, 'Filter'+name, genres.get_name())
        button_style(button, secondary=True)
        button.slot.set_padding(unreal.Margin(0, 0, 4, 0))
        fill(button)
        caption = label(bp, button, 'FilterLabel'+name, title, 16)
        caption.set_auto_wrap_text(False)
        caption.set_editor_property('justification', unreal.TextJustify.CENTER)
    scroll = add_widget(bp, unreal.ScrollBox, 'ShelfScroll', column.get_name())
    fill(scroll)
    scroll.set_scrollbar_padding(unreal.Margin(3, 0, 0, 0))
    scroll.set_scrollbar_thickness(unreal.Vector2D(8, 8))
    scroll.set_scroll_when_focus_changes(unreal.ScrollWhenFocusChanges.INSTANT_SCROLL)
    scroll.set_allow_overscroll(False)
    wraps = {}
    for index in SLOTS:
        if index in ROW_STARTS:
            wrapper = add_widget(bp, unreal.SizeBox, f'ShelfRowHeight{index}', grid.get_name())
            wrapper.set_height_override(ROW_HEIGHT)
            wraps[index] = wrapper
            if index > 6:
                row = add_widget(bp, unreal.HorizontalBox, f'SleeveRow{index}', wrapper.get_name())
            wrapper.set_visibility(unreal.SlateVisibility.COLLAPSED)
        if index <= 6:
            continue
        button = add_widget(bp, unreal.Button, sleeve_button(index), row.get_name())
        button.slot.set_padding(unreal.Margin(2, 2, 5, 5))
        fill(button)
        button_style(button, secondary=True)
        content = add_widget(bp, unreal.VerticalBox, f'Sleeve{index}', button.get_name())
        content.slot.set_horizontal_alignment(unreal.HorizontalAlignment.H_ALIGN_FILL)
        content.slot.set_vertical_alignment(unreal.VerticalAlignment.V_ALIGN_FILL)
        content.set_visibility(unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
        cover_box(bp, content, f'RecordCover{index}').set_desired_size_override(unreal.Vector2D(246, 246))
        title = label(bp, content, f'SleeveTitle{index}', '', 21)
        title.set_editor_property('justification', unreal.TextJustify.CENTER)
        selected = label(bp, content, f'SleeveSelected{index}', '선택한 음반', 13, AMBER)
        selected.set_editor_property('justification', unreal.TextJustify.CENTER)
        selected.set_visibility(unreal.SlateVisibility.HIDDEN)
    # The compiler tracks every original widget GUID during AddSourceWidget.
    for index in (1, 4):
        row = widget(bp, f'SleeveRow{index}')
        row.remove_from_parent()
        assert wraps[index].add_child(row)
    grid.remove_from_parent()
    assert scroll.add_child(grid)
    details.remove_from_parent()
    assert body.add_child_to_horizontal_box(details)
    fill(details, .39)
    details.slot.set_padding(unreal.Margin(14, 0, 0, 0))


def pure(g, path, **args):
    node = call(g, path)
    for name, value in args.items():
        if hasattr(value, 'is_valid'):
            link(value, pin(node, name))
        else:
            val(pin(node, name), value)
    return node


def result(g, path, **args):
    return pin(pure(g, path, **args), 'ReturnValue', True)


def ancestor(g, child, depth):
    control = get(g, child)
    for _ in range(depth):
        control = result(g, WIDGET+'GetParent', self=control)
    return control


def contains(g, records, key):
    return result(g, ARRAY+'Array_Contains', TargetArray=records, ItemToFind=key)


def map_node(g, name, identity):
    return pure(g, MAP+'Map_Find', TargetMap=get(g, name), Key=identity)


def metadata(bp):
    g = fn(bp, 'RecordDescription')
    identity = param(g, 'RecordID', NAME)
    found = map_node(g, 'ShelfDescriptions', identity)
    ret(g, g.find_graph_entry_pin(), Description=pin(found, 'Value', True))
    layout(g)

    g = fn(bp, 'RecordPreviewRange')
    identity = param(g, 'RecordID', NAME)
    found = map_node(g, 'ShelfPreviewRanges', identity)
    parts = pure(g, '/Script/Engine.KismetMathLibrary.BreakVector2D', InVec=pin(found, 'Value', True))
    ret(g, g.find_graph_entry_pin(), StartTime=pin(parts, 'X', True), Duration=pin(parts, 'Y', True))
    layout(g)

    g = G.get_graph_editor_by_name(bp, 'TogglePreview')
    entry = g.find_graph_entry_pin()
    first, = entry.list_connected_pins()
    entry.break_pin_links()
    record = split_record(g, get(g, 'BrowsedRecord'))
    configured = result(g, MAP+'Map_Contains', TargetMap=get(g, 'ShelfPreviewRanges'),
                        Key=struct_field(record, 'RecordID'))
    link(check(g, entry, configured), first)
    layout(g)


def enabled(g, end, name, value):
    return invoke(g, end, WIDGET+'SetIsEnabled', self=get(g, name), bInIsEnabled=value)[0]


def render_slots(bp):
    g = fn(bp, 'RenderShelfSlots')
    end = g.find_graph_entry_pin()
    visible = get(g, 'VisibleRecords')
    count = array_len(g, visible)
    for index in SLOTS:
        ready = calc(g, 'GreaterEqual_IntInt', A=count, B=index)
        yes, no = branch(g, end, ready)
        if index in ROW_STARTS:
            box = ancestor(g, sleeve_button(index), 2)
            yes = visibility(g, yes, box, 'Visible')
            no = visibility(g, no, box, 'Collapsed')
        button = get(g, sleeve_button(index))
        yes = visibility(g, yes, button, 'Visible')
        # Equal column widths also apply when the last row is incomplete.
        no = visibility(g, no, button, 'Hidden')
        yes = enabled(g, yes, sleeve_button(index), 'true')
        no = enabled(g, no, sleeve_button(index), 'false')
        yes = assign(g, yes, f'CardRecord{index}', item(g, visible, index-1))
        record = split_record(g, get(g, f'CardRecord{index}'))
        yes = write(g, yes, f'SleeveTitle{index}', struct_field(record, 'Title'))
        yes = set_cover(g, yes, f'RecordCover{index}', struct_field(record, 'Cover'))
        end = join(g, yes, no)
    layout(g)


def browse(bp):
    g = fn(bp, 'BrowseRecord')
    index = param(g, 'Index', INT)
    end = check(g, g.find_graph_entry_pin(), get(g, 'CandidateSetReady'))
    end = check(g, end, bool_not(g, get(g, 'RecommendationCommitted')))
    visible = get(g, 'VisibleRecords')
    end = check(g, end, calc(g, 'Greater_IntInt', A=index, B=0))
    end = check(g, end, calc(g, 'LessEqual_IntInt', A=index, B=array_len(g, visible)))
    end = check(g, end, calc(g, 'NotEqual_IntInt', A=index, B=get(g, 'BrowsedIndex')))
    end = own(g, end, UC, 'StopPreview')
    end = assign(g, end, 'BrowsedRecord', item(g, visible, calc(g, 'Subtract_IntInt', A=index, B=1)))
    end = assign(g, end, 'BrowsedIndex', index)
    for slot in SLOTS:
        yes, no = branch(g, end, calc(g, 'EqualEqual_IntInt', A=index, B=slot))
        mark = get(g, f'SleeveSelected{slot}')
        end = join(g, visibility(g, yes, mark, 'HitTestInvisible'), visibility(g, no, mark, 'Hidden'))
    record = split_record(g, get(g, 'BrowsedRecord'))
    identity = struct_field(record, 'RecordID')
    genre = pure(g, UC+':RecordTagLabel', Tag=struct_field(record, 'Genre'))
    desc = pure(g, UC+':RecordDescription', RecordID=identity)
    end = set_cover(g, end, 'DetailCover', struct_field(record, 'Cover'))
    for name, value in (('Title', struct_field(record, 'Title')), ('Artist', struct_field(record, 'Artist')),
                        ('Genre', pin(genre, 'Label', True)), ('Description', pin(desc, 'Description', True))):
        end = write(g, end, 'Detail'+name, value)
    end = enabled(g, end, 'RecommendButton', 'true')
    enabled(g, end, 'PreviewButton', result(g, MAP+'Map_Contains', TargetMap=get(g, 'ShelfPreviewRanges'), Key=identity))
    layout(g)


def filter_records(bp):
    g = fn(bp, 'FilterShelfByGenre')
    genre = param(g, 'Genre', NAME)
    end = check(g, g.find_graph_entry_pin(), get(g, 'CandidateSetReady'))
    end = check(g, end, bool_not(g, get(g, 'RecommendationCommitted')))
    end = own(g, end, UC, 'StopPreview')
    end = assign(g, end, 'BrowsedIndex', 0)
    details = ancestor(g, 'DetailTitle', 2)
    end = visibility(g, end, details, 'Hidden')
    for name in READY_ACTIONS:
        end = enabled(g, end, name, 'false')
    end = clear(g, end, get(g, 'VisibleRecords'))
    body, record, completed = each(g, end, get(g, 'ShelfRecords'))
    tag = struct_field(split_record(g, record), 'Genre')
    all_genres = calc(g, 'EqualEqual_NameName', A=genre, B='None')
    matches = calc(g, 'EqualEqual_NameName', A=tag, B=genre)
    use = check(g, body, calc(g, 'BooleanOR', A=all_genres, B=matches))
    append(g, use, get(g, 'VisibleRecords'), record)
    end = own(g, completed, UC, 'RenderShelfSlots')
    scroll = ancestor(g, sleeve_button(1), 4)
    cast = action(g, 'Cast To Scroll Box', [scroll], unreal.ScrollBox)
    link(scroll, pin(cast, 'Object'))
    link(end, cast.find_execute_pin())
    target = next(p for p in cast.list_output_pins() if str(p.get_pin_name()).replace(' ', '').startswith('As'))
    reset = invoke(g, cast.find_then_pin(), UMG+'ScrollBox.ScrollToStart', self=target)[0]
    end = join(g, reset, pin(cast, 'CastFailed', True))
    for name, (tag, _) in GENRES.items():
        end = enabled(g, end, 'Filter'+name, calc(g, 'NotEqual_NameName', A=genre, B=tag))
    end = check(g, end, calc(g, 'Greater_IntInt', A=array_len(g, get(g, 'VisibleRecords')), B=0))
    end = visibility(g, end, details, 'Visible')
    end = own(g, end, UC, 'BrowseRecord', Index=1)
    end = check(g, end, result(g, WIDGET+'IsInViewport'))
    invoke(g, end, WIDGET+'SetKeyboardFocus', self=get(g, sleeve_button(1)))
    layout(g)


def configure(bp):
    g = fn(bp, 'ConfigureRecordCandidates')
    catalogue = param(g, 'Catalogue', CID)
    ids = param(g, 'CandidateIDs', NAMES)
    end = own(g, g.find_graph_entry_pin(), UC, 'StopPreview')
    end = assign(g, end, 'CandidateSetReady', 'false')
    end = assign(g, end, 'CandidateSetInitialized', 'true')
    end = assign(g, end, 'BrowsedIndex', 0)
    end = visibility(g, end, ancestor(g, 'DetailTitle', 2), 'Hidden')
    for name in ('ResolvedCandidateIDs', 'ShelfRecords', 'VisibleRecords'):
        end = clear(g, end, get(g, name))
    end = own(g, end, UC, 'RenderShelfSlots')
    for name in (*READY_ACTIONS, *('Filter'+key for key in GENRES)):
        end = enabled(g, end, name, 'false')
    end, no = valid(g, catalogue, end)
    ret(g, no, Ready='false')
    official = field(g, catalogue, 'DefaultCandidateRecordIDs', KC)
    count = array_len(g, ids)
    for comparison in (calc(g, 'Greater_IntInt', A=count, B=0),
                       calc(g, 'LessEqual_IntInt', A=count, B=len(SLOTS)),
                       calc(g, 'EqualEqual_IntInt', A=count, B=array_len(g, official))):
        end, no = branch(g, end, comparison)
        ret(g, no, Ready='false')
    assert 'SeenIDs' in list(map(str, g.list_local_variable_names()))
    body, identity, completed = each(g, end, ids)
    body, no = branch(g, body, contains(g, official, identity))
    ret(g, no, Ready='false')
    duplicate, body = branch(g, body, contains(g, local_get(g, 'SeenIDs'), identity))
    ret(g, duplicate, Ready='false')
    node = catalogue_record(g, catalogue, identity)
    body, no = branch(g, body, pin(node, 'Found', True))
    ret(g, no, Ready='false')
    data = pin(node, 'Record', True)
    body, no = valid(g, struct_field(split_record(g, data), 'Cover'), body)
    ret(g, no, Ready='false')
    body = append(g, body, local_get(g, 'SeenIDs'), identity)
    append(g, body, get(g, 'ShelfRecords'), data)
    end = assign(g, completed, 'RecordCatalogue', catalogue)
    end = assign(g, end, 'ResolvedCandidateIDs', ids)
    end = assign(g, end, 'CandidateSetReady', 'true')
    end = own(g, end, UC, 'FilterShelfByGenre', Genre='None')
    ret(g, end, Ready='true')
    layout(g)


def add_handlers(bp):
    g = evgraph(bp)
    init = next(n for n in g.list_all_nodes() if n.get_name() == 'K2Node_CallFunction_0')
    anchor = init.find_then_pin()
    after, = anchor.list_connected_pins()
    anchor.break_pin_links()
    for index in range(7, 13):
        anchor = bind_button(g, anchor, sleeve_button(index), 'BrowseRecord', Index=index)
    for name, (tag, _) in GENRES.items():
        anchor = bind_button(g, anchor, 'Filter'+name, 'FilterShelfByGenre', Genre=tag)
    link(anchor, after)
    layout(g)


def main():
    report = {'complete': True, 'pass': False, 'saved': []}
    try:
        unreal.InternationalizationLibrary.set_current_language('en', False)
        bp = unreal.load_asset(UI)
        assert list(map(str, unreal.load_asset(CAT).get_editor_property('DefaultCandidateRecordIDs'))) == list(RECORD_PREVIEWS)
        members = list(map(str, L.list_member_variable_names(bp, False)))
        migrate = 'ShelfRecords' not in members
        if migrate:
            shelf_layout(bp)
            vector = L.get_struct_type(unreal.Vector2D.static_struct())
            for name, kind in [
                *(('CardRecord'+str(i), RT) for i in range(7,13)),
                ('ShelfRecords', L.get_array_type(RT)), ('VisibleRecords', L.get_array_type(RT)),
                ('ShelfDescriptions', L.get_map_type(NAME, TEXT)), ('ShelfPreviewRanges', L.get_map_type(NAME, vector)),
            ]:
                assert L.add_member_variable(bp, name, kind), name
            param(fn(bp, 'FilterShelfByGenre'), 'Genre', NAME)
            fn(bp, 'RenderShelfSlots')
            assert L.compile_blueprint(bp)
            metadata(bp)
            render_slots(bp)
            browse(bp)
            filter_records(bp)
            configure(bp)
            add_handlers(bp)
        for index in ROW_STARTS:
            widget(bp, f'ShelfRowHeight{index}').set_height_override(ROW_HEIGHT)
        assert L.compile_blueprint(bp)
        defaults = unreal.get_default_object(bp.generated_class())
        if migrate:
            defaults.set_editor_property('ShelfDescriptions', {rid: unreal.Text(desc) for rid, (_,_,desc) in RECORD_PREVIEWS.items()})
            defaults.set_editor_property('ShelfPreviewRanges', {rid: unreal.Vector2D(start, seconds)
                                         for rid, (start,seconds,_) in RECORD_PREVIEWS.items()})
        for rid, (start, seconds, desc) in RECORD_PREVIEWS.items():
            actual_start, actual_seconds = defaults.call_method('RecordPreviewRange', args=(rid,))
            assert abs(actual_start-start) < .001 and abs(actual_seconds-seconds) < .001
            assert str(defaults.call_method('RecordDescription', args=(rid,))) == desc
        assert unreal.EditorAssetLibrary.save_loaded_asset(bp, False), bp.get_path_name()
        report.update(**{'pass': True}, saved=[bp.get_path_name()], slots=len(SLOTS))
    except Exception:
        report['fatal'] = traceback.format_exc()
    Path(os.environ['MVP_RESULT']).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')


if __name__ == '__main__':
    main()
