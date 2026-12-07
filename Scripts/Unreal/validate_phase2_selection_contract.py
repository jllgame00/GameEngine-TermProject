"""Read-only gate for the canonical playable sleeves and explicit shelf actions."""
import json
import os
from pathlib import Path
import sys
import traceback
import wave

import unreal

project = Path(unreal.Paths.project_dir())
sys.path.insert(0, str(project/'Scripts/Unreal'))
from mvp_graph_helpers import G, pin
from record_preview_content import RECORD_PREVIEWS


root = '/Game/RecordShop/'
ids = [f'RS{i:03}' for i in range(1, 7)]
report = {'complete': True, 'pass': False}
try:
    catalogue = unreal.load_asset(root+'Data/Records/DA_RecordCatalogue')
    table = catalogue.get_editor_property('Table')
    report['listed'] = list(map(str, catalogue.get_editor_property('DefaultCandidateRecordIDs')))
    tracks = {}
    if len(report['listed']) == 12:
        from phase4c_validation_support import soundtrack_preview
        audit = json.loads((project/'Saved/Phase4C/music-audit.json').read_text(encoding='utf-8'))
        tracks = {item['record_id']: item for item in audit['tracks']}
        ids = [f'RS{i:03}' for i in range(1, 13)]
        assert list(tracks) == ids
    report['rows'] = {}
    for identity in ids:
        found, record = catalogue.call_method('ResolvePlayableRecord', args=(identity,))
        report['rows'][identity] = {'playable': found, 'record': record.export_text()}
    assert report['listed'] == ids, 'Some official records are excluded from the shelf'
    assert all(row['playable'] and 'Cover_' in row['record'] and 'T_RS0' in row['record']
               for row in report['rows'].values()), 'Every playable record needs its official texture'
    assert not catalogue.call_method('ResolvePlayableRecord', args=('INVALID_RECORD',))[0]
    selector = unreal.load_asset(root+'UI/RecordSelection/WBP_RecordSelect')
    names = {graph.get_name() for graph in unreal.BlueprintEditorLibrary.list_graphs(selector)}
    assert {'BrowseRecord', 'ConfirmRecommendation', 'TogglePreview', 'StopPreview',
            'RecordPreviewRange'} <= names
    widget = unreal.get_default_object(selector.generated_class())
    if not tracks:
        assert set(RECORD_PREVIEWS) == set(ids)
    report['previews'] = {}
    for identity in ids:
        expected_start, expected_length, expected_description = (
            soundtrack_preview(identity) if tracks else RECORD_PREVIEWS[identity])
        start, length = widget.call_method('RecordPreviewRange', args=(identity,))
        description = str(widget.call_method('RecordDescription', args=(identity,)))
        assert abs(start-expected_start) < .001 and abs(length-expected_length) < .001, identity
        assert description == expected_description, identity
        if tracks:
            source = project / tracks[identity]['source']['path']
            _, record = catalogue.call_method('ResolvePlayableRecord', args=(identity,))
            from narrative_validation_support import struct_value
            sound = struct_value(record, 'Audio')
            assert sound.get_name() == f'SW_{identity}_Suno' and not sound.get_editor_property('looping')
            assert abs(sound.get_editor_property('duration')-tracks[identity]['source']['duration_seconds']) < .02
        else:
            source, = (project/'ArtSource/Audio/Music').glob(identity+'_*.wav')
        with wave.open(str(source), 'rb') as wav:
            duration = wav.getnframes()/wav.getframerate()
        assert 0 <= start and 5 <= length <= 8 and start+length < duration, identity
        report['previews'][identity] = {'start': start, 'length': length, 'source_duration': duration,
                                        'description': description}
    previews = list(report['previews'].values())
    if not tracks:
        assert report['previews']['RS006']['start'] >= 4.53, 'RS006 needs the string entrance'
        assert len({p['start'] for p in previews}) == len(ids)
    assert len({p['description'] for p in previews}) == len(ids)

    graph = G.get_graph_editor_by_name(selector, 'TogglePreview')
    nodes = [(node, {str(p.get_pin_name()): p for p in node.list_input_pins()}) for node in graph.list_all_nodes()]
    spawn, = [node for node, pins in nodes if {'Sound', 'StartTime'} <= pins.keys()]
    stop_timer, = [node for node, pins in nodes if 'FunctionName' in pins
                   and pins['FunctionName'].get_pin_value() == 'StopPreview']
    start_pin, = pin(spawn, 'StartTime').list_connected_pins()
    length_pin, = pin(stop_timer, 'Time').list_connected_pins()
    range_call = start_pin.get_owning_node()
    assert range_call == length_pin.get_owning_node()
    assert str(range_call.get_node_title()).replace(' ', '') == 'RecordPreviewRange'
    assert str(start_pin.get_pin_name()) == 'StartTime' and str(length_pin.get_pin_name()) == 'Duration'
    sound_pin, = pin(spawn, 'Sound').list_connected_pins()
    identity_pin, = pin(range_call, 'RecordID').list_connected_pins()
    assert sound_pin.get_owning_node() == identity_pin.get_owning_node()
    assert str(identity_pin.get_pin_name()).startswith('RecordID_')
    for i in range(1, len(ids)+1):
        assert unreal.EditorUtilityLibrary.find_source_widget_by_name(selector, f'BTN_LP{i:02}')
    report['pass'] = True
except Exception:
    report['fatal'] = traceback.format_exc()
Path(os.environ['MVP_RESULT']).write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
