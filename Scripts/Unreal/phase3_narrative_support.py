"""Phase 3 authored content and expected Result text for Unreal validation."""
import json
from pathlib import Path

from customer_b_validation_support import expected_result
from customer_identity_support import integrated_lines
from customer_ij_validation_support import expected_feedback as ij_feedback
from customer_ij_validation_support import DATA as IJ_DATA
from phase5a_reaction_content import MEMORY_LINES, reaction_body


DIRECTORY = Path(__file__).resolve().parent
DATA = json.loads((DIRECTORY / 'phase3_narrative.json').read_text(encoding='utf-8'))
VISITS = DATA['visits']
RESULT_FIELDS = {'BEST': 'ResultBestText', 'GOOD': 'ResultGoodText', 'POOR': 'ResultPoorText'}
NEUTRAL = json.loads((DIRECTORY / 'preference_result_feedback.json').read_text(encoding='utf-8-sig'))
LEGACY = json.loads((DIRECTORY / 'result_feedback_reference.json').read_text(encoding='utf-8'))['legacy_feedback']


def expected_lines(customer, visit, authored):
    if customer == 'TUTORIAL':
        return {**authored, **DATA['tutorial_rows']}
    changes = VISITS.get(f'{customer}{visit}', {}).get('rows', {})
    lines = {**integrated_lines(authored, customer, visit), **changes}
    return {key: MEMORY_LINES.get(key, value) for key, value in lines.items()}


def expected_feedback(customer, visit, score, record_id=None, previous_grade=None):
    grade = expected_result(score)
    slot = f'{customer}{visit}'
    if record_id:
        exit_text = IJ_DATA[customer]['reactions']['ExitText'] if customer in ('I', 'J') else ''
        body = reaction_body(slot, record_id, grade, exit_text, previous_grade)
        if body:
            heading = NEUTRAL[grade].split('\n', 1)[0]
            return heading + '\n' + body
    if slot in VISITS:
        heading = NEUTRAL[grade].split('\n', 1)[0]
        return heading + '\n' + VISITS[slot]['feedback'][grade]
    if customer in ('I', 'J'):
        return ij_feedback(customer, score)
    if customer == 'TUTORIAL':
        return NEUTRAL[grade]
    return LEGACY[grade]
