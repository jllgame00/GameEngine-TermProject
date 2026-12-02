"""Independent score and listening fixtures for the twelve real soundtrack assets."""
import json
from pathlib import Path

from record_expansion_support import PROFILES, RECORD_IDS

UNREAL = Path(__file__).resolve().parent
MUSIC = json.loads((UNREAL / 'phase4c_music_content.json').read_text(encoding='utf-8'))
CHOICES = {'A1': 2, 'E1': 7, 'B1': 3, 'C1': 5, 'A2': 8, 'F1': 9, 'D1': 6, 'B2': 10,
           'C2': 11, 'A3': 1, 'G1': 12, 'B3': 4, 'D2': 6, 'H1': 8, 'I1': 4, 'J1': 7}
assert set(CHOICES.values()) == set(range(1, len(MUSIC) + 1))
assert list(MUSIC)[:6] == RECORD_IDS


def added_record_score(identity, visit, choice):
    if identity in ('B', 'F') and (visit == 1 or identity == 'F'):
        identity = 'B1'
    profile = PROFILES[{'G': 'C', 'H': 'D'}.get(identity, identity)]
    _, _, genre, mood, theme, _, _ = MUSIC[f'RS{choice:03}']
    return sum(a == b for a, b in zip(profile, (mood, genre, theme), strict=True))


def soundtrack_preview(record):
    _, _, _, _, _, _, description = MUSIC[record]
    audit = UNREAL.parents[1] / 'Saved/Phase4C/music-audit.json'
    tracks = json.loads(audit.read_text(encoding='utf-8-sig'))['tracks']
    track = next(item for item in tracks if item['record_id'] == record)
    return track['preview_start'], track['preview_duration'], description
