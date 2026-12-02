"""Import the audited soundtrack and update the Production catalogue through Editor APIs."""
import hashlib
import json
import math
import os
import sys
import traceback
from pathlib import Path

import unreal

ROOT = Path(unreal.Paths.project_dir()).resolve()
SCRIPTS = ROOT / 'Scripts/Unreal'
WORK = ROOT / 'Saved/Phase4C'
sys.path.insert(0, str(SCRIPTS))
from narrative_validation_support import text_literal
from record_catalogue_intake import prepare_manifest

BASE = '/Game/RecordShop'
SHELF = BASE + '/UI/RecordSelection/WBP_RecordSelect'
TABLE = BASE + '/Data/Records/DT_RecordCatalogue'
CATALOGUE = BASE + '/Data/Records/DA_RecordCatalogue'
STRUCT = BASE + '/Data/Structs/ST_RecordData'
AUDIT = WORK / 'music-audit.json'
RESULT = Path(os.environ['MVP_RESULT'])


def digest(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()


def rows(table):
    return {row['RecordID']: row for row in json.loads(
        unreal.DataTableFunctionLibrary.export_data_table_to_json_string(table))}


def metadata():
    content = json.loads((SCRIPTS / 'phase4c_music_content.json').read_text(encoding='utf-8'))
    audit = json.loads(AUDIT.read_text(encoding='utf-8-sig'))['tracks']
    assert list(content) == [item['record_id'] for item in audit]
    assert len(audit) == 12
    records = []
    for track in audit:
        rid = track['record_id']
        title, artist, genre, mood, theme, energy, description = content[rid]
        assert track['title'] == title, (rid, track['title'], title)
        for kind in ('source', 'import'):
            recording = track[kind]
            path = (ROOT / recording['path']).resolve()
            expected_dir = ('ArtSource/Audio/Music/Suno' if kind == 'source' else 'Saved/Phase4C/Import')
            assert path.parent == ROOT / expected_dir and path.is_file(), path
            assert recording['full_decode_valid'] and digest(path) == recording['sha256'], path
        audio = f'{BASE}/Audio/Music/SW_{rid}_Suno.SW_{rid}_Suno'
        cover = f'{BASE}/Art/Records/Covers/T_{rid}_Cover.T_{rid}_Cover'
        records.append(dict(
            id=rid, title=title, artist=artist, genre=genre, mood=mood, theme=theme, energy=energy,
            description=description, source_wav=os.path.relpath(ROOT / track['import']['path'], WORK),
            audio_asset=audio, cover_asset=cover, preview_start=track['preview_start'],
            preview_duration=track['preview_duration'], provenance=dict(
                source=track['source']['path'],
                generated_at='2026-12-02 KST, generation date reported by supplier',
                plan_or_license='Paid Suno plan reported by supplier',
                distribution_evidence='WAV metadata retained in music audit; account records pending',
                input_rights='Source inputs and song pages pending verification')))
    manifest = WORK / 'catalogue-intake.json'
    manifest.write_text(json.dumps({'version': 1, 'records': records}, ensure_ascii=False, indent=2), encoding='utf-8')
    return prepare_manifest(manifest), records


def make_task(path, target):
    folder, name = target.split('.')[0].rsplit('/', 1)
    assert path.is_file() and path.stem == name, (path, target)
    task = unreal.AssetImportTask()
    for key, value in dict(filename=str(path), destination_path=folder, destination_name=name,
                           automated=True, replace_existing=True, save=False).items():
        task.set_editor_property(key, value)
    return task


def main(report):
    intake, entries = metadata()
    ids, new_rows = intake['catalogue_ids'], intake['table_rows']
    table = unreal.load_asset(TABLE)
    catalogue = unreal.load_asset(CATALOGUE)
    shelf = unreal.load_asset(SHELF)
    defaults = unreal.get_default_object(shelf.generated_class())
    old = rows(table)
    assert set(old) in (set(ids[:6]), set(ids)), old.keys()
    current_ids = list(map(str, catalogue.get_editor_property('DefaultCandidateRecordIDs')))
    assert current_ids in (ids[:6], ids) and catalogue.get_editor_property('Table') == table
    for row in new_rows[:6]:
        rid = row['RecordID']
        for field in ('Genre', 'Mood', 'Theme', 'Energy', 'Cover'):
            assert row[field] == old[rid][field], (rid, field)
        for field in ('Title', 'Artist'):
            assert row[field] == text_literal(old[rid][field]), (rid, field)
            row[field] = old[rid][field]
    for row in new_rows[6:]:
        for field in ('Title', 'Artist'):
            literal = json.dumps(row[field], ensure_ascii=False)
            row[field] = f"NSLOCTEXT(\"RecordShopSoundtrack\", \"{row['RecordID']}_{field}\", {literal})"
    tasks = [make_task(Path(intake['sources'][item['id']]['wav']), item['audio_asset']) for item in entries]
    tasks += [make_task(ROOT / 'ArtSource/Records/Covers' / f"T_{item['id']}_Cover.png", item['cover_asset'])
              for item in entries[6:]]
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    assert all(task.get_editor_property('imported_object_paths') for task in tasks)
    prototype = unreal.load_asset(BASE + '/Audio/Music/RS002_Good')
    report['audio'] = {}
    new_assets = []
    for i, item in enumerate(entries):
        rid = item['id']
        sound = unreal.load_asset(item['audio_asset'])
        cover = unreal.load_asset(item['cover_asset'])
        assert isinstance(sound, unreal.SoundWave) and isinstance(cover, unreal.Texture2D), rid
        duration = sound.get_editor_property('duration')
        assert math.isclose(duration, intake['sources'][rid]['duration'], abs_tol=.02), (rid, duration)
        for key in ('volume', 'compression_quality', 'sample_rate_quality', 'sound_group', 'looping'):
            sound.set_editor_property(key, prototype.get_editor_property(key))
        assert not sound.get_editor_property('looping')
        assert item['preview_start'] + item['preview_duration'] < duration, rid
        report['audio'][rid] = {'import_duration': duration, 'sound': sound.get_path_name(),
                                'loading_behavior': str(sound.get_editor_property('loading_behavior')),
                                'inherited_volume': sound.get_editor_property('volume')}
        new_assets.append(sound)
        if i >= 6:
            cover.set_editor_property('srgb', True)
            new_assets.append(cover)
    assert unreal.DataTableFunctionLibrary.fill_data_table_from_json_string(
        table, json.dumps(new_rows, ensure_ascii=False), unreal.load_asset(STRUCT))
    actual_rows = rows(table)
    assert actual_rows == {row['RecordID']: row for row in new_rows}, actual_rows
    catalogue.set_editor_property('DefaultCandidateRecordIDs', ids)
    defaults.set_editor_property('ShelfDescriptions', {
        rid: unreal.Text(value['description']) for rid, value in intake['shelf'].items()})
    defaults.set_editor_property('ShelfPreviewRanges', {
        rid: unreal.Vector2D(value['start'], value['duration']) for rid, value in intake['shelf'].items()})
    for asset in [*new_assets, table, catalogue, shelf]:
        assert unreal.EditorAssetLibrary.save_loaded_asset(asset, False), asset.get_path_name()
        report['saved'].append(asset.get_path_name())
    report.update({'pass': True, 'roster': ids, 'rows': actual_rows, 'preview': intake['shelf']})


report = {'complete': False, 'pass': False, 'saved': []}
try:
    main(report)
except Exception:
    report['fatal'] = traceback.format_exc()
finally:
    report['complete'] = True
    RESULT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
