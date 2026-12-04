"""Apply the five-day schedule to the current RecordShop assets in Unreal Editor."""
import json
import os
from pathlib import Path
import sys
import traceback
import unreal

ROOT = Path(unreal.Paths.project_dir())
sys.path.insert(0, str(ROOT / 'Scripts/Unreal'))
from mvp_graph_helpers import G, L, link, pin, val

FLOW = '/Game/RecordShop/Core/Flow/BP_GameFlowManager'
SCHEDULE = '/Game/RecordShop/Data/Schedule/'
REPORT = {'complete': False, 'pass': False, 'saved': [], 'visits': [], 'copy': []}

def save(asset):
    if isinstance(asset, unreal.Blueprint):
        assert L.compile_blueprint(asset), asset.get_path_name()
    assert unreal.EditorAssetLibrary.save_loaded_asset(asset, False), asset.get_path_name()
    REPORT['saved'].append(asset.get_path_name())

def change(input_pin, value):
    before = str(input_pin.get_pin_value())
    val(input_pin, value)
    REPORT['copy'].append({'before': before, 'after': str(input_pin.get_pin_value())})

def node(graph, name):
    return next(item for item in graph.list_all_nodes() if item.get_name() == name)

def migrate_copy(flow):
    for graph_name, name, key in (
        ('AdvancePrologue', 'K2Node_CallFunction_0', 'Body'),
        ('RefreshEndingPresentation', 'K2Node_CallFunction_4', 'Body'),
        ('RefreshEndingPresentation', 'K2Node_CallFunction_10', 'Title'),
    ):
        graph = G.get_graph_editor_by_name(flow, graph_name)
        field = pin(node(graph, name), key)
        original = str(field.get_pin_value())
        assert '일주일' in original, original
        change(field, original.replace('일주일', '닷새'))
    graph = G.get_graph_editor_by_name(flow, 'ShowDayPresentation')
    change(pin(node(graph, 'K2Node_CallFunction_3'), 'A'), '마지막 날을 앞두고')
    change(pin(node(graph, 'K2Node_CallFunction_4'), 'A'), '마지막 영업')
    for name in ('K2Node_CallFunction_5', 'K2Node_CallFunction_6'):
        select = node(graph, name)
        previous, = pin(select, 'B').list_connected_pins()
        comparison, = pin(select, 'bPickA').list_connected_pins()
        followers = list(pin(select, 'ReturnValue', True).list_connected_pins())
        assert followers, name
        graph.remove_nodes([select])
        for follower in followers:
            link(previous, follower)
        if not comparison.list_connected_pins():
            graph.remove_nodes([comparison.get_owning_node()])
    for graph_name, name in (('EndCurrentDay', 'K2Node_CallFunction_6'),
                             ('ShowDayPresentation', 'K2Node_CallFunction_10')):
        graph = G.get_graph_editor_by_name(flow, graph_name)
        comparison, = pin(node(graph, name), 'bPickA').list_connected_pins()
        inputs = [p for p in comparison.get_owning_node().list_input_pins()
                  if str(p.get_pin_value()) == '6' and not p.list_connected_pins()]
        day, = inputs
        change(day, '4')
    save(flow)

def update_widget_defaults():
    defaults = {
        'HUD/WBP_ExploreHUD': 'DayText',
        'HUD/WBP_DayTransition': 'TransitionDay',
        'Prologue/WBP_Prologue': None,
        'Listening/WBP_Listening': None,
    }
    for suffix, day_widget in defaults.items():
        asset = unreal.load_asset('/Game/RecordShop/UI/' + suffix)
        tree, = [t for t in unreal.ObjectIterator(unreal.WidgetTree) if t.get_outer() == asset]
        widgets = {w.get_name(): w for w in unreal.ObjectIterator(unreal.Widget) if w.get_outer() == tree}
        changed = False
        for name in filter(None, ('ScoreStatus', day_widget)):
            widget = widgets[name]
            text = str(widget.get_text())
            updated = text.replace('일주일', '닷새').replace('DAY 1 / 07', 'DAY 1 / 05')
            if updated != text:
                widget.set_text(updated)
                REPORT['copy'].append({'asset': suffix, 'widget': name, 'before': text, 'after': updated})
                changed = True
        if changed:
            save(asset)

def migrate_schedule():
    from install_phase6_npc_reactions import MONTAGE_ACTIONS
    catalog = json.loads((ROOT / 'Scripts/LLM/catalog.json').read_text(encoding='utf-8-sig'))
    week = unreal.load_asset(SCHEDULE + 'DA_TemporaryWeek')
    existing = list(week.get_editor_property('Days'))
    assert len(existing) == 7
    source = {}
    for day in existing:
        for visit in day.get_editor_property('Visits'):
            narrative = visit.get_editor_property('Narrative')
            sequence = str(narrative.get_editor_property('SequenceID'))
            assert sequence not in source
            source[sequence] = visit
    for day_number, day in enumerate(existing[:5], 1):
        ordered = []
        for key, entry in catalog['visits'].items():
            if entry['day'] != day_number:
                continue
            visit = source[key]
            identity = str(visit.get_editor_property('CustomerID'))
            assert identity == entry['customer_id']
            assert visit.get_editor_property('VisitNumber') == entry['visit_number']
            actor = unreal.get_default_object(visit.get_editor_property('CustomerClass'))
            actual = {grade: actor.get_editor_property(grade.title() + 'ReactionMontage').get_name()
                      for grade in ('BEST', 'GOOD', 'POOR')}
            assert {grade: MONTAGE_ACTIONS[name] for grade, name in actual.items()} == catalog['generative_actions'][identity]
            ordered.append(visit)
            order = len(ordered)
            fields = {'Day': day_number, 'OrderInDay': order}
            changed = False
            for name, value in fields.items():
                if visit.get_editor_property(name) != value:
                    visit.set_editor_property(name, value)
                    changed = True
            if identity in {'E', 'H', 'J'} and not visit.get_editor_property('IsPlaceholderContent'):
                visit.set_editor_property('IsPlaceholderContent', True)
                changed = True
            if changed:
                save(visit)
            REPORT['visits'].append({'id': key, 'day': day_number, 'order': order,
                                     'class': actor.get_class().get_path_name(), 'montages': actual})
        assert ordered and len(ordered) == (3 if day_number == 5 else 2)
        day.set_editor_property('Visits', ordered)
        save(day)
    assert len(REPORT['visits']) == 11
    assert str(week.get_editor_property('FinalStoryEventID')) == 'FinalStoryEvent'
    week.set_editor_property('Days', existing[:5])
    save(week)

if __name__ == '__main__':
    try:
        migrate_copy(unreal.load_asset(FLOW))
        update_widget_defaults()
        migrate_schedule()
        REPORT['pass'] = True
    except Exception:
        REPORT['fatal'] = traceback.format_exc()
        raise
    finally:
        REPORT['complete'] = True
        Path(os.environ['MVP_RESULT']).write_text(json.dumps(REPORT, ensure_ascii=False, indent=2), encoding='utf-8')
