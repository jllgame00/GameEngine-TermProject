"""Install mesh-driven controls on the current Turntable, preserving its action and access graphs."""
import json
import math
import os
from pathlib import Path
import sys
import traceback

import unreal

sys.path.insert(0, str(Path(unreal.Paths.project_dir()) / 'Scripts/Unreal'))
from narrative_graph_helpers import *

BASE = '/Game/RecordShop/'
TT = BASE + 'Interaction/Actors/BP_Turntable'
TC = TT + '.BP_Turntable_C'
PANEL = BASE + 'UI/Turntable/WBP_Turntable.WBP_Turntable_C'
PC = '/Script/Engine.PlayerController'
SCENE = '/Script/Engine.SceneComponent.'
PRIMITIVE = '/Script/Engine.PrimitiveComponent.'
WIDGET = '/Script/UMG.Widget.'
WIDGET_BP = '/Script/UMG.WidgetBlueprintLibrary.'
GS = '/Script/Engine.GameplayStatics.'
IT = L.get_basic_type_by_name('int')
BT = L.get_basic_type_by_name('bool')

PARTS = (
    ('Lid', (0, -20, 35), '덮개를 누르세요.', 'OpenLid'),
    ('Base', (-6, 0, 31), '플래터에 음반을 올리세요.', 'PlaceRecord'),
    ('RPMKnob', (34, -27, 34), '속도 노브를 좌우로 끄세요.  33 · 45 · 78', 'BeginRPMGrab'),
    ('Tonearm', (28, -5, 28), '톤암을 누르세요.', 'MoveTonearm'),
    ('PlaySwitch', (33, 24, 26), '재생 버튼을 누르세요.', 'PressPhysicalPlay'),
)


def position(xyz):
    return ', '.join(map(str, xyz))


def comparison(graph, value, other):
    n = call(graph, '/Script/Engine.KismetMathLibrary.EqualEqual_IntInt')
    link(value, pin(n, 'A'))
    val(pin(n, 'B'), other)
    return pin(n, 'ReturnValue', True)


def player(graph):
    return pin(call(graph, GS + 'GetPlayerController'), 'ReturnValue', True)


def change_controller(graph, previous, name, value):
    n = graph.add_set_member_variable_node(name, PC)
    assert n, name
    link(player(graph), pin(n, 'self'))
    val(pin(n, name), value)
    link(previous, n.find_execute_pin())
    return n.find_then_pin()


def set_scene(graph, previous, name, method, **args):
    return invoke(graph, previous, SCENE + method, self=get(graph, name), **args)[0]


def local_call(graph, previous, name, **kwargs):
    return own(graph, previous, TC, name, **kwargs)


def make_components(bp):
    sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    handles = {}
    objects = {}
    for handle in sub.k2_gather_subobject_data_for_blueprint(bp):
        ob = lib.get_object(lib.get_data(handle))
        if ob:
            name = ob.get_name().removesuffix('_GEN_VARIABLE')
            handles[name], objects[name] = handle, ob
    root = handles['DefaultSceneRoot']

    def component(name, cls_type, loc, scale=(1, 1, 1), rotation=(0, 0, 0), parent=root):
        args = unreal.AddNewSubobjectParams(parent_handle=parent, new_class=cls_type,
                                           blueprint_context=bp)
        handle, error = sub.add_new_subobject(args)
        assert not str(error), (name, error)
        assert sub.rename_subobject(handle, name), name
        obj = lib.get_object(lib.get_data(handle))
        assert obj
        obj.set_editor_property('relative_location', unreal.Vector(*loc))
        obj.set_editor_property('relative_scale3d', unreal.Vector(*scale))
        obj.set_editor_property('relative_rotation', unreal.Rotator(pitch=rotation[0], yaw=rotation[1], roll=rotation[2]))
        objects[name], handles[name] = obj, handle
        return obj

    art = BASE + 'Art/Environment/'
    if 'RPMMark33' not in objects:
        for rpm, degrees in [(33, -70), (45, 0), (78, 70)]:
            angle = math.radians(degrees)
            mark = component(f'RPMMark{rpm}', unreal.TextRenderComponent,
                             (34 + 8.3 * math.cos(angle), -27 + 8.3 * math.sin(angle), 23),
                             rotation=(90, -90, 0))
            mark.set_editor_property('horizontal_alignment', unreal.HorizTextAligment.EHTA_CENTER)
            mark.set_editor_property('vertical_alignment', unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            mark.set_text(str(rpm))
            mark.set_world_size(1.9)
            mark.set_text_render_color(unreal.Color(240, 224, 187, 255))

    # An already authored table can receive the dial without rebuilding its event graph.
    if 'RPMKnob' in objects:
        objects['RPMKnob'].set_material(0, unreal.load_asset(art + 'Exterior/Materials/MI_Ext_DarkMetal'))
        objects['PlaySwitch'].set_material(0, unreal.load_asset(art + 'ListeningBar/Materials/M_Shop_Brass'))
        return objects

    camera = component('PhysicalCamera', unreal.CameraComponent, (0, -100, 119))
    aim = unreal.MathLibrary.find_look_at_rotation(unreal.Vector(0, -100, 119), unreal.Vector(0, 0, 25))
    camera.set_editor_property('relative_rotation', aim)
    camera.set_editor_property('field_of_view', 62.0)
    rpm_camera = component('RPMCloseupCamera', unreal.CameraComponent, (16, -59, 76))
    aim = unreal.MathLibrary.find_look_at_rotation(unreal.Vector(16, -59, 76), unreal.Vector(33, -25, 24))
    rpm_camera.set_editor_property('relative_rotation', aim)
    rpm_camera.set_editor_property('field_of_view', 44.0)
    rpm_camera.set_editor_property('auto_activate', False)

    glow = unreal.load_asset(art + 'Exterior/Materials/MI_Ext_LampGlow')
    cylinder = unreal.load_asset('/Engine/BasicShapes/Cylinder')
    cube = unreal.load_asset('/Engine/BasicShapes/Cube')
    sphere = unreal.load_asset('/Engine/BasicShapes/Sphere')
    knob = component('RPMKnob', unreal.StaticMeshComponent, (34, -27, 25), (.106, .106, .067))
    knob.set_static_mesh(cylinder)
    knob.set_material(0, unreal.load_asset(art + 'Exterior/Materials/MI_Ext_DarkMetal'))
    pointer = component('RPMPointer', unreal.StaticMeshComponent, (24, 0, 54), (.36, .085, .085), parent=handles['RPMKnob'])
    pointer.set_static_mesh(cube)
    pointer.set_material(0, glow)
    play = component('PlaySwitch', unreal.StaticMeshComponent, (33, 24, 24), (.084, .084, .034))
    play.set_static_mesh(cylinder)
    play.set_material(0, unreal.load_asset(art + 'ListeningBar/Materials/M_Shop_Brass'))
    marker = component('PhysicalMarker', unreal.StaticMeshComponent, (0, -20, 35), (.047, .047, .047))
    marker.set_static_mesh(sphere)
    marker.set_material(0, glow)
    marker.set_editor_property('visible', False)
    for name in ('RPMPointer', 'PhysicalMarker', *(p[0] for p in PARTS)):
        obj = objects[name]
        obj.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE)
        obj.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY, unreal.CollisionResponseType.ECR_BLOCK)
        obj.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        obj.set_editor_property('generate_overlap_events', False)
    return objects


def set_collision(graph, previous, part, enabled):
    return invoke(graph, previous, PRIMITIVE + 'SetCollisionEnabled', self=get(graph, part),
                  NewType='QueryOnly' if enabled else 'NoCollision')[0]


def set_marker(graph, previous, visible):
    return set_scene(graph, previous, 'PhysicalMarker', 'SetVisibility', bNewVisibility=str(visible).lower())


def assert_owner(graph, end, step=None):
    end = check(graph, end, get(graph, 'PhysicalSession'))
    end = check(graph, end, get(graph, 'HasRecord'))
    end = check(graph, end, get(graph, 'OwnerContactReady'))
    end = check(graph, end, calc(graph, 'Not_PreBool', A=get(graph, 'PlaybackRequested')))
    panel = get(graph, 'PhysicalPanel')
    end, _ = valid(graph, panel, end)
    node = call(graph, WIDGET + 'IsInViewport')
    link(panel, pin(node, 'self'))
    end = check(graph, end, pin(node, 'ReturnValue', True))
    if step is not None:
        end = check(graph, end, comparison(graph, get(graph, 'TurntableStep'), step))
    return end


def text(graph, end, value):
    return own(graph, end, PANEL, 'SetPhysicalHint', self=get(graph, 'PhysicalPanel'), Hint=value)


def camera(graph, end, zoom):
    end = invoke(graph, end, '/Script/Engine.ActorComponent.SetActive',
                 self=get(graph, 'RPMCloseupCamera'), bNewActive=str(zoom).lower(), bReset='true')[0]
    return invoke(graph, end, '/Script/Engine.ActorComponent.SetActive',
                  self=get(graph, 'PhysicalCamera'), bNewActive=str(not zoom).lower(), bReset='true')[0]


def preview_rpm(graph, end, option):
    angle = call(graph, '/Script/Engine.KismetMathLibrary.MakeRotator')
    link(option, pin(angle, 'Yaw'))
    return set_scene(graph, end, 'RPMKnob', 'K2_SetRelativeRotation',
                     NewRotation=pin(angle, 'ReturnValue', True), bSweep='false', bTeleport='true')


def show_blocked_approach(graph, end):
    end = check(graph, end, calc(graph, 'Not_PreBool', A=get(graph, 'OwnerAlignmentActive')))
    end = check(graph, end, comparison(graph, get(graph, 'ShownPhysicalStep'), -1))
    end = assign(graph, end, 'ShownPhysicalStep', -2)
    text(graph, end, '조작 위치에 닿지 않습니다.  Esc로 닫고 앞에서 다시 시도하세요.')


def owner_head(graph, end, hidden):
    character = pin(call(graph, GS + 'GetPlayerCharacter'), 'ReturnValue', True)
    end, _ = valid(graph, character, end)
    mesh = field(graph, character, 'Mesh', '/Script/Engine.Character')
    method = 'HideBoneByName' if hidden else 'UnHideBoneByName'
    args = {'BoneName': 'Head'}
    if hidden:
        args['PhysBodyOption'] = 'PBO_None'
    return invoke(graph, end, '/Script/Engine.SkinnedMeshComponent.' + method, self=mesh, **args)[0]


def when_gesture_done(graph, end):
    return check(graph, end, calc(graph, 'LessEqual_DoubleDouble',
                                  A=get(graph, 'OwnerMontageRemaining'), B=.001))


def build_part_controls(bp):
    g = fn(bp, 'SetPhysicalStep')
    end = when_gesture_done(g, assert_owner(g, g.find_graph_entry_pin()))
    end = owner_head(g, end, True)
    step = get(g, 'TurntableStep')
    end = assign(g, end, 'ShownPhysicalStep', step)
    end = set_marker(g, end, False)
    for part, *_ in PARTS:
        end = set_collision(g, end, part, False)
    for idx, (part, marker, hint, _) in enumerate(PARTS):
        target, end = branch(g, end, comparison(g, step, idx))
        target = set_collision(g, target, part, True)
        target = set_scene(g, target, 'PhysicalMarker', 'K2_SetRelativeLocation',
                           NewLocation=position(marker), bSweep='false', bTeleport='true')
        target = set_marker(g, target, True)
        caption = hint + '  Esc 닫기'
        if idx in (3, 4):
            rpm = calc(g, 'Conv_IntToString', InInt=get(g, 'SelectedRPM'))
            string = calc(g, 'Concat_StrStr', A=rpm, B=' RPM  ·  ' + caption)
            conversion = call(g, '/Script/Engine.KismetTextLibrary.Conv_StringToText')
            link(string, pin(conversion, 'InString'))
            caption = pin(conversion, 'ReturnValue', True)
        text(g, target, caption)

    g = fn(bp, 'ClickPhysicalPart')
    end = when_gesture_done(g, assert_owner(g, g.find_graph_entry_pin()))
    part = param(g, 'Part', IT)
    compare = call(g, '/Script/Engine.KismetMathLibrary.EqualEqual_IntInt')
    link(get(g, 'TurntableStep'), pin(compare, 'A'))
    link(part, pin(compare, 'B'))
    end = check(g, end, pin(compare, 'ReturnValue', True))
    visible = calc(g, 'EqualEqual_IntInt', A=get(g, 'ShownPhysicalStep'), B=part)
    end = check(g, end, visible)
    animation_hints = {0: '덮개 여는 중', 1: '음반 놓는 중', 3: '톤암 내리는 중'}
    for i, (part_name, _, _, name) in enumerate(PARTS):
        picked, end = branch(g, end, comparison(g, part, i))
        if i in animation_hints:
            picked = set_collision(g, set_marker(g, picked, False), part_name, False)
            picked = text(g, picked, animation_hints[i] + '  ·  Esc 닫기')
            picked = invoke(g, picked, GS + 'PlaySound2D',
                            Sound=BASE + 'Audio/SFX/S_TurntableControl.S_TurntableControl')[0]
        local_call(g, picked, name)


def build_session_start(bp, panel_type):
    g = fn(bp, 'StartPhysicalSession')
    end = assign(g, g.find_graph_entry_pin(), 'PhysicalPanel', param(g, 'Panel', panel_type))
    end = assign(g, end, 'PhysicalSession', 'true')
    end = assign(g, end, 'ShownPhysicalStep', -1)
    end = assign(g, end, 'RPMGrabbed', 'false')
    end = change_controller(g, end, 'bEnableClickEvents', 'true')
    end = change_controller(g, end, 'bEnableMouseOverEvents', 'true')
    end = camera(g, end, False)
    end = set_scene(g, end, 'PlaySwitch', 'K2_SetRelativeLocation',
                    NewLocation=position((33, 24, 24)), bSweep='false', bTeleport='true')
    text(g, end, '턴테이블 앞으로 이동 중입니다.  Esc 닫기')
    layout(g)


def build_graphs(bp, components):
    real = L.get_member_variable_type(bp, 'TonearmMotionAlpha')
    panel_type = L.get_object_reference_type(unreal.load_class(None, PANEL))
    for name, kind in [('PhysicalPanel', panel_type), ('PhysicalSession', BT),
                       ('RPMGrabbed', BT), ('RPMScreenStart', real), ('RPMPreviewAngle', real),
                       ('ShownPhysicalStep', IT)]:
        assert L.add_member_variable(bp, name, kind)
    names = ('StartPhysicalSession', 'EndPhysicalSession', 'TickPhysicalSession',
             'SetPhysicalStep', 'ClickPhysicalPart', 'BeginRPMGrab',
             'PreviewPhysicalRPM', 'ReleasePhysicalRPM', 'PressPhysicalPlay', 'SetPhysicalHover')
    for name in names:
        g = function(bp, name)
        if name == 'StartPhysicalSession':
            param(g, 'Panel', panel_type)
        elif name == 'ClickPhysicalPart':
            param(g, 'Part', IT)
        elif name == 'SetPhysicalHover':
            param(g, 'Hover', BT)
    assert L.compile_blueprint(bp)

    build_session_start(bp, panel_type)

    g = G.get_graph_editor_by_name(bp, 'EndPhysicalSession')
    end = check(g, g.find_graph_entry_pin(), get(g, 'PhysicalSession'))
    end = assign(g, end, 'PhysicalSession', 'false')
    end = assign(g, end, 'PhysicalPanel', 'None')
    end = assign(g, end, 'RPMGrabbed', 'false')
    end = change_controller(g, end, 'bEnableClickEvents', 'false')
    end = change_controller(g, end, 'bEnableMouseOverEvents', 'false')
    end = change_controller(g, end, 'CurrentMouseCursor', 'Default')
    end = camera(g, set_marker(g, end, False), False)
    for part, *_ in PARTS:
        end = set_collision(g, end, part, False)

    owner_head(g, end, False)

    build_part_controls(bp)

    g = G.get_graph_editor_by_name(bp, 'SetPhysicalHover')
    end = assert_owner(g, g.find_graph_entry_pin())
    hovered, other = branch(g, end, param(g, 'Hover', BT))
    for origin, cursor, size in [(hovered, 'Hand', .075), (other, 'Default', .047)]:
        origin = change_controller(g, origin, 'CurrentMouseCursor', cursor)
        set_scene(g, origin, 'PhysicalMarker', 'SetRelativeScale3D', NewScale3D=position((size,) * 3))

    g = G.get_graph_editor_by_name(bp, 'BeginRPMGrab')
    end = assert_owner(g, g.find_graph_entry_pin(), 2)
    m = call(g, PC + '.GetMousePosition')
    link(player(g), pin(m, 'self'))
    end = check(g, end, pin(m, 'ReturnValue', True))
    end = assign(g, end, 'RPMScreenStart', pin(m, 'LocationX', True))
    end = assign(g, end, 'RPMGrabbed', 'true')
    end = camera(g, end, True)
    end = set_marker(g, end, False)
    text(g, end, '왼쪽 33   가운데 45   오른쪽 78  ·  놓아서 선택')

    g = G.get_graph_editor_by_name(bp, 'PreviewPhysicalRPM')
    end = check(g, g.find_graph_entry_pin(), get(g, 'RPMGrabbed'))
    m = call(g, PC + '.GetMousePosition')
    link(player(g), pin(m, 'self'))
    end = check(g, end, pin(m, 'ReturnValue', True))
    delta = calc(g, 'Subtract_DoubleDouble', A=pin(m, 'LocationX', True), B=get(g, 'RPMScreenStart'))
    angle = calc(g, 'MapRangeClamped', Value=delta, InRangeA=-135, InRangeB=135, OutRangeA=-98, OutRangeB=98)
    end = assign(g, end, 'RPMPreviewAngle', angle)
    preview_rpm(g, end, get(g, 'RPMPreviewAngle'))

    g = G.get_graph_editor_by_name(bp, 'ReleasePhysicalRPM')
    end = assert_owner(g, g.find_graph_entry_pin(), 2)
    end = check(g, end, get(g, 'RPMGrabbed'))
    end = local_call(g, end, 'PreviewPhysicalRPM')
    end = assign(g, end, 'RPMGrabbed', 'false')
    end = camera(g, end, False)
    slow, other = branch(g, end, calc(g, 'Less_DoubleDouble', A=get(g, 'RPMPreviewAngle'), B=-24))
    fast, medium = branch(g, other, calc(g, 'Greater_DoubleDouble', A=get(g, 'RPMPreviewAngle'), B=24))
    for origin, rpm, angle in [(slow, 33, -70), (medium, 45, 0), (fast, 78, 70)]:
        node = call(g, '/Script/Engine.KismetMathLibrary.MakeRotator')
        val(pin(node, 'Yaw'), angle)
        origin = set_scene(g, origin, 'RPMKnob', 'K2_SetRelativeRotation',
                           NewRotation=pin(node, 'ReturnValue', True), bSweep='false', bTeleport='true')
        origin = local_call(g, origin, 'SelectRPM' + str(rpm))
        text(g, origin, f'{rpm} RPM으로 맞췄습니다.')

    g = G.get_graph_editor_by_name(bp, 'PressPhysicalPlay')
    end = set_scene(g, g.find_graph_entry_pin(), 'PlaySwitch', 'K2_SetRelativeLocation',
                    NewLocation=position((33, 24, 22.8)), bSweep='false', bTeleport='true')
    end = set_marker(g, end, False)
    local_call(g, end, 'PlayRecord')

    g = G.get_graph_editor_by_name(bp, 'TickPhysicalSession')
    end = check(g, g.find_graph_entry_pin(), get(g, 'PhysicalSession'))
    panel = get(g, 'PhysicalPanel')
    valid_panel, invalid = valid(g, panel, end)
    local_call(g, invalid, 'EndPhysicalSession')
    in_viewport = call(g, WIDGET + 'IsInViewport')
    link(panel, pin(in_viewport, 'self'))
    end, invalid = branch(g, valid_panel, pin(in_viewport, 'ReturnValue', True))
    local_call(g, invalid, 'EndPhysicalSession')
    end, unready = branch(g, end, get(g, 'OwnerContactReady'))
    show_blocked_approach(g, unready)
    dragging, still = branch(g, end, get(g, 'RPMGrabbed'))
    key = call(g, PC + '.IsInputKeyDown')
    link(player(g), pin(key, 'self'))
    val(pin(key, 'Key'), 'LeftMouseButton')
    held, released = branch(g, dragging, pin(key, 'ReturnValue', True))
    local_call(g, held, 'PreviewPhysicalRPM')
    local_call(g, released, 'ReleasePhysicalRPM')
    cmp = call(g, '/Script/Engine.KismetMathLibrary.EqualEqual_IntInt')
    link(get(g, 'TurntableStep'), pin(cmp, 'A'))
    link(get(g, 'ShownPhysicalStep'), pin(cmp, 'B'))
    _, changed = branch(g, still, pin(cmp, 'ReturnValue', True))
    local_call(g, changed, 'SetPhysicalStep')

    for name in names:
        layout(G.get_graph_editor_by_name(bp, name))
    assert L.compile_blueprint(bp)
    g = evgraph(bp)
    for index, (part, _, _, _) in enumerate(PARTS):
        for event, method, params in [('OnClicked', 'ClickPhysicalPart', {'Part': index}),
                                      ('OnBeginCursorOver', 'SetPhysicalHover', {'Hover': 'true'}),
                                      ('OnEndCursorOver', 'SetPhysicalHover', {'Hover': 'false'})]:
            signal = g.add_component_bound_event_node(components[part], event)
            assert signal, (part, event)
            local_call(g, signal.find_then_pin(), method, **params)
    n = g.add_component_bound_event_node(components['RPMKnob'], 'OnReleased')
    assert n
    local_call(g, n.find_then_pin(), 'ReleasePhysicalRPM')
    splice(byname(g, 'K2Node_CallFunction_8').find_then_pin(), call(g, TC + ':TickPhysicalSession'))
    creation = byname(g, 'K2Node_CreateWidget_2')
    modal = byname(g, 'K2Node_CallFunction_30')
    previous, = modal.find_execute_pin().list_connected_pins()
    following, = modal.find_then_pin().list_connected_pins()
    g.remove_nodes([modal])
    created = pin(creation, 'ReturnValue', True)
    end = local_call(g, previous, 'StartPhysicalSession', Panel=created)
    end = invoke(g, end, WIDGET_BP + 'SetInputMode_GameAndUIEx',
                 PlayerController=player(g), InWidgetToFocus=created,
                 bHideCursorDuringCapture='false', bFlushInput='false')[0]
    link(end, following)
    view = byname(g, 'K2Node_CallFunction_18')
    view_pin = pin(view, 'NewViewTarget')
    view_pin.break_pin_links()
    link(selfref(g), view_pin)


result = {'complete': False, 'pass': False}
try:
    unreal.InternationalizationLibrary.set_current_language('en', False)
    bp = unreal.load_asset(TT)
    already_installed = 'PhysicalSession' in set(map(str, L.list_member_variable_names(bp, False)))
    components = make_components(bp)
    if already_installed:
        tick = G.get_graph_editor_by_name(bp, 'TickPhysicalSession')
        ready, = [n for n in tick.list_all_nodes() if str(n.get_node_title()) == 'Get OwnerContactReady']
        condition, = pin(ready, 'OwnerContactReady', True).list_connected_pins()
        unready = pin(condition.get_owning_node(), 'else', True)
        if not unready.list_connected_pins():
            show_blocked_approach(tick, unready)
            layout(tick)
        build_part_controls(bp)
        build_session_start(bp, L.get_object_reference_type(unreal.load_class(None, PANEL)))
        graph = G.get_graph_editor_by_name(bp, 'EndPhysicalSession')
        if not any('unhidebonebyname' in str(n.get_node_title()).replace(' ', '').lower()
                   for n in graph.list_all_nodes()):
            endpoint, = [n.find_then_pin() for n in graph.list_all_nodes() if n.find_then_pin().is_valid()
                         and 'SetCollisionEnabled' == str(n.get_node_title()).replace(' ', '') and not n.find_then_pin().list_connected_pins()]
            owner_head(graph, endpoint, False)
            layout(graph)
        release = G.get_graph_editor_by_name(bp, 'ReleasePhysicalRPM')
        if not any('SetPhysicalHint' in str(n.get_node_title()).replace(' ', '') for n in release.list_all_nodes()):
            for rpm in (33, 45, 78):
                select, = [n for n in release.list_all_nodes() if str(n.get_node_title()).replace(' ', '') == f'SelectRPM{rpm}']
                text(release, select.find_then_pin(), f'{rpm} RPM으로 맞췄습니다.')
            layout(release)
        for name in ('SetPhysicalStep','ClickPhysicalPart'):
            layout(G.get_graph_editor_by_name(bp, name))
    else:
        build_graphs(bp, components)
    assert L.compile_blueprint(bp)
    assert unreal.EditorAssetLibrary.save_loaded_asset(bp, False)
    result['pass'] = True
except Exception:
    result['fatal'] = traceback.format_exc()
result['complete'] = True
Path(os.environ['MVP_RESULT']).write_text(json.dumps(result, indent=2), encoding='utf8')
