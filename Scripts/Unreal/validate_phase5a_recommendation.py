"""Exercise the shipped Result renderer for every real visit/record score pair."""
from pathlib import Path

import unreal


def result_text(panel, score):
    panel.call_method('SetRawScoreDisplay', args=(True, score))
    body = str(panel.get_editor_property('ResultReaction').get_text())
    assert body and str(panel.get_editor_property('ResultOutcome').get_text())
    return body


def check_reaction_evidence(report):
    results = {case['customer'] + str(case['visit']): case['reactions'] for case in report['cases']}
    assert not report['fixture'] and len(results) == 16
    assert sum(map(len, results.values())) == 192
    assert '기타' in results['D2']['RS011'] and '피아노' not in results['D2']['RS011'], results['D2']['RS011']
    assert '스윙' in results['A1']['RS007'] and '조용' not in results['A1']['RS007']
    assert '포크' in results['B2']['RS010'] and '두 번' in results['B2']['RS010']
    assert '지우려던 컷' in results['B3']['RS004']
    for visit, records in results.items():
        assert len(set(records.values())) == 12, visit
        for rid, body in records.items():
            assert all(title not in body for other, title in PHASE5A_TITLES.items() if other != rid), (visit, rid)


def check_memories(flow, dm, observer, visit, profile, prior_scores, panel, scores, state):
    from narrative_validation_support import text_literal
    from phase5a_reaction_content import AFTER_POOR_MEMORY, MEMORY_LINES
    from customer_b_validation_support import expected_result

    customer = str(visit.get_editor_property('CustomerID'))
    number = visit.get_editor_property('VisitNumber')
    slot = customer + str(number)
    entry_class = unreal.load_class(None, EC)
    narrative = visit.get_editor_property('Narrative')
    table = narrative.get_editor_property('SourceTable')
    rows = dict((row['Name'], text_literal(row['Text'])) for row in expected_rows(table))
    route = {'BEST': 'BestIntroRows', 'GOOD': 'GoodIntroRows', 'POOR': 'PoorIntroRows'}

    def history(owner, rid, score, prior=number - 1):
        entry = unreal.new_object(entry_class, outer=flow)
        for field, value in dict(CustomerID=owner, VisitNumber=prior, RecordID=rid,
                                 RecommendationScore=score, RecommendationResult=expected_result(score)).items():
            entry.set_editor_property(field, value)
        return entry

    evidence, tested_grades = [], set()
    for rid, score in prior_scores.items():
        grade = expected_result(score)
        other = next(key for key in PHASE5A_TITLES if key != rid)
        dm.call_method('CancelDialogueSequence')
        earlier = [history(customer, {'A': 'RS001', 'B': 'RS003'}[customer], 3, 1)] if number == 3 else []
        entries = earlier + [history(customer, rid, score), history('FOREIGN', other, 3)]
        observer.call_method('SetFixture', args=(flow, visit, entries, profile))
        flow.call_method('ApplyVisitContext')
        flow.call_method('PrepareRevisitMemory')
        pending = list(map(str, dm.get_editor_property('PendingDialogueRows')))
        row = str(narrative.get_editor_property(route[grade])[0])
        assert pending[0] == row, (customer, number, rid, grade, pending)
        active = flow.call_method('GetActiveVisitMemory')
        assert active[3] and str(active[4].get_editor_property('RecordID')) == rid
        assert str(active[4].get_editor_property('RecommendationResult')) == grade
        assert rows[row] == MEMORY_LINES.get(row, rows[row])
        dm.call_method('StartDialogue')
        assert dm.get_editor_property('CurrentLineIndex') == 1
        formatted = str(flow.call_method('FormatVisitDialogueLine', args=(unreal.Text(rows[row]),)))
        assert formatted == rows[row] + '\n지난 추천 음반 〈' + PHASE5A_TITLES[rid] + '〉'
        sample = dict(visit=slot, record=rid, grade=grade, line=formatted)
        if slot in AFTER_POOR_MEMORY and grade not in tested_grades:
            tested_grades.add(grade)
            best = next(key for key, value in scores.items() if value == 3)
            catalogue = flow.get_editor_property('RecordCatalogue')
            found, selected = catalogue.call_method('ResolvePlayableRecord', args=(best,))
            assert found
            flow.call_method('SetGameFlowState', args=(state,))
            flow.call_method('ResetRawScore')
            flow.call_method('HandleRecordSelected', args=(selected,))
            assert flow.get_editor_property('RawRecommendationScore') == 3
            reaction = result_text(panel, 3)
            assert (AFTER_POOR_MEMORY[slot] in reaction) == (grade == 'POOR'), (slot, grade, reaction)
            sample.update(current_record=best, current_best_reaction=reaction)
        evidence.append(sample)
    dm.call_method('CancelDialogueSequence')
    observer.call_method('SetFixture', args=(flow, visit, [history('FOREIGN', other, 3)], profile))
    flow.call_method('PrepareRevisitMemory')
    assert not flow.call_method('GetActiveVisitMemory')[3]
    dm.call_method('CancelDialogueSequence')
    observer.call_method('SetFixture', args=(flow, visit, [], profile))
    return evidence


runner = Path(unreal.Paths.project_dir()) / 'Scripts/Unreal/validate_adaptive_record_shelf.py'
source = runner.read_text(encoding='utf-8-sig')
for anchor, edit in (
    ('    week = unreal.load_asset(', '''    # Compile the isolated per-visit test around the actual shipped UI.
    global PHASE5A_TITLES
    PHASE5A_TITLES = {rid: str(struct_value(expanded.call_method('ResolvePlayableRecord', args=(rid,))[1], 'Title'))
                     for rid in ids}
    result_panel = create_card(world, pc, RESULT_UI)
    week = unreal.load_asset('''),
    ('            scores = {}', '            scores, reactions = {}, {}'),
    ('                scores[rid] = want', '''                scores[rid] = want
                actual_record = flow.get_editor_property('TurntableRef').get_editor_property('CurrentRecord')
                assert str(struct_value(actual_record, 'RecordID')) == rid
                reactions[rid] = result_text(result_panel, flow.get_editor_property('RawRecommendationScore'))
                sample = {('A', 1, 'RS007'), ('B', 2, 'RS010'), ('C', 2, 'RS011'),
                          ('B', 3, 'RS004'), ('D', 2, 'RS011')}
                if rendered and (person, number, rid) in sample:
                    result_panel.add_to_viewport(80)
                    result_panel.get_editor_property('RecordTitle').set_text(struct_value(record, 'Title'))
                    assert result_text(result_panel, want) == reactions[rid]
                    yield from frames(5)
                    path = OUT.with_name(f'{OUT.stem}-{person}{number}-{rid}-result.png')
                    unreal.SystemLibrary.execute_console_command(world, f'Shot showui filename="{path}" -nosuffix')
                    yield from frames(5)
                    result_panel.remove_from_parent()
                    R.setdefault('result_captures', []).append(str(path))'''),
    ('visit=number, scores=scores))', '''visit=number, scores=scores, reactions=reactions))
            from narrative_validation_support import text_literal
            narrative = visit.get_editor_property('Narrative')
            table = narrative.get_editor_property('SourceTable')
            dialogue = {row['Name']: text_literal(row['Text']) for row in expected_rows(table)}
            R['cases'][-1]['dialogue'] = {str(key): dialogue[str(key)] for key in narrative.get_editor_property('OrderedRows')}
            if number > 1:
                prior = next(case['scores'] for case in R['cases']
                             if case['customer'] == person and case['visit'] == number - 1)
                R.setdefault('memory_cases', []).extend(check_memories(
                    flow, dm, observer, visit, profile, prior, result_panel, scores, state))'''),
    ("    R.update(complete=True, **{'pass': True}", """    check_reaction_evidence(dict(R, fixture=fixture))
    assert len(R['memory_cases']) == 72
    R.update(complete=True, **{'pass': True}"""),
):
    assert source.count(anchor) == 1, anchor
    source = source.replace(anchor, edit)
exec(compile(source, str(runner), 'exec'))
