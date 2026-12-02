"""Input-driven catalogue browsing and preview lifetime assertions in PIE."""
import os

import unreal

from narrative_validation_support import struct_value
from record_preview_content import RECORD_PREVIEWS


def preview_spec(panel, identity):
    if len(panel.get_editor_property('ResolvedCandidateIDs')) == 12:
        from phase4c_validation_support import soundtrack_preview
        return soundtrack_preview(identity)
    return RECORD_PREVIEWS[identity]


def components(world):
    return [audio for audio in unreal.ObjectIterator(unreal.AudioComponent)
            if audio.get_world()==world and audio.is_playing()]


def snapshot(flow, table):
    return (str(flow.get_editor_property('CurrentState')),
            flow.get_editor_property('RawScoreAvailable'),
            flow.get_editor_property('RawRecommendationScore'),
            len(flow.get_editor_property('RecommendationHistory')),
            table.get_editor_property('CurrentRecord').export_text())


def preview_state(panel, source):
    component = panel.get_editor_property('PreviewAudioRef')
    assert component and component.is_playing() and component.get_editor_property('sound')==source
    assert '정지' in str(panel.get_editor_property('PreviewButtonLabel').get_text())
    identity=str(struct_value(panel.get_editor_property('BrowsedRecord'),'RecordID'))
    start,duration,_=preview_spec(panel, identity)
    elapsed=unreal.SystemLibrary.get_timer_elapsed_time(panel,'StopPreview')
    remaining=unreal.SystemLibrary.get_timer_remaining_time(panel,'StopPreview')
    assert 0 < remaining <= duration+.05 and abs(elapsed+remaining-duration)<.05, (identity,elapsed,remaining)
    unreal.log(f'PHASE2_PREVIEW PLAY sound={source.get_name()} component={component.get_path_name()} '
               f'start={start:.2f} duration={duration:.2f}')
    return component


def stopped(panel):
    assert not panel.get_editor_property('PreviewAudioRef')
    assert not panel.get_editor_property('PausedStoreBGMRef')
    assert str(panel.get_editor_property('PreviewButtonLabel').get_text())=='미리 듣기'
    unreal.log('PHASE2_PREVIEW CLEAR')


def browse_shelf(world, flow, table, panel, click, wait, capture, index):
    before=snapshot(flow,table)
    count=len(panel.get_editor_property('ResolvedCandidateIDs'))
    assert count in (6,12)
    visible=[]
    preview_sources=[]
    for slot in range(1,count+1):
        yield from click(panel,f'BTN_LP{slot:02}')
        assert panel.is_in_viewport() and snapshot(flow,table)==before
        assert panel.get_editor_property('BrowsedIndex')==slot
        card=panel.get_editor_property(f'CardRecord{slot}')
        identity=str(struct_value(card,'RecordID'))
        assert panel.get_editor_property('BrowsedRecord').export_text()==card.export_text()
        for label,key in [('DetailTitle','Title'),('DetailArtist','Artist')]:
            assert str(panel.get_editor_property(label).get_text())==str(struct_value(card,key))
        assert str(panel.get_editor_property('DetailDescription').get_text())==preview_spec(panel, identity)[2]
        cover=panel.get_editor_property('DetailCover').get_editor_property('brush').get_editor_property('resource_object')
        assert cover==struct_value(card,'Cover') and cover.get_name()==f'T_{identity}_Cover'
        marks=[i for i in range(1,count+1) if panel.get_editor_property(f'SleeveSelected{i}').is_visible()]
        assert marks==[slot]
        if index==1:
            yield from capture('detail-'+identity)
            if os.environ.get('MVP_PHASE2_RECORD_PREVIEW')=='1':
                sound=struct_value(card,'Audio')
                yield from click(panel,'PreviewButton')
                preview_state(panel,sound)
                yield from click(panel,'PreviewButton')
                stopped(panel)
                assert snapshot(flow,table)==before
                preview_sources.append(sound.get_name())
        visible.append(identity)

    tests={'browsed':visible}
    if preview_sources:tests['preview_sources']=preview_sources
    if index in (0,1,2):
        source=struct_value(panel.get_editor_property('BrowsedRecord'),'Audio')
        ambient=flow.get_editor_property('StoreBGMRef')
        yield from click(panel,'PreviewButton')
        preview=preview_state(panel,source)
        assert not table.get_editor_property('PlaybackAudio') and snapshot(flow,table)==before
        if ambient:
            assert panel.get_editor_property('PausedStoreBGMRef')==ambient
            assert 'paused' in str(ambient.get_play_state()).lower()
        tests['preview_audio']=source.get_path_name()
        if index==0:
            identity=str(struct_value(panel.get_editor_property('BrowsedRecord'),'RecordID'))
            start,duration,_=preview_spec(panel, identity)
            old_path=preview.get_path_name()
            yield from capture('shelf-preview')
            yield from wait(lambda:not panel.get_editor_property('PreviewAudioRef'),duration+2)
            stopped(panel)
            assert snapshot(flow,table)==before
            assert all(audio.get_path_name()!=old_path for audio in components(world))
            if ambient:
                assert flow.get_editor_property('StoreBGMRef')==ambient
                assert ambient.is_playing() and 'paused' not in str(ambient.get_play_state()).lower()
            tests['timeout']=True
            tests['timeout_window']={'record':identity,'start':start,'duration':duration}
        elif index==1:
            old_path=preview.get_path_name()
            yield from click(panel,'BTN_LP01')
            stopped(panel)
            assert snapshot(flow,table)==before
            assert all(audio.get_path_name()!=old_path for audio in components(world))
            yield from click(panel,'PreviewButton')
            source=struct_value(panel.get_editor_property('BrowsedRecord'),'Audio')
            preview_state(panel,source)
            tests['switch']=True
        else:
            yield from click(panel,'PreviewButton')
            stopped(panel)
            assert ambient and ambient.is_playing() and 'paused' not in str(ambient.get_play_state()).lower()
            assert snapshot(flow,table)==before
            tests['toggle_restored_bgm']=True
    return tests
