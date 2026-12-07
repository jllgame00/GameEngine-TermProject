"""Connect listening choices and the customer camera to the existing completion and BGM chain."""
import json
import os
from pathlib import Path
import sys
import traceback

import unreal

sys.path.insert(0, str(Path(unreal.Paths.project_dir()) / 'Scripts/Unreal'))
from narrative_graph_helpers import *

BASE = '/Game/RecordShop/'
FLOW = BASE + 'Core/Flow/BP_GameFlowManager'
FC = FLOW + '.BP_GameFlowManager_C'
TT = BASE + 'Interaction/Actors/BP_Turntable'
TC = TT + '.BP_Turntable_C'
UI = BASE + 'UI/Listening/WBP_Listening'
UC = UI + '.WBP_Listening_C'
CC = BASE + 'Characters/Customers/Common/BP_Customer.BP_Customer_C'
GS = '/Script/Engine.GameplayStatics.'
PC = '/Script/Engine.PlayerController.'
UMG = '/Script/UMG.Widget.'


def graph(bp, name):
    return G.get_graph_editor_by_name(bp, name)


def flow_call(g, end, name, **args):
    return own(g, end, FC, name, **args)


def player(g):
    return pin(call(g, GS + 'GetPlayerController'), 'ReturnValue', True)


def pawn(g):
    return pin(call(g, GS + 'GetPlayerPawn'), 'ReturnValue', True)


def remove(g, end, widget):
    present, absent = valid(g, widget, end)
    removed = invoke(g, present, UMG + 'RemoveFromParent', self=widget)[0]
    join = g.add_branch_node()
    val(pin(join, 'Condition'), 'true')
    for prev in (removed, absent):
        link(prev, join.find_execute_pin())
    return pin(join, 'then', True)


def bind(g, end, widget, signal, event):
    node = action(g, 'Bind Event to ' + signal, [widget], unreal.load_class(None, UC))
    link(widget, pin(node, 'self'))
    link(pin(event, 'OutputDelegate', True), pin(node, 'Delegate'))
    link(end, node.find_execute_pin())
    return node.find_then_pin()


def build(bp, tt):
    bool_type = L.get_basic_type_by_name('bool')
    widget_type = L.get_object_reference_type(unreal.load_class(None, UC))
    for name, kind in [('ListeningWidgetRef', widget_type),
                       ('ListenThroughRequested', bool_type), ('ListeningEndRequested', bool_type)]:
        assert L.add_member_variable(bp, name, kind)
    names = ('CloseListeningPresentation', 'SelectFullListening', 'AutoEndListening')
    for name in names:
        function(bp, name)
    event = evgraph(bp)
    show = event.add_custom_event_node('ShowListeningPresentation')
    full = event.add_custom_event_node('RequestFullListening')
    skip = event.add_custom_event_node('RequestFinishListening')
    assert L.compile_blueprint(bp)

    g = graph(bp, 'CloseListeningPresentation')
    end, _ = valid(g, get(g, 'ListeningWidgetRef'), g.find_graph_entry_pin())
    end = invoke(g, end, UMG + 'RemoveFromParent', self=get(g, 'ListeningWidgetRef'))[0]
    end = assign(g, end, 'ListeningWidgetRef', 'None')
    end = clear_timer(g, end, 'AutoEndListening')
    invoke(g, end, '/Script/Engine.Actor.SetActorHiddenInGame', self=pawn(g), bNewHidden='false')

    g = graph(bp, 'SelectFullListening')
    end = check(g, g.find_graph_entry_pin(), calc(g, 'Not_PreBool', A=get(g, 'ListeningEndRequested')))
    end = check(g, end, calc(g, 'Not_PreBool', A=get(g, 'ListenThroughRequested')))
    end, _ = valid(g, get(g, 'ListeningWidgetRef'), end)
    end = assign(g, end, 'ListenThroughRequested', 'true')
    end = clear_timer(g, end, 'AutoEndListening')
    own(g, end, UC, 'SetListeningFullTrack', self=get(g, 'ListeningWidgetRef'))

    g = graph(bp, 'AutoEndListening')
    end = check(g, g.find_graph_entry_pin(), calc(g, 'Not_PreBool', A=get(g, 'ListenThroughRequested')))
    flow_call(g, end, 'EndListeningWindow')

    g = graph(bp, 'EndListeningWindow')
    stop = byname(g, 'K2Node_CallFunction_1')
    previous, = stop.find_execute_pin().list_connected_pins()
    next_node, = stop.find_then_pin().list_connected_pins()
    g.remove_nodes([stop])
    end = check(g, previous, calc(g, 'Not_PreBool', A=get(g, 'ListeningEndRequested')))
    end = assign(g, end, 'ListeningEndRequested', 'true')
    end = clear_timer(g, end, 'AutoEndListening')
    link(end, next_node)

    g = graph(bp, 'StartListeningWindow')
    timer_node = byname(g, 'K2Node_CallFunction_1')
    assert pin(timer_node, 'FunctionName').get_pin_value() == 'EndListeningWindow'
    val(pin(timer_node, 'FunctionName'), 'AutoEndListening')
    previous, = timer_node.find_execute_pin().list_connected_pins()
    previous.break_pin_links()
    end = assign(g, previous, 'ListenThroughRequested', 'false')
    end = assign(g, end, 'ListeningEndRequested', 'false')
    link(end, timer_node.find_execute_pin())
    customer_animation = byname(g, 'K2Node_CallFunction_3')
    assert str(customer_animation.get_node_title()).replace(' ', '') == 'StartCustomerListening'
    flow_call(g, customer_animation.find_then_pin(), 'ShowListeningPresentation')

    end = show.find_then_pin()
    table = get(event, 'TurntableRef')
    end, _ = valid(event, table, end)
    old_panel = field(event, table, 'PhysicalPanel', TC)
    end = remove(event, end, old_panel)
    end = own(event, end, TC, 'EndPhysicalSession', self=table)
    record = field(event, table, 'CurrentRecord', TC)
    record_parts = action(event, 'Break ST Record Data', [record])
    link(record, pin(record_parts, 'ST_RecordData'))
    make = action(event, 'Create Widget')
    val(pin(make, 'Class'), UC)
    link(player(event), pin(make, 'OwningPlayer'))
    link(end, make.find_execute_pin())
    created = pin(make, 'ReturnValue', True)
    end = assign(event, make.find_then_pin(), 'ListeningWidgetRef', created)
    end, _ = valid(event, get(event, 'ListeningWidgetRef'), end)
    widget = get(event, 'ListeningWidgetRef')
    end = own(event, end, UC, 'SetListeningTitle', self=widget, Title=struct_field(record_parts, 'Title'))
    end = bind(event, end, widget, 'OnListenThrough', full)
    end = bind(event, end, widget, 'OnFinishListening', skip)
    end = invoke(event, end, '/Script/UMG.UserWidget.AddToViewport', self=widget, ZOrder=12)[0]
    modal = call(event, FC + ':SetGameplayModalInput')
    link(widget, pin(modal, 'Widget'))
    val(pin(modal, 'Locked'), 'true')
    link(end, modal.find_execute_pin())
    initial_button = field(event, widget, 'ListenThrough', UC)
    end = invoke(event, modal.find_then_pin(), '/Script/UMG.WidgetBlueprintLibrary.SetInputMode_UIOnlyEx',
                 PlayerController=player(event), InWidgetToFocus=initial_button,
                 bFlushInput='false')[0]
    end = invoke(event, end, UMG + 'SetKeyboardFocus', self=initial_button)[0]
    end = invoke(event, end, '/Script/Engine.Actor.SetActorHiddenInGame', self=pawn(event), bNewHidden='true')[0]
    camera = get(event, 'DialogueCamera')
    end, _ = valid(event, camera, end)
    invoke(event, end, PC + 'SetViewTargetWithBlend', self=player(event), NewViewTarget=camera, BlendTime=0.25)
    flow_call(event, full.find_then_pin(), 'SelectFullListening')
    flow_call(event, skip.find_then_pin(), 'EndListeningWindow')
    for node, dy in ((show, 0), (full, 330), (skip, 650)):
        node.set_node_pos(unreal.IntPoint(1000, 6700 + dy))

    previous = byname(event, 'K2Node_CallFunction_75')
    assert str(previous.get_node_title()).replace(' ', '') == 'StopCustomerListening'
    splice(previous.find_then_pin(), call(event, FC + ':CloseListeningPresentation'))
    close = graph(bp, 'CloseRecordShopInteractionModals')
    splice(close.find_graph_entry_pin(), call(close, FC + ':CloseListeningPresentation'))

    # Standalone Turntable probes have no active GameFlow Listening state.
    # The live path, including natural audio EOF, uses the same guarded finish as Skip and timeout.
    g = evgraph(tt)
    sound_done = byname(g, 'K2Node_CustomEvent_0')
    prev = sound_done.find_then_pin()
    fallback, = prev.list_connected_pins()
    prev.break_pin_links()
    end, flow = invoke(g, prev, GS + 'GetActorOfClass', ActorClass=FC)
    ref = pin(flow, 'ReturnValue', True)
    end, absent = valid(g, ref, end)
    listening, otherwise = branch(g, end, calc(g, 'EqualEqual_ByteByte', A=field(g, ref, 'CurrentState', FC), B=4))
    own(g, listening, FC, 'EndListeningWindow', self=ref)
    for pin_out in (absent, otherwise):
        link(pin_out, fallback)

    for name in names:
        layout(graph(bp, name))


r = {'complete': False, 'pass': False, 'saved': []}
try:
    unreal.InternationalizationLibrary.set_current_language('en', False)
    flow = unreal.load_asset(FLOW)
    tt = unreal.load_asset(TT)
    assert 'ListeningWidgetRef' not in list(map(str, L.list_member_variable_names(flow, False)))
    build(flow, tt)
    assert L.compile_blueprint(flow)
    assert L.compile_blueprint(tt)
    for asset in (flow, tt):
        assert unreal.EditorAssetLibrary.save_loaded_asset(asset, False)
        r['saved'].append(asset.get_path_name())
    r['pass'] = True
except Exception:
    r['fatal'] = traceback.format_exc()
r['complete'] = True
Path(os.environ['MVP_RESULT']).write_text(json.dumps(r, indent=2), encoding='utf8')
