"""Apply the existing score fixture to the adaptive shelf and a twelve-record catalogue."""
import os
from pathlib import Path
import sys

import unreal


source_path = Path(unreal.Paths.project_dir()) / 'Scripts/Unreal/validate_record_expansion_runtime.py'
sys.path.insert(0, str(source_path.parent))
source = source_path.read_text(encoding='utf8')
hook = " profile=unreal.get_default_object(unreal.load_class(None,C01)).get_editor_property('CustomerProfile');original=profile.export_text();state=flow.get_editor_property('CurrentState');cat=flow.get_editor_property('RecordCatalogue')"
assert source.count(hook) == 1
source = source[:source.index(hook)+len(hook)] + '''
 yield from adaptive_shelf(world, pc, flow, dm, profile, state, cat)
''' + source[source.index('def tick(delta):')-1:]
rendered = '-nullrhi' not in unreal.SystemLibrary.get_command_line().lower()
if rendered:
    launch = ";unreal.EditorPythonScripting.set_keep_python_script_alive(True);level.editor_request_begin_play()"
    assert source.count(launch) == 1
    source = source.replace(launch, '''
unreal.SystemLibrary.execute_console_command(editor.get_editor_world(),'LevelEditor.ToggleImmersive')
unreal.EditorPythonScripting.set_keep_python_script_alive(True)
ready=time.monotonic()+.7
def start_after_layout(_):
 if time.monotonic()>=ready:
  unreal.unregister_slate_post_tick_callback(layout_handle)
  level.editor_request_begin_play()
layout_handle=unreal.register_slate_post_tick_callback(start_after_layout)''')


from record_expansion_support import PROFILES
from phase10_validation_support import CUSTOMERS as FINAL_CUSTOMERS


def configure(panel, cat, ids):
    return returned_flag(panel.call_method('ConfigureRecordCandidates', args=(cat, ids)))

def expected_rows(table):
    return json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(table))

def shown_ids(panel):
    return [str(struct_value(row, 'RecordID')) for row in panel.get_editor_property('VisibleRecords')]

def shelf_scroll(panel):
    control = panel.get_editor_property('BTN_LP01')
    for _ in range(4):
        control = control.get_parent()
    assert isinstance(control, unreal.ScrollBox)
    return control

def check_selection(panel, observer, button, rid):
    count = len(observer.get_editor_property('Selections'))
    click(panel, button)
    assert len(observer.get_editor_property('Selections')) == count
    assert str(struct_value(panel.get_editor_property('BrowsedRecord'), 'RecordID')) == rid
    click(panel, 'RecommendButton')
    assert list(map(str, observer.get_editor_property('Selections')))[count:] == [rid]
    assert not panel.is_in_viewport()
    panel.call_method('ConfirmRecommendation')
    assert len(observer.get_editor_property('Selections')) == count+1

def adaptive_shelf(world, pc, flow, dm, profile, state, cat):
    R['scope'] = 'Adaptive shelf, isolated 11-visit score route and existing-source preview cleanup'
    production_ids = list(map(str, cat.get_editor_property('DefaultCandidateRecordIDs')))
    assert len(production_ids) in (6, 12)
    if rendered:
        size = tuple(map(int, os.environ.get('MVP_PHASE1C_SIZE','1280,720').split(',')))
        assert tuple(pc.get_viewport_size()) == size
        R['viewport'] = size
    existing = create_card(world, pc)
    assert hasattr(existing, 'call_method')
    shelf_scroll(existing)
    assert isinstance(existing.get_editor_property('FilterJazz'), unreal.Button)
    assert configure(existing, cat, production_ids)
    existing.add_to_viewport(50)
    yield from frames(5)
    assert shown_ids(existing) == production_ids
    rows = expected_rows(cat.get_editor_property('Table'))
    if len(production_ids) == 6:
        check_card(existing, production_ids)
        for slot in range(7, 13):
            assert not existing.get_editor_property(f'BTN_LP{slot:02}').is_visible()
    if '-nosound' not in unreal.SystemLibrary.get_command_line().lower():
        from phase2_shelf_validation import preview_state, stopped

        click(existing, 'PreviewButton')
        sound = struct_value(existing.get_editor_property('BrowsedRecord'), 'Audio')
        preview_state(existing, sound)
        click(existing, 'FilterElectronic')
        stopped(existing)
        assert shown_ids(existing) == [row['RecordID'] for row in rows if row['Genre']=='Electronic']
        assert not flow.get_editor_property('RecommendationHistory')
        click(existing, 'FilterAll')
        assert shown_ids(existing) == production_ids
        R['filter_stopped_preview'] = True
    existing.remove_from_parent()

    fixture = len(production_ids) == 6
    if fixture:
        # Only the unsaved test table refers to the six existing recordings twice.
        extra = [dict(row, Name=f'RS{i:03}', RecordID=f'RS{i:03}', Title=f'검증 전용 · RS{i:03}')
                 for i, row in enumerate(rows, 7)]
        rows.extend(extra)
        factory = unreal.DataTableFactory()
        struct = unreal.load_asset('/Game/RecordShop/Data/Structs/ST_RecordData')
        factory.set_editor_property('struct', struct)
        table = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            'DT_AdaptiveShelfFixture', '/Game/RecordShop/Dev/RecordExpansionValidation', unreal.DataTable, factory)
        assert unreal.DataTableFunctionLibrary.fill_data_table_from_json_string(table, json.dumps(rows), struct)
        expanded = unreal.new_object(cat.get_class(), outer=flow)
        expanded.set_editor_property('Table', table)
        ids = [row['RecordID'] for row in rows]
        expanded.set_editor_property('DefaultCandidateRecordIDs', ids)
    else:
        expanded, ids = cat, production_ids
        recordings = set()
        for rid in ids:
            found, record = cat.call_method('ResolvePlayableRecord', args=(rid,))
            assert found and struct_value(record, 'Cover'), rid
            sound = struct_value(record, 'Audio')
            duration = sound.get_editor_property('duration')
            assert not sound.get_editor_property('looping') and duration >= 10, rid
            assert sound.get_path_name() not in recordings, rid
            recordings.add(sound.get_path_name())
            start, length = existing.call_method('RecordPreviewRange', args=(rid,))
            assert 0 <= start and 5 <= length <= 8 and start+length <= duration
            assert str(existing.call_method('RecordDescription', args=(rid,))).strip(), rid
    keyed_rows = {row['RecordID']: row for row in rows}
    panel = create_card(world, pc)
    assert configure(panel, expanded, ids)
    panel.add_to_viewport(50)
    yield from frames(6)
    assert shown_ids(panel) == ids and panel.get_editor_property('BTN_LP12').is_visible()
    scroll = shelf_scroll(panel)
    if '-nullrhi' not in unreal.SystemLibrary.get_command_line().lower():
        assert scroll.get_scroll_offset_of_end() > 0
        for section in ('top', 'bottom'):
            if section == 'bottom':
                scroll.scroll_to_end()
                yield from frames(6)
                assert scroll.get_scroll_offset() > 0
            path = OUT.with_name(OUT.stem+'-'+section+'.png')
            unreal.SystemLibrary.execute_console_command(world,'Shot showui filename="'+str(path)+'" -nosuffix')
            yield from frames(5)
    for genre in ('Electronic', 'Folk', 'Classical', 'Jazz'):
        click(panel, 'Filter' + genre)
        yield from frames(5)
        expected = [rid for rid in ids if keyed_rows[rid]['Genre'] == genre]
        assert shown_ids(panel) == expected, genre
        assert str(struct_value(panel.get_editor_property('BrowsedRecord'), 'RecordID')) == expected[0]
        R.setdefault('genres', {})[genre] = expected
    jazz = [rid for rid in ids if keyed_rows[rid]['Genre'] == 'Jazz']
    assert shown_ids(panel) == jazz and not panel.get_editor_property('BTN_LP12').is_visible()
    assert scroll.get_scroll_offset() < 1
    assert str(struct_value(panel.get_editor_property('BrowsedRecord'), 'RecordID')) == jazz[0]
    assert list(map(str, panel.get_editor_property('ResolvedCandidateIDs'))) == ids
    if '-nullrhi' not in unreal.SystemLibrary.get_command_line().lower():
        path = OUT.with_name(OUT.stem+'-genre.png')
        unreal.SystemLibrary.execute_console_command(world,'Shot showui filename="'+str(path)+'" -nosuffix')
        yield from frames(5)
    observer.call_method(str(record_bind.get_node_title()), args=(panel,))
    check_selection(panel, observer, 'BTN_LP01', jazz[0])
    panel = create_card(world, pc)
    assert configure(panel, expanded, ids)
    panel.add_to_viewport(50)
    yield from frames(4)
    observer.call_method(str(record_bind.get_node_title()), args=(panel,))
    check_selection(panel, observer, 'BTN_LP12', ids[11])
    assert not configure(panel, expanded, ids[:-1])
    assert not configure(panel, expanded, [*ids[:-1], ids[0]])
    assert not configure(panel, expanded, [*ids[:-1], 'RS999'])

    flow.set_editor_property('RecordCatalogue', expanded)
    assert list(map(str,flow.call_method('GetActiveCandidateRecordIDs'))) == ids
    week = unreal.load_asset('/Game/RecordShop/Data/Schedule/DA_TemporaryWeek')
    for day in week.get_editor_property('Days'):
        for visit in day.get_editor_property('Visits'):
            person = str(visit.get_editor_property('CustomerID'))
            number = visit.get_editor_property('VisitNumber')
            requested = FINAL_CUSTOMERS[person]['tags'] if person in FINAL_CUSTOMERS else PROFILES[profile_key(person, number)]
            dm.call_method('CancelDialogueSequence')
            observer.call_method('SetFixture', args=(flow, visit, [], profile))
            flow.call_method('ApplyVisitContext')
            flow.call_method('PrepareRevisitMemory')
            scores = {}
            for rid in ids:
                found, record = expanded.call_method('ResolvePlayableRecord', args=(rid,))
                assert found, rid
                tags = tuple(keyed_rows[rid][key] for key in ('Mood', 'Genre', 'Theme'))
                base = sum(a == b for a,b in zip(tags, requested, strict=True))
                flow.call_method('SetGameFlowState', args=(state,))
                flow.call_method('ResetRawScore')
                flow.call_method('HandleRecordSelected', args=(record,))
                actual_base = dm.call_method('CalculateLPScore', args=tags)
                assert actual_base == base, (person, number, rid, tags, requested, base, actual_base)
                want = expected_visit_score(base, person, number, rid)
                assert flow.get_editor_property('RawScoreAvailable')
                assert flow.get_editor_property('RawRecommendationScore') == want, (person, number, rid)
                scores[rid] = want
            assert 3 in scores.values(), (person, number)
            R['cases'].append(dict(customer=person, visit=number, scores=scores))
    assert len(R['cases']) == 11 and all(len(case['scores']) == 12 for case in R['cases'])
    assert not flow.get_editor_property('RecommendationHistory')
    R.update(complete=True, **{'pass': True}, fixture=fixture, production_records=len(production_ids),
             catalogue_ids=ids, jazz_ids=jazz, score_paths=132)
    save()


exec(compile(source, str(source_path), 'exec'))
