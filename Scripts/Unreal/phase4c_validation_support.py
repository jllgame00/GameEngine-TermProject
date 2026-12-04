"""Independent score and listening fixtures for the twelve real soundtrack assets."""
import json
from pathlib import Path

from record_expansion_support import PROFILES, RECORD_IDS

UNREAL = Path(__file__).resolve().parent
MUSIC = json.loads((UNREAL / 'phase4c_music_content.json').read_text(encoding='utf-8'))
CHOICES = {'A1': 1, 'B1': 3, 'C1': 9, 'E1': 7, 'A2': 8, 'B2': 10,
           'C2': 5, 'H1': 12, 'A3': 6, 'B3': 4, 'J1': 11}
# RS002 is exercised by the tutorial before the eleven regular visits.
assert len(CHOICES) == 11 and set(CHOICES.values()) | {2} == set(range(1, len(MUSIC) + 1))
assert list(MUSIC)[:6] == RECORD_IDS

# Approved Phase 4C measurements, in the soundtrack catalogue's LP order.
SOUNDTRACK_DURATIONS = dict(zip(MUSIC, (146.4, 193.56, 162.04, 168.4, 192.0, 172.0,
                                      155.12, 194.28, 138.0, 82.44, 168.0, 73.52), strict=True))
PREVIEW_STARTS = dict(zip(MUSIC, (9.0, 19.0, 27.0, 16.0, 8.0, 8.0,
                                 8.0, 24.0, 16.0, 30.0, 32.0, 27.0), strict=True))


def added_record_score(identity, visit, choice):
    if identity in ('B', 'F') and (visit == 1 or identity == 'F'):
        identity = 'B1'
    profile = PROFILES[{'G': 'C', 'H': 'D'}.get(identity, identity)]
    _, _, genre, mood, theme, _, _ = MUSIC[f'RS{choice:03}']
    return sum(a == b for a, b in zip(profile, (mood, genre, theme), strict=True))


def soundtrack_preview(record):
    _, _, _, _, _, _, description = MUSIC[record]
    return PREVIEW_STARTS[record], 7.0, description
