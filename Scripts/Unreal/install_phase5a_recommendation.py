"""Install deterministic, selection-aware Result copy and grounded memory rows."""
import json
import os
from pathlib import Path
import sys
import traceback

import unreal

sys.path.insert(0, str(Path(unreal.Paths.project_dir()) / 'Scripts/Unreal'))
from narrative_graph_helpers import L, G, action, branch, calc, call, field, fn, get, inputs
from narrative_graph_helpers import layout, link, outputs, pin, ret, struct_field, valid, val, byname, invoke
from narrative_validation_support import struct_value, text_literal
from phase5a_reaction_content import AFTER_POOR_MEMORY, CATALOGUE, MEMORY_LINES, VISITS, reaction_body


SHOP = '/Game/RecordShop/'
FLOW = SHOP + 'Core/Flow/BP_GameFlowManager'
UI = SHOP + 'UI/Result/WBP_Result_IntegrationFallback'
TABLE = SHOP + 'Interaction/Actors/BP_Turntable'
NARRATIVE = SHOP + 'Data/Narrative/BP_VisitNarrativeDefinition'
SELECTION = SHOP + 'UI/RecordSelection/WBP_RecordSelect'
TABLES = unreal.DataTableFunctionLibrary


def generated(path):
    return path + '.' + path.rsplit('/', 1)[1] + '_C'


def export_rows(table):
    return json.loads(TABLES.export_data_table_to_json_string(table))


def prepare_content(flow):
    table = flow.get_editor_property('RecordCatalogue').get_editor_property('Table')
    records = {r['RecordID']: r for r in export_rows(table)}
    shelf = unreal.get_default_object(unreal.load_asset(SELECTION).generated_class())
    assert records.keys() == CATALOGUE.keys()
    traits = ('Mood', 'Genre', 'Theme')
    for rid, (title, artist, genre, mood, theme, energy, description) in CATALOGUE.items():
        row = records[rid]
        assert (text_literal(row['Title']), text_literal(row['Artist']), row['Genre'], row['Mood'],
                row['Theme'], row['Energy']) == (title, artist, genre, mood, theme, energy), (rid, row)
        assert str(shelf.call_method('RecordDescription', args=(rid,))) == description, rid

    copy_table, memory_tables, matrix = {}, {}, {}
    for day in flow.get_editor_property('WeekSchedule').get_editor_property('Days'):
        for visit in day.get_editor_property('Visits'):
            slot = str(visit.get_editor_property('CustomerID')) + str(visit.get_editor_property('VisitNumber'))
            narrative = visit.get_editor_property('Narrative')
            sequence = str(narrative.get_editor_property('SequenceID'))
            source_table = narrative.get_editor_property('SourceTable')
            rows = export_rows(source_table)
            active = {str(key) for route in ('BestIntroRows', 'GoodIntroRows', 'PoorIntroRows')
                      for key in narrative.get_editor_property(route)}
            assert active & MEMORY_LINES.keys() <= {row['Name'] for row in rows}
            if active & MEMORY_LINES.keys():
                memory_tables[source_table.get_path_name()] = (source_table, rows)
            profile = unreal.get_default_object(visit.get_editor_property('CustomerClass')).get_editor_property('CustomerProfile')
            requested = [str(narrative.get_editor_property('Target' + trait + 'Override')) for trait in traits]
            requested = [value if value != 'None' else str(struct_value(profile, prop))
                         for value, prop in zip(requested, ('Mood', 'MusicPreference', 'Personality'), strict=True)]
            matrix[slot] = {}
            for rid, record in records.items():
                base = sum(record[trait] == value for trait, value in zip(traits, requested, strict=True))
                score = flow.call_method('ResolveVisitRecommendationScore', args=(base, visit, rid))
                grade = str(flow.call_method('ClassifyRecommendationScore', args=(score,)))
                body = reaction_body(slot, rid, grade, str(narrative.get_editor_property('ExitText')))
                key = f'{sequence}|{rid}|{grade}'
                assert key not in copy_table and body
                matrix[slot][rid] = dict(score=score, grade=grade, key=key, text=body)
                copy_table[key] = body
                if grade == 'BEST' and slot in AFTER_POOR_MEMORY:
                    copy_table[key + '|POOR'] = reaction_body(slot, rid, grade, previous_grade='POOR')
    assert matrix.keys() == VISITS.keys() and len(copy_table) == 192 + len(AFTER_POOR_MEMORY)
    assert {row['Name'] for _, rows in memory_tables.values() for row in rows} >= MEMORY_LINES.keys()
    return copy_table, memory_tables, matrix


def install_widget(widget, copy_table):
    string = L.get_basic_type_by_name('string')
    name = L.get_basic_type_by_name('name')
    if 'RecordAwareReactions' not in list(map(str, L.list_member_variable_names(widget, False))):
        assert L.add_member_variable(widget, 'RecordAwareReactions', L.get_map_type(string, string))
    graph = fn(widget, 'RecordAwareReaction')
    args = inputs(graph, [('Fallback', string), ('Heading', string), ('Grade', name)])
    outputs(graph, [('Text', string)])
    graph.set_is_pure_function(True)

    def guarded(reference, end):
        yes, missing = valid(graph, reference, end)
        ret(graph, missing, Text=args['Fallback'])
        return yes

    end, actor = invoke(graph, graph.find_graph_entry_pin(), '/Script/Engine.GameplayStatics.GetActorOfClass',
                        ActorClass=generated(FLOW))
    flow = pin(actor, 'ReturnValue', True)
    end = guarded(flow, end)
    active = call(graph, generated(FLOW) + ':GetActiveNarrativeDefinition')
    link(flow, pin(active, 'self'))
    definition = pin(active, 'Narrative', True)
    end = guarded(definition, end)
    turntable = field(graph, flow, 'TurntableRef', generated(FLOW))
    end = guarded(turntable, end)
    end, empty = branch(graph, end, field(graph, turntable, 'HasRecord', generated(TABLE)))
    ret(graph, empty, Text=args['Fallback'])

    record = field(graph, turntable, 'CurrentRecord', generated(TABLE))
    split = action(graph, 'Break ST Record Data', [record])
    link(record, pin(split, 'ST_RecordData'))
    key = calc(graph, 'Conv_NameToString', InName=field(graph, definition, 'SequenceID', generated(NARRATIVE)))
    for value in (struct_field(split, 'RecordID'), args['Grade']):
        key = calc(graph, 'Concat_StrStr', A=key, B='|')
        key = calc(graph, 'Concat_StrStr', A=key, B=calc(graph, 'Conv_NameToString', InName=value))
    lookup = call(graph, '/Script/Engine.BlueprintMapLibrary.Map_Find')
    link(get(graph, 'RecordAwareReactions'), pin(lookup, 'TargetMap'))
    link(key, pin(lookup, 'Key'))
    end, unknown = branch(graph, end, pin(lookup, 'ReturnValue', True))
    ret(graph, unknown, Text=args['Fallback'])
    heading = calc(graph, 'Concat_StrStr', A=args['Heading'], B='\n')
    base = calc(graph, 'Concat_StrStr', A=heading, B=pin(lookup, 'Value', True))
    alternative = call(graph, '/Script/Engine.BlueprintMapLibrary.Map_Find')
    link(get(graph, 'RecordAwareReactions'), pin(alternative, 'TargetMap'))
    link(calc(graph, 'Concat_StrStr', A=key, B='|POOR'), pin(alternative, 'Key'))
    history_candidate, normal = branch(graph, end, pin(alternative, 'ReturnValue', True))
    ret(graph, normal, Text=base)
    history_candidate, memory = invoke(graph, history_candidate, generated(FLOW) + ':GetActiveVisitMemory', self=flow)
    previous, first = branch(graph, history_candidate, pin(memory, 'HasPrevious', True))
    ret(graph, first, Text=base)
    history_class = generated(SHOP + 'Data/History/BP_RecommendationHistoryEntry')
    grade = field(graph, pin(memory, 'Latest', True), 'RecommendationResult', history_class)
    personalize, keep = branch(graph, previous, calc(graph, 'EqualEqual_NameName', A=grade, B='POOR'))
    ret(graph, keep, Text=base)
    ret(graph, personalize, Text=calc(graph, 'Concat_StrStr', A=heading, B=pin(alternative, 'Value', True)))
    layout(graph)
    assert L.compile_blueprint(widget)

    graph = G.get_graph_editor_by_name(widget, 'SetRawScoreDisplay')
    for grade, node_name, input_name in (('BEST', 'K2Node_CallFunction_5', 'A'),
                                         ('GOOD', 'K2Node_CallFunction_4', 'A'),
                                         ('POOR', 'K2Node_CallFunction_4', 'B')):
        leaf = pin(byname(graph, node_name), input_name)
        previous, = leaf.list_connected_pins()
        previous_node = previous.get_owning_node()
        previous_title = str(previous_node.get_node_title()).replace(' ', '')
        if previous_title == 'RecordAwareReaction':
            continue
        assert previous_title == 'VisitResultFeedback', previous_title
        heading = pin(previous_node, 'Heading').get_pin_value()
        new = call(graph, generated(UI) + ':RecordAwareReaction')
        link(previous, pin(new, 'Fallback'))
        val(pin(new, 'Grade'), grade)
        val(pin(new, 'Heading'), heading)
        pos = previous_node.get_node_pos()
        new.set_node_pos(unreal.IntPoint(pos.x + 240, pos.y))
        leaf.break_pin_links()
        link(pin(new, 'Text', True), leaf)
    assert L.compile_blueprint(widget)
    defaults = unreal.get_default_object(widget.generated_class())
    defaults.set_editor_property('RecordAwareReactions', copy_table)
    assert dict(defaults.get_editor_property('RecordAwareReactions')) == copy_table


def install_memories(tables):
    row_struct = unreal.load_asset('/Game/DialogueData')
    for table, rows in tables.values():
        updated = []
        for row in rows:
            key = row['Name']
            copy = MEMORY_LINES.get(key)
            if copy and text_literal(row['Text']) != copy:
                literal = 'NSLOCTEXT("RecordShopMemory", ' + json.dumps(key) + ', ' + json.dumps(copy, ensure_ascii=False) + ')'
                row = dict(row, Text=literal)
            updated.append(row)
        if updated != rows:
            assert TABLES.fill_data_table_from_json_string(table, json.dumps(updated, ensure_ascii=False), row_struct)
            assert export_rows(table) == updated


def main(result):
    unreal.InternationalizationLibrary.set_current_language('en', False)
    flow = unreal.get_default_object(unreal.load_asset(FLOW).generated_class())
    widget = unreal.load_asset(UI)
    copy_table, tables, result['matrix'] = prepare_content(flow)
    install_widget(widget, copy_table)
    install_memories(tables)
    turntable = unreal.load_asset(TABLE)
    graph = G.get_graph_editor_by_name(turntable, 'SetPhysicalStep')
    hints = [node.find_input_pin('Hint') for node in graph.list_all_nodes()]
    hints = [hint for hint in hints if hint.is_valid()]
    result['prior_step_hints'] = [hint.get_pin_value() for hint in hints]
    rpm_hints = [hint for hint in hints if '33 · 45 · 78' in hint.get_pin_value()]
    assert len(rpm_hints) <= 1, result['prior_step_hints']
    if rpm_hints:
        val(rpm_hints[0], '속도 노브를 좌우로 끄세요.  Esc 닫기')
        assert L.compile_blueprint(turntable)
    result['rpm_hint_shortened'] = bool(rpm_hints)
    for asset in [widget] + ([turntable] if rpm_hints else []) + [table for table, _ in tables.values()]:
        assert unreal.EditorAssetLibrary.save_loaded_asset(asset, False), asset.get_path_name()
        result['saved'].append(asset.get_path_name())


result = {'complete': False, 'pass': False, 'saved': []}
try:
    main(result)
    result['pass'] = True
except Exception:
    result['fatal'] = traceback.format_exc()
result['complete'] = True
Path(os.environ['MVP_RESULT']).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
