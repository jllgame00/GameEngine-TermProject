"""Apply Phase 3 copy to the Production visit assets and dialogue tables."""
import json
import os
from pathlib import Path
import sys
import traceback

import unreal

sys.path.insert(0, str(Path(unreal.Paths.project_dir()) / 'Scripts/Unreal'))
from narrative_validation_support import digest, text_literal
from phase3_narrative_support import DATA, RESULT_FIELDS, VISITS


SHOP = '/Game/RecordShop/'
FLOW = SHOP + 'Core/Flow/BP_GameFlowManager'
TABLES = unreal.DataTableFunctionLibrary
TEXT_ROUTES = ('OrderedRows', 'BestIntroRows', 'GoodIntroRows', 'PoorIntroRows',
               'AllPositiveOutroRows', 'OtherMemoryOutroRows')
REVISITS = {'A2', 'A3', 'B2', 'B3', 'C2', 'D2'}


def export_rows(table):
    return json.loads(TABLES.export_data_table_to_json_string(table))


def check_source_material():
    rows = export_rows(unreal.load_asset(SHOP + 'Dev/PR24DialogueDraft/CustomerDialogue'))
    assert len(rows) == 110 and digest(rows) == 'e556b9efe1f29008fa15151afc4868191c10a32101a064fe43f438d4cd639372'
    assert digest(export_rows(unreal.load_asset('/Game/DT_Customers'))) == '726dd8a23c9cad45d4fc0ebd8ac9d4e446a0d95ff41dd203cb088064a386c314'
    a1 = export_rows(unreal.load_asset('/Game/CustomerDialogue'))
    assert len(a1) == 5 and digest(a1) == '7bfa933b1b612309e476b6ceaaa155ec1fc36a9419c98debbc715534e7f5a363'
    draft = {row['Name']: row for row in rows}
    for destination, row_ids in DATA['draft_adaptations'].items():
        slot, grade = destination.split('/')
        assert VISITS[slot]['feedback'][grade], destination
        for row_id in row_ids:
            original = draft[row_id]
            assert text_literal(original['Speaker']) == {'A': 'Boss', 'B': 'Man', 'C': 'Woman'}[slot[0]]
            assert original['Mood'] == ('Result_Bad' if grade == 'POOR' else 'Result_Good'), destination
    return {'draft_dialogue': len(rows), 'draft_profiles': 3, 'approved_a1': len(a1)}


def stage_rows(tables, definition, changes):
    active_keys = {str(row) for name in TEXT_ROUTES for row in definition.get_editor_property(name)}
    assert changes.keys() <= active_keys, (definition.get_name(), changes.keys() - active_keys)
    table = definition.get_editor_property('SourceTable')
    path = table.get_path_name()
    if path not in tables:
        tables[path] = (table, export_rows(table), {})
    _, rows, all_changes = tables[path]
    assert changes.keys() <= {row['Name'] for row in rows} and not changes.keys() & all_changes.keys()
    all_changes.update(changes)


def apply_content(result):
    result['preserved'] = check_source_material()
    widget = unreal.load_asset(SHOP + 'UI/Result/WBP_Result_IntegrationFallback')
    assert 'VisitResultFeedback' in {graph.get_name() for graph in unreal.BlueprintEditorLibrary.list_graphs(widget)}

    flow = unreal.get_default_object(unreal.load_asset(FLOW).generated_class())
    schedule = flow.get_editor_property('WeekSchedule')
    definitions = {}
    for day in schedule.get_editor_property('Days'):
        for visit in day.get_editor_property('Visits'):
            key = f'{visit.get_editor_property("CustomerID")}{visit.get_editor_property("VisitNumber")}'
            assert key not in definitions
            definitions[key] = visit.get_editor_property('Narrative')
    assert len(definitions) == 16 and definitions.keys() - VISITS.keys() == {'A1', 'I1', 'J1'}
    assert {key for key, definition in definitions.items() if definition.get_editor_property('MemoryVisitNumbers')} == REVISITS
    assert list(map(str, definitions['A1'].get_editor_property('OrderedRows'))) == [f'C01_Quiet_0{i}' for i in range(1, 6)]
    c2 = list(map(str, definitions['C2'].get_editor_property('OrderedRows')))
    assert c2[-2:] == ['C2_PR24_NewRow_99', 'C2_Current_04']

    tables = {}
    stage_rows(tables, flow.get_editor_property('TutorialNarrative'), DATA['tutorial_rows'])
    for key, visit in VISITS.items():
        assert visit['feedback'].keys() == RESULT_FIELDS.keys() and len(set(visit['feedback'].values())) == 3, key
        definition = definitions[key]
        assert not str(definition.get_editor_property('ExitText')), key
        if 'rows' in visit:
            stage_rows(tables, definition, visit['rows'])

    changed = []
    for key, visit in VISITS.items():
        definition = definitions[key]
        for grade, name in RESULT_FIELDS.items():
            copy = visit['feedback'][grade]
            if str(definition.get_editor_property(name)) != copy:
                definition.set_editor_property(name, copy)
                changed.append(definition)
            assert str(definition.get_editor_property(name)) == copy, (key, name)

    row_struct = unreal.load_asset('/Game/DialogueData')
    for table, old_rows, changes in tables.values():
        updated = []
        for row in old_rows:
            key = row['Name']
            if key in changes and text_literal(row['Text']) != changes[key]:
                literal = f'NSLOCTEXT("Phase3Narrative", {json.dumps(key)}, {json.dumps(changes[key], ensure_ascii=False)})'
                row = {**row, 'Text': literal}
            updated.append(row)
        if updated != old_rows:
            assert TABLES.fill_data_table_from_json_string(table, json.dumps(updated, ensure_ascii=False), row_struct)
            assert export_rows(table) == updated, table.get_path_name()
            changed.append(table)

    for asset in dict.fromkeys(changed):
        assert unreal.EditorAssetLibrary.save_loaded_asset(asset, False), asset.get_path_name()
        result['saved'].append(asset.get_path_name())
    assert check_source_material() == result['preserved']
    result.update(visit_reactions={key: visit['feedback'] for key, visit in VISITS.items()},
                  updated_rows={table.get_path_name(): list(changes) for table, _, changes in tables.values()},
                  draft_adaptations=DATA['draft_adaptations'], memory_visits=sorted(REVISITS))


result = {'complete': False, 'pass': False, 'saved': []}
try:
    unreal.InternationalizationLibrary.set_current_language('en', False)
    apply_content(result)
    result['pass'] = True
except Exception:
    result['fatal'] = traceback.format_exc()
result['complete'] = True
Path(os.environ['MVP_RESULT']).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
