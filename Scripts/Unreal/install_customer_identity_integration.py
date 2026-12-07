"""Attach approved PR #24 adaptations and the existing customer models to Production."""
import json
import os
from pathlib import Path
import sys
import traceback

import unreal

ROOT = Path(unreal.Paths.project_dir())
sys.path.insert(0, str(ROOT / 'Scripts/Unreal'))
from customer_identity_support import BY_CLASS, DATA, TUTORIAL, additions, integrated_rows
from narrative_graph_helpers import *

SHOP = '/Game/RecordShop/'
FLOW = SHOP + 'Core/Flow/BP_GameFlowManager'
FC = FLOW + '.BP_GameFlowManager_C'
CUSTOMERS = SHOP + 'Characters/Customers/'
CC = CUSTOMERS + 'Common/BP_Customer.BP_Customer_C'
MC = '/Game/DialogueManager.DialogueManager_C'
EC = SHOP + 'Data/History/BP_RecommendationHistoryEntry.BP_RecommendationHistoryEntry_C'
KC = SHOP + 'Data/Records/BP_RecordCatalogue.BP_RecordCatalogue_C'
NAR = SHOP + 'Data/Narrative/'
TABLES = unreal.DataTableFunctionLibrary


def replace_talking(graph, old_name, new_name):
    old, = [n for n in graph.list_all_nodes()
            if n.get_class().get_name() == 'K2Node_CallFunction'
            and str(n.get_node_title()).replace(' ', '') == old_name]
    cast_pin, = pin(old, 'self').list_connected_pins()
    cast = cast_pin.get_owning_node()
    assert str(cast.get_node_title()) == 'Cast To BP_Customer01'
    previous = list(cast.find_execute_pin().list_connected_pins())
    assert previous
    actor, = pin(cast, 'Object').list_connected_pins()
    following, = old.find_then_pin().list_connected_pins()
    fallback, = pin(cast, 'CastFailed', True).list_connected_pins()
    assert (fallback.get_owning_node().get_name(), str(fallback.get_pin_name())) == (
        following.get_owning_node().get_name(), str(following.get_pin_name()))
    place = old.get_node_pos()
    graph.remove_nodes([old, cast])
    after, missing = valid(graph, actor, previous[0])
    for origin in previous[1:]:
        link(origin, pin(after.get_owning_node(), 'exec'))
    done, common = invoke(graph, after, CC + ':' + new_name, self=actor)
    common.set_node_pos(place)
    after.get_owning_node().set_node_pos(unreal.IntPoint(place.x - 310, place.y))
    link(done, following)
    link(missing, following)


def text_conversion(graph, name, input_name, value):
    node = call(graph, '/Script/Engine.KismetTextLibrary.' + name)
    link(value, pin(node, input_name))
    return pin(node, 'ReturnValue', True)


def attach_memory_title(flow):
    graph = function(flow, 'FormatVisitDialogueLine')
    text_type = L.get_basic_type_by_name('text')
    line = param(graph, 'Line', text_type)
    outputs(graph, [('DisplayLine', text_type)])
    end, missing = valid(graph, get(graph, 'DialogueManagerRef'), graph.find_graph_entry_pin())
    ret(graph, missing, DisplayLine=line)
    index = field(graph, get(graph, 'DialogueManagerRef'), 'CurrentLineIndex', MC)
    equality = call(graph, '/Script/Engine.KismetMathLibrary.EqualEqual_IntInt')
    link(index, pin(equality, 'A'))
    val(pin(equality, 'B'), 1)
    end, later = branch(graph, end, pin(equality, 'ReturnValue', True))
    ret(graph, later, DisplayLine=line)
    end, history = invoke(graph, end, FC + ':GetActiveVisitMemory')
    end, first = branch(graph, end, pin(history, 'HasPrevious', True))
    ret(graph, first, DisplayLine=line)
    entry = pin(history, 'Latest', True)
    end, no_entry = valid(graph, entry, end)
    ret(graph, no_entry, DisplayLine=line)
    catalogue = get(graph, 'RecordCatalogue')
    end, no_catalogue = valid(graph, catalogue, end)
    ret(graph, no_catalogue, DisplayLine=line)
    resolve = call(graph, KC + ':ResolveRecord')
    link(catalogue, pin(resolve, 'self'))
    link(field(graph, entry, 'RecordID', EC), pin(resolve, 'RecordID'))
    end, missing_record = branch(graph, end, pin(resolve, 'Found', True))
    ret(graph, missing_record, DisplayLine=line)
    record = pin(resolve, 'Record', True)
    split = action(graph, 'Break ST Record Data', [record])
    link(record, pin(split, 'ST_RecordData'))
    title = text_conversion(graph, 'Conv_TextToString', 'InText', struct_field(split, 'Title'))
    body = text_conversion(graph, 'Conv_TextToString', 'InText', line)
    suffix = calc(graph, 'Concat_StrStr', A='\n지난 추천 음반 〈', B=title)
    suffix = calc(graph, 'Concat_StrStr', A=suffix, B='〉')
    display = text_conversion(graph, 'Conv_StringToText', 'InString',
                              calc(graph, 'Concat_StrStr', A=body, B=suffix))
    ret(graph, end, DisplayLine=display)
    layout(graph)
    assert L.compile_blueprint(flow)

    graph = evgraph(flow)
    update, = [n for n in graph.list_all_nodes() if str(n.get_node_title()) == 'UpdateDialogue']
    line_input = pin(update, 'LineText')
    raw, = line_input.list_connected_pins()
    previous, = update.find_execute_pin().list_connected_pins()
    formatter = call(graph, FC + ':FormatVisitDialogueLine')
    link(raw, pin(formatter, 'Line'))
    line_input.break_pin_links()
    link(pin(formatter, 'DisplayLine', True), line_input)
    splice(previous, formatter)
    pos = update.get_node_pos()
    formatter.set_node_pos(unreal.IntPoint(pos.x - 330, pos.y + 190))


def exported(table):
    return json.loads(TABLES.export_data_table_to_json_string(table))


def rewrite_table(table, rows):
    assert TABLES.fill_data_table_from_json_string(
        table, json.dumps(rows, ensure_ascii=False), unreal.load_asset('/Game/DialogueData'))
    return exported(table)


def text_literal(key, value):
    return 'NSLOCTEXT("CustomerIdentityIntegration", ' + json.dumps(key) + ', ' + json.dumps(value, ensure_ascii=False) + ')'


def update_visits():
    draft = unreal.load_asset(SHOP + 'Dev/PR24DialogueDraft/CustomerDialogue')
    draft_by_key = {r['Name']: r for r in exported(draft)}
    assert len(draft_by_key) == 110
    week = unreal.load_asset(SHOP + 'Data/Schedule/DA_TemporaryWeek')
    staged, table_changes = [], {}
    for day in week.get_editor_property('Days'):
        for visit in day.get_editor_property('Visits'):
            customer = str(visit.get_editor_property('CustomerID'))
            number = visit.get_editor_property('VisitNumber')
            if customer in BY_CLASS:
                model = BY_CLASS[customer]
                cls_name = model.removeprefix('BP_')
                selected = cls(CUSTOMERS + f'{cls_name}/Blueprints/{model}')
                assert selected
                visit.set_editor_property('CustomerClass', selected)
                staged.append(visit)
            extra = additions(customer, number)
            if not extra:
                continue
            definition = visit.get_editor_property('Narrative')
            ordered = list(map(str, definition.get_editor_property('OrderedRows')))
            table = definition.get_editor_property('SourceTable')
            old, new = table_changes.setdefault(table, (exported(table), []))
            assert not set(extra) & {row['Name'] for row in old}, 'Integration already present'
            for key, item in extra.items():
                source = draft_by_key[item['source']]
                assert source['Day'] == number or (customer == 'C' and number == 2 and source['Day'] == 3)
                anchor, = [row for row in old if row['Name'] == item['before']]
                new.append({**anchor, 'Name': key, 'DialogueID': key,
                            'Text': text_literal(key, item['text']), 'IsEndNode': False})
            updated = integrated_rows(ordered, customer, number)
            assert len(updated) == len(ordered) + len(extra)
            definition.set_editor_property('OrderedRows', updated)
            staged.append(definition)
    for table, (old, new) in table_changes.items():
        actual = rewrite_table(table, old + new)
        assert actual == old + new, table.get_path_name()
        staged.append(table)
    return staged


def update_tutorial():
    tutorial = unreal.load_asset(NAR + 'DA_TutorialNarrative')
    table = tutorial.get_editor_property('SourceTable')
    rows = exported(table)
    for key, text in TUTORIAL['rows'].items():
        row, = [row for row in rows if row['Name'] == key]
        row['Text'] = text_literal(key, text)
    assert rewrite_table(table, rows) == rows
    tutorial.set_editor_property('CandidateRecordIDs', TUTORIAL['candidates'])
    for name, value in zip(('TargetMoodOverride', 'TargetGenreOverride', 'TargetThemeOverride'), TUTORIAL['profile']):
        tutorial.set_editor_property(name, value)
    return [tutorial, table]


result = {'complete': False, 'pass': False, 'saved': []}
try:
    unreal.InternationalizationLibrary.set_current_language('en', False)
    flow = unreal.load_asset(FLOW)
    replace_talking(evgraph(flow), 'StartTalking', 'StartCustomerTalking')
    replace_talking(G.get_graph_editor_by_name(flow, 'CloseDialogue'), 'StopTalking', 'StopCustomerTalking')
    attach_memory_title(flow)
    assert L.compile_blueprint(flow)
    staged = [flow, *update_visits(), *update_tutorial()]
    for asset in staged:
        assert unreal.EditorAssetLibrary.save_loaded_asset(asset, False), asset.get_path_name()
        result['saved'].append(asset.get_path_name())
    result['pass'] = True
except Exception:
    result['fatal'] = traceback.format_exc()
result['complete'] = True
Path(os.environ['MVP_RESULT']).write_text(json.dumps(result, indent=2), encoding='utf8')
