"""Read-only Production schedule, draft preservation and full catalogue recommendation gate."""
import json
import os
from pathlib import Path
import re
import sys
import traceback

import unreal

sys.path.insert(0, str(Path(unreal.Paths.project_dir()) / 'Scripts/Unreal'))
from customer_identity_support import BY_CLASS, TUTORIAL, additions, score_for_tags
from customer_b_validation_support import expected_result, expected_score
from narrative_validation_support import canonical_record, digest, official_record_ids, struct_value, text_literal
from record_expansion_support import candidates
from phase3_recommendation import expected_visit_score

SHOP = '/Game/RecordShop/'
FLOW = SHOP + 'Core/Flow/BP_GameFlowManager'
MANAGER = '/Game/DialogueManager'
SCHEDULE = SHOP + 'Data/Schedule/'
TABLES = unreal.DataTableFunctionLibrary
WEEK = [['A1', 'E1'], ['B1', 'C1'], ['A2', 'F1', 'D1'], ['B2', 'C2'],
        ['A3', 'G1'], ['B3', 'D2', 'H1'], ['I1', 'J1']]
GRADE_PROPERTIES = ('TalkingMontage', 'ListeningMontage', 'BestReactionMontage',
                    'GoodReactionMontage', 'PoorReactionMontage')
TAG_FIELDS = (('TargetMoodOverride', 'Mood'), ('TargetGenreOverride', 'MusicPreference'),
              ('TargetThemeOverride', 'Personality'))


def rows(path):
    return json.loads(TABLES.export_data_table_to_json_string(unreal.load_asset(path)))


def profile(definition, default):
    tags = []
    for override, key in TAG_FIELDS:
        value = str(definition.get_editor_property(override))
        tags.append(value if value != 'None' else str(struct_value(default, key)))
    return tags


def check_character(customer):
    default = unreal.get_default_object(customer)
    mesh_component = default.get_component_by_class(unreal.SkeletalMeshComponent)
    mesh = mesh_component.get_editor_property('skeletal_mesh_asset')
    skeleton = mesh.get_editor_property('skeleton')
    anim = mesh_component.get_editor_property('anim_class')
    assert mesh and anim and skeleton
    montages = {}
    for name in GRADE_PROPERTIES:
        montage = default.get_editor_property(name)
        assert montage is not None and montage.get_editor_property('skeleton') == skeleton, (customer, name)
        sequence = montage.get_first_anim_reference()
        assert sequence and sequence.get_editor_property('skeleton') == skeleton, (customer, name, sequence)
        montages[name] = {'montage': montage.get_name(), 'source': sequence.get_name(),
                          'length': sequence.get_editor_property('sequence_length')}
    return {'mesh': mesh.get_name(), 'anim_bp': anim.get_name(),
            'skeleton': skeleton.get_name(), 'montages': montages}


result = {'complete': False, 'pass': False, 'visits': [], 'models': {}}
try:
    archived = rows(SHOP + 'Dev/PR24DialogueDraft/CustomerDialogue')
    assert len(archived) == 110 and digest(archived) == 'e556b9efe1f29008fa15151afc4868191c10a32101a064fe43f438d4cd639372'
    assert digest(rows('/Game/DT_Customers')) == '726dd8a23c9cad45d4fc0ebd8ac9d4e446a0d95ff41dd203cb088064a386c314'
    assert digest(rows('/Game/CustomerDialogue')) == '7bfa933b1b612309e476b6ceaaa155ec1fc36a9419c98debbc715534e7f5a363'
    result['preserved'] = {'draft_dialogue': 110, 'draft_profiles': 3, 'approved_a1': 5}
    flow = unreal.get_default_object(unreal.load_asset(FLOW).generated_class())
    active_ids=list(map(str,flow.call_method('GetActiveCandidateRecordIDs')))
    assert active_ids==official_record_ids(flow.get_editor_property('RecordCatalogue'))
    assert not flow.call_method('ResolveRecommendationRecord',args=('INVALID_RECORD',))[0]
    manager = unreal.get_default_object(unreal.load_asset(MANAGER).generated_class())
    records = {}
    for identity in active_ids:
        found, record = flow.call_method('ResolveRecommendationRecord', args=(identity,))
        assert found, identity
        assert struct_value(record,'Cover').get_name()==f'T_{identity}_Cover'
        records[identity] = canonical_record(record)
    result['record_catalogue'] = list(records.values())
    week = flow.get_editor_property('WeekSchedule')
    assert week == unreal.load_asset(SCHEDULE + 'DA_TemporaryWeek')
    assert str(week.get_editor_property('FinalStoryEventID')) == 'FinalStoryEvent'
    days = week.get_editor_property('Days')
    assert len(days) == len(WEEK)
    for day_number, (day, expected) in enumerate(zip(days, WEEK), 1):
        visits = day.get_editor_property('Visits')
        assert len(visits) == len(expected)
        for order, (visit, slot) in enumerate(zip(visits, expected), 1):
            identity = str(visit.get_editor_property('CustomerID'))
            number = visit.get_editor_property('VisitNumber')
            assert slot == f'{identity}{number}'
            assert visit.get_editor_property('Day') == day_number and visit.get_editor_property('OrderInDay') == order
            definition = visit.get_editor_property('Narrative')
            model = visit.get_editor_property('CustomerClass')
            assert model.get_name() == BY_CLASS.get(identity, 'BP_Customer01') + '_C'
            if model.get_name() not in result['models']:
                result['models'][model.get_name()] = check_character(model)
            tag_values = profile(definition, unreal.get_default_object(model).get_editor_property('CustomerProfile'))
            ids = list(map(str, definition.get_editor_property('CandidateRecordIDs')))
            assert ids == candidates(identity, number)
            approved_rows = list(map(str, definition.get_editor_property('OrderedRows')))
            source_rows = {row['Name']: row for row in rows(definition.get_editor_property('SourceTable').get_path_name())}
            for key, adapted in additions(identity, number).items():
                assert text_literal(source_rows[key]['Text']) == adapted['text']
                assert approved_rows[approved_rows.index(key) + 1] in (adapted['before'], *additions(identity, number))
            manager_profile = manager.get_editor_property('CurrentCustomer')
            for (_, field), tag in zip(TAG_FIELDS, tag_values):
                property_name = re.search(r'\b'+field+r'_[A-Za-z0-9_]+(?==)', manager_profile.export_text()).group(0)
                manager_profile.set_editor_property(property_name, tag)
            manager.set_editor_property('CurrentCustomer', manager_profile)
            manager.set_editor_property('CurrentMood', tag_values[0])
            scores = []
            for record in records.values():
                rid = record['RecordID']
                base_score = manager.call_method('CalculateLPScore', args=tuple(record[k] for k in ('Mood', 'Genre', 'Theme')))
                wanted = expected_score(identity, number, int(rid[2:]))
                assert base_score == wanted == score_for_tags(tag_values, record), (slot, rid, base_score, wanted, tag_values)
                score = flow.call_method('ResolveVisitRecommendationScore', args=(base_score, visit, rid))
                assert score == expected_visit_score(wanted, identity, number, rid), (slot, rid, score)
                grade=str(flow.call_method('ClassifyRecommendationScore',args=(score,)))
                assert grade==expected_result(score)
                scores.append({'record': rid, 'base_score': base_score, 'score': score, 'grade': grade,
                               'candidate': rid in active_ids})
            assert any(row['grade']=='BEST' for row in scores),slot
            result['visits'].append({'day': day_number, 'visit': slot, 'model': model.get_name(), 'tags': tag_values,
                                     'rows': approved_rows, 'candidates': active_ids, 'authored_prior_choices': ids, 'scores': scores})
    tutorial = flow.get_editor_property('TutorialNarrative')
    assert list(map(str, tutorial.get_editor_property('CandidateRecordIDs'))) == TUTORIAL['candidates']
    assert profile(tutorial, manager.get_editor_property('CurrentCustomer')) == TUTORIAL['profile']
    assert TUTORIAL['candidates'] != result['visits'][0]['authored_prior_choices']
    result['tutorial'] = {'tags': TUTORIAL['profile'], 'candidates': active_ids,
                          'scores': {rid: score_for_tags(TUTORIAL['profile'], records[rid]) for rid in active_ids}}
    result['pass'] = True
except Exception:
    result['fatal'] = traceback.format_exc()
result['complete'] = True
Path(os.environ['MVP_RESULT']).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf8')
