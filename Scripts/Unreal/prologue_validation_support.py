"""Shared input-driven opening checks; never edits production assets/state."""
import time
import unreal
UI = '/Game/RecordShop/UI/Prologue/WBP_Prologue'

def exercise_opening(world, flow, pc, pawn, advance, capture=None):
    observations = []
    assert not flow.get_editor_property('TutorialComplete')
    assert flow.get_editor_property('PrologueStage') == 1
    pages = (
        (1, 'ShelfPresentationCamera', '부모님이 일주일 동안 가게를 비우신다. 그동안 내가 이 작은 레코드숍을 맡는다.', '메모 읽기'),
        (2, 'RecordPresentationCamera', '아직 가게 일이 익숙하지 않겠지만,\n손님의 이야기를 듣고 어울리는 음악을 골라주면 된단다.\n오늘이 첫날이야.', '가게 둘러보기'),
    )
    for stage, camera, expected, action in pages:
        panel = flow.get_editor_property('PrologueWidgetRef')
        assert panel and panel.is_in_viewport()
        assert flow.get_editor_property('PrologueStage') == stage, ('expected',stage,'actual',flow.get_editor_property('PrologueStage'))
        assert flow.get_editor_property('ActiveCustomer') is None
        assert pc.get_editor_property('show_mouse_cursor')
        shot = flow.get_editor_property(camera)
        assert shot and pc.get_view_target() == shot, ('Wrong opening shot', stage)
        assert pawn.get_editor_property('hidden'), 'Player mesh visible in the opening shot'
        button = panel.get_editor_property('Continue')
        deadline = time.monotonic() + 3
        while unreal.SystemLibrary.is_timer_active(flow, 'FocusPrologue') or not button.has_keyboard_focus():
            assert time.monotonic() < deadline, 'Opening did not restore button focus'
            yield
        body = str(panel.get_editor_property('ScoreStatus').get_text())
        assert body == expected, body
        assert str(panel.get_editor_property('RecordID').get_text()) == action
        observations.append({'stage': stage, 'body': body, 'customer_spawned': False, 'production_focus': True, 'camera': shot.get_actor_label()})
        if capture: yield from capture('prologue-' + str(stage))
        assert panel.get_editor_property('Continue').has_keyboard_focus(), 'Opening lost production focus after presentation'
        yield from advance(panel)
    assert flow.get_editor_property('PrologueStage') == 3
    assert flow.get_editor_property('PrologueWidgetRef') is None
    assert not pc.get_editor_property('show_mouse_cursor')
    assert pc.get_view_target() == pawn and not pawn.get_editor_property('hidden')
    hint = flow.get_editor_property('TutorialHintRef')
    assert hint and hint.get_visibility() == unreal.SlateVisibility.HIT_TEST_INVISIBLE
    assert hint.get_editor_property('Continue').get_visibility() == unreal.SlateVisibility.COLLAPSED
    assert str(hint.get_editor_property('ScoreStatus').get_text()) == 'WASD · 이동'
    assert hint.get_editor_property('RecordTitle').get_visibility() == unreal.SlateVisibility.COLLAPSED
    arm = pawn.get_component_by_class(unreal.SpringArmComponent)
    assert arm.get_editor_property('do_collision_test')
    manager = unreal.GameplayStatics.get_player_camera_manager(world, 0)
    view = manager.get_camera_rotation()
    assert abs(view.yaw + 90) < 1 and abs(view.pitch + 8) < 1, view
    if capture: yield from capture('tutorial-explore')
    lib = unreal.get_default_object(unreal.load_class(None, '/Script/Engine.SubsystemBlueprintLibrary'))
    sub = lib.call_method('GetLocalPlayerSubSystemFromPlayerController', args=(pc, unreal.EnhancedInputLocalPlayerSubsystem.static_class()))
    before = pawn.get_actor_location(); deadline = time.monotonic() + .35
    while time.monotonic() < deadline:
        sub.inject_input_vector_for_action(unreal.load_asset('/Game/Input/Actions/IA_Move'), unreal.Vector(0,.25,0), [], [])
        yield
    distance = (pawn.get_actor_location() - before).length()
    assert distance > 5, 'Prologue did not restore Explore movement'
    assert flow.get_editor_property('ActiveCustomer') is None, 'No free Explore interval before first customer'
    assert (pawn.get_actor_location() - before).y < -5, 'Forward input did not travel into the shop'
    deadline = time.monotonic() + .35
    while hint.get_visibility() != unreal.SlateVisibility.COLLAPSED:
        assert time.monotonic() < deadline, 'Opening hint timer did not dismiss the movement prompt'
        yield
    for _ in range(2):
        flow.call_method('UpdateTutorialHint')
        assert hint.get_visibility() == unreal.SlateVisibility.COLLAPSED, 'First movement did not dismiss the prompt'
    observations.append({'stage': 3, 'restored_movement_cm': distance, 'movement_hint_dismissed': True,
                         'view_pitch': view.pitch, 'view_yaw': view.yaw})
    if capture: yield from capture('tutorial-explore-moved')
    return observations

def verify_tutorial_selection_hint(world, flow, pc, pawn, input_component, shelf, capture=None):
    from ending_runtime_support import frames, wait
    path = '/Game/RecordShop/UI/RecordSelection/WBP_RecordSelect.WBP_RecordSelect_C'
    selection_class = unreal.load_class(None, path)
    def dialogs():
        return unreal.WidgetLibrary.get_all_widgets_of_class(world, selection_class, True)
    hint = flow.get_editor_property('TutorialHintRef')
    assert hint
    pawn.set_actor_location(shelf.get_actor_location()+unreal.Vector(130,0,0), False, True)
    flow.call_method('UpdateTutorialHint')
    assert hint.get_visibility()==unreal.SlateVisibility.HIT_TEST_INVISIBLE
    shelf.call_method('Interact', args=(pawn,))
    assert hint.get_visibility()==unreal.SlateVisibility.COLLAPSED, 'Selection opened with the hint still visible'
    for _ in range(3):
        shelf.call_method('Interact', args=(pawn,))
    panel, = dialogs()
    yield from frames(4)
    assert pc.get_editor_property('show_mouse_cursor') and (panel.has_keyboard_focus() or panel.has_focused_descendants())
    assert hint.get_visibility()==unreal.SlateVisibility.COLLAPSED
    if capture:
        yield from capture('tutorial-selection')
    key = unreal.Key()
    key.import_text('Escape')
    input_component.set_focus(panel)
    assert input_component.press_and_release_key(key)
    yield from wait(lambda:not dialogs(), 3)
    assert not pc.get_editor_property('show_mouse_cursor')
    yield from wait(lambda:hint.get_visibility()==unreal.SlateVisibility.HIT_TEST_INVISIBLE, 3)
    return {'hidden_on_open':True,'only_one_modal':True,'esc_restored_hint':True,'focus':True}
