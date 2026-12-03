"""Rendered fixture for the live mesh-click delegates and the real cursor trace."""
from pathlib import Path
import time

import unreal


PARTS = ('Lid', 'Base', 'RPMKnob', 'Tonearm', 'PlaySwitch')
TARGETS = ((-42, 0, 15.6), (-6, 0, 22), (0, 0, 50), (-10, 8, -2), (0, 0, 50))
LISTENING = '/Game/RecordShop/UI/Listening/WBP_Listening.WBP_Listening_C'
VISIBILITY = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1


def wait_for(predicate, label, timeout=12):
    deadline = time.monotonic() + timeout
    while not predicate():
        assert time.monotonic() < deadline, label
        yield


def shot(world, path):
    unreal.SystemLibrary.execute_console_command(world, 'Shot showui filename="' + str(path) + '" -nosuffix')
    for _ in range(4):
        yield


def mouse_key():
    key = unreal.Key()
    key.import_text('LeftMouseButton')
    return key


def owner_frame(pc, in_motion=False):
    pawn = unreal.GameplayStatics.get_player_pawn(pc, 0)
    mesh = pawn.get_component_by_class(unreal.SkeletalMeshComponent)
    assert not pawn.get_editor_property('hidden') and mesh.is_visible()
    assert not mesh.get_editor_property('hidden_in_game')
    width, height = pc.get_viewport_size()
    pixels = {}
    for bone in ('Head', 'Neck', 'LeftHand', 'RightHand'):
        assert mesh.get_bone_index(bone) >= 0 and not mesh.is_bone_hidden_by_name(bone), bone
        point = pc.project_world_location_to_screen(mesh.get_socket_location(bone), False)
        if point is None and not in_motion and bone.endswith('Hand'):
            pixels[bone] = None
            continue
        assert point is not None, bone
        if isinstance(point, tuple):
            point = next(value for value in point if isinstance(value, unreal.Vector2D))
        if in_motion or not bone.endswith('Hand'):
            assert 0 < point.x < width and 0 < point.y < height, (bone, point, width, height)
        pixels[bone] = [round(point.x, 1), round(point.y, 1)]
    return pixels


def component_hit(pc, component, local):
    transform = component.get_world_transform()
    for dx, dy in [(0, 0), (2, 0), (-2, 0), (0, 2), (0, -2), (5, 0), (-5, 0),
                   (0, 5), (0, -5), (0, 16), (-8, -8), (-8, 5)]:
        point = unreal.MathLibrary.transform_location(transform, unreal.Vector(local[0] + dx, local[1] + dy, local[2]))
        projected = pc.project_world_location_to_screen(point, False)
        if projected is None:
            continue
        if isinstance(projected, tuple):
            projected = next(value for value in projected if isinstance(value, unreal.Vector2D))
        pixel = (round(projected.x), round(projected.y))
        width, height = pc.get_viewport_size()
        if not (0 <= pixel[0] < width and 0 <= pixel[1] < height):
            continue
        pc.set_mouse_location(*pixel)
        result = pc.get_hit_result_under_cursor_by_channel(VISIBILITY, True)
        if isinstance(result, tuple):
            result = next((value for value in result if isinstance(value, unreal.HitResult)), None)
        if result:
            hit_path = result.export_text()
            if component.get_path_name() in hit_path:
                return pixel
    raise AssertionError(('Cursor trace missed live collision', component.get_name(),
                          str(pc.get_view_target()), result.export_text() if result else None))


def use_physical_part(world, pc, table, index, rpm=33, capture=None):
    name, target = PARTS[index], TARGETS[index]
    part = table.get_editor_property(name)
    def stable_prompt():
        deadline = time.monotonic() + 12
        ready_frames = 0
        while ready_frames < 3:
            assert time.monotonic() < deadline, ('Contact or next prompt did not settle', name)
            ready = (table.get_editor_property('OwnerContactReady')
                     and table.get_editor_property('ShownPhysicalStep') == index
                     and table.get_editor_property('OwnerMontageRemaining') <= .001
                     and part.get_collision_enabled() != unreal.CollisionEnabled.NO_COLLISION)
            ready_frames = ready_frames + 1 if ready else 0
            if ready_frames < 3:
                yield

    yield from stable_prompt()
    prompt_pose = owner_frame(pc)
    pixel = component_hit(pc, part, target)
    key = mouse_key()
    if index == 0:
        blocked = table.get_editor_property('PlaySwitch')
        blocked.get_editor_property('on_clicked').broadcast(blocked, key)
        assert table.get_editor_property('TurntableStep') == 0
    part.get_editor_property('on_begin_cursor_over').broadcast(part)
    if capture:
        yield from shot(world, Path(str(capture) + f'-{index}-{name}.png'))
        # Set the actual geometry cursor again after the screenshot request.
        yield from stable_prompt()
        pixel = component_hit(pc, part, target)
    input_at = time.perf_counter()
    press_pose = owner_frame(pc)
    part.get_editor_property('on_clicked').broadcast(part, key)
    if name == 'RPMKnob':
        assert table.get_editor_property('RPMGrabbed')
        assert table.get_editor_property('RPMCloseupCamera').is_active()
        pc.set_mouse_location(pixel[0] + {33:-110,45:0,78:110}[rpm], pixel[1])
        part.get_editor_property('on_released').broadcast(part, key)
        assert table.get_editor_property('SelectedRPM') == rpm
        assert table.get_editor_property('PhysicalCamera').is_active()
        assert abs(part.get_editor_property('relative_rotation').yaw - {33:-70,45:0,78:70}[rpm]) < .5
    next_step = index + 1
    if table.get_editor_property('PhysicalSession'):
        yield
        action_pose = owner_frame(pc, in_motion=True) if table.get_editor_property('PhysicalSession') else None
    else:
        action_pose = None
    def snapshot():
        result = {attribute: table.get_editor_property(attribute)
                  for attribute in ('PhysicalSession', 'HasRecord', 'OwnerContactReady',
                                    'PlaybackRequested', 'OwnerMontageRemaining',
                                    'ShownPhysicalStep', 'TurntableStep')}
        panel = table.get_editor_property('PhysicalPanel')
        result['panel_in_viewport'] = bool(panel and panel.is_in_viewport())
        result['component'] = part.get_path_name()
        result['pixel'] = pixel
        return result
    if table.get_editor_property('TurntableStep') != next_step:
        unreal.log(f'PHYSICAL_PART_WAIT {name} {snapshot()}')
    try:
        yield from wait_for(lambda: table.get_editor_property('TurntableStep') == next_step, name)
    except AssertionError as error:
        raise AssertionError((name, snapshot())) from error
    state_advanced = time.perf_counter()
    if index < len(PARTS) - 1 and table.get_editor_property('OwnerMontageRemaining') > .001:
        next_part = table.get_editor_property(PARTS[next_step])
        assert next_part.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION
        next_part.get_editor_property('on_clicked').broadcast(next_part, key)
        assert table.get_editor_property('TurntableStep') == next_step, 'Animation let a rapid click skip a step'
    if index < len(PARTS) - 1:
        yield from wait_for(lambda: table.get_editor_property('ShownPhysicalStep') == next_step, name)
    return {'part': name, 'pixel': list(pixel), 'next_step': next_step,
            'owner_prompt_pixels': prompt_pose, 'owner_press_pixels': press_pose, 'owner_action_pixels': action_pose,
            'input_to_advance_seconds': state_advanced - input_at,
            'input_to_next_hint_seconds': time.perf_counter() - input_at}


def play_physical(world, pc, table, panel, rpm=33, capture=None):
    """Exercise the actual viewport trace and mesh delegates without OS input."""
    yield from wait_for(lambda: table.get_editor_property('OwnerContactReady'), 'OwnerContactReady')
    assert table.get_editor_property('PhysicalSession') and pc.get_view_target() == table
    assert table.get_editor_property('PhysicalPanel') == panel
    assert pc.get_editor_property('enable_click_events')
    mesh = unreal.GameplayStatics.get_player_pawn(world, 0).get_component_by_class(unreal.SkeletalMeshComponent)
    yield from wait_for(lambda: table.get_editor_property('ShownPhysicalStep') >= 0, 'First mesh prompt')
    steps = []
    for index in range(len(PARTS)):
        steps.append((yield from use_physical_part(world, pc, table, index, rpm, capture)))
    assert not mesh.is_bone_hidden_by_name('Head')
    return steps
