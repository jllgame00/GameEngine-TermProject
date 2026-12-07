"""Read-only preflight for a complete RecordShop music delivery."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import wave


TAGS = {
    'mood': {'Quiet', 'Restless'},
    'genre': {'Jazz', 'Electronic', 'Folk', 'Classical'},
    'theme': {'Traditional', 'Sociable', 'Adventurous', 'Reflective'},
    'energy': {'Low', 'Medium', 'High'},
}
ASSETS = {'audio_asset': 'Audio/Music', 'cover_asset': 'Art/Records/Covers'}


def prepare_manifest(path):
    document = json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(document, dict) or type(document.get('version')) is not int or document['version'] != 1:
        raise ValueError('Expected manifest version 1')
    records = document.get('records')
    if not isinstance(records, list) or len(records) not in (6, 12) or not all(isinstance(row, dict) for row in records):
        raise ValueError('Deliver the six remakes or the complete twelve-record catalogue')
    ids = [f'RS{index:03}' for index in range(1, len(records)+1)]
    if [entry.get('id') for entry in records] != ids:
        raise ValueError('Records must be unique and listed in RS001 order')
    rows, shelf, sources = [], {}, {}
    for entry in records:
        identity = entry['id']
        for field in ('title', 'artist', 'description', 'source_wav'):
            if not isinstance(entry.get(field), str) or not entry[field].strip():
                raise ValueError(f'{identity}: missing {field}')
        for field, values in TAGS.items():
            if entry.get(field) not in values:
                raise ValueError(f'{identity}: unknown {field}')
        for field, folder in ASSETS.items():
            pattern = rf'/Game/RecordShop/{folder}/([A-Za-z0-9_]+)\.\1'
            if not re.fullmatch(pattern, entry[field]):
                raise ValueError(f'{identity}: invalid {field}; expected a full Unreal object path')
        provenance = entry['provenance']
        for field in ('source', 'generated_at', 'plan_or_license', 'distribution_evidence', 'input_rights'):
            if not isinstance(provenance.get(field), str) or not provenance[field].strip():
                raise ValueError(f'{identity}: missing provenance {field}')
        wav = (path.parent / entry['source_wav']).resolve()
        with wave.open(str(wav), 'rb') as recording:
            frames = recording.getnframes()
            duration = frames / recording.getframerate()
            if duration < 10:
                raise ValueError(f'{identity}: source WAV is shorter than the default listening window')
            recording.setpos(frames-1)
            if len(recording.readframes(1)) != recording.getnchannels()*recording.getsampwidth():
                raise ValueError(f'{identity}: truncated source WAV')
        start = entry['preview_start']
        length = entry['preview_duration']
        if (any(type(value) not in (int, float) or not math.isfinite(value) for value in (start, length))
                or not (start >= 0 and 5 <= length <= 8 and start+length <= duration)):
            raise ValueError(f'{identity}: preview must be a 5–8 second window within the WAV')
        rows.append({
            'Name': identity, 'RecordID': identity, 'Title': entry['title'], 'Artist': entry['artist'],
            **{field.capitalize(): entry[field] for field in TAGS},
            'Audio': f"/Script/Engine.SoundWave'{entry['audio_asset']}'",
            'Cover': f"/Script/Engine.Texture2D'{entry['cover_asset']}'",
        })
        shelf[identity] = {'description': entry['description'], 'start': start, 'duration': length}
        with wav.open('rb') as stream:
            sha = hashlib.file_digest(stream, 'sha256').hexdigest()
        sources[identity] = {'wav': str(wav), 'sha256': sha, 'duration': duration, 'provenance': provenance}
    if len({row['Audio'] for row in rows}) != len(rows):
        raise ValueError('Each record requires its own SoundWave object')
    if len({entry['sha256'] for entry in sources.values()}) != len(rows):
        raise ValueError('Two records refer to byte-identical source audio')
    return {'catalogue_ids': ids, 'table_rows': rows, 'shelf': shelf, 'sources': sources}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args()
    print(json.dumps(prepare_manifest(args.manifest), ensure_ascii=False, indent=2))
