from pathlib import Path
import sys
import unreal

def verify_reply(flow, expected, record_id, score, feedback, fallback):
    root = Path(unreal.Paths.project_dir())
    sys.path.insert(0, str(root / 'Scripts/LLM'))
    import backend
    from customer_b_validation_support import expected_result
    catalog = backend.parse_json((root / 'Scripts/LLM/catalog.json').read_text(encoding='utf-8-sig'))
    identity, number, day, _ = expected
    visit = flow.get_editor_property('ActiveVisit')
    key = str(visit.get_editor_property('Narrative').get_editor_property('SequenceID'))
    history = [
        {'visit_number': entry.get_editor_property('VisitNumber'),
         'record_id': str(entry.get_editor_property('RecordID')),
         'grade': str(entry.get_editor_property('RecommendationResult'))}
        for entry in flow.call_method('GetRecommendationHistory', args=(identity,))
        if entry.get_editor_property('VisitNumber') < number
    ]
    request = {'session_id': '0' * 32, 'visit_id': key, 'record_id': record_id,
               'grade': expected_result(score), 'history': history}
    reply = backend.generate_mock(backend.build_generative_observation(catalog, request))
    assert catalog['visits'][key]['day'] == day and len(history) == number - 1
    assert feedback.startswith(fallback.split('\n', 1)[0] + '\n' + reply['say'] + ' '), (key, reply, feedback)
    assert feedback.partition('\n\n')[2] == fallback.partition('\n\n')[2], (key, feedback, fallback)
    return {'visit': key, 'record': record_id, 'history': history, **reply}

