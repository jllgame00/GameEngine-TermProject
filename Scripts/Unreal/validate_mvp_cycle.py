"""Observe one contiguous production cycle; no downstream function/event injection.

Tutorial instructions, original C01 presentation and shared catalogue are used. Enhanced Input IA_Interact,
Slate navigation/Enter and native Windows Enter messages are synthetic. Mesh
controls use a rendered cursor trace with the Production primitive delegates.
Use --rendered --windowed for native Result Enter or --rendered --result-navigation
for virtual-user Tab/Enter. Both assert production focus without setting it.
Set MVP_NATIVE_UI=1 with --rendered --windowed for native Enter on widget buttons,
without a WidgetInteraction component. MVP_NATIVE_SIZE defaults to 1280x720.
Run MVP_TURNTABLE_APPROACH=left/right/oblique with record choices 1/2/3
and RPM 33/45/78 for the contact matrix. Side offsets default to80cm;
MVP_APPROACH_OFFSET overrides them. MVP_APPROACH_FRONT_DISTANCE overrides
the front station distance (default25cm); test180cm accepted and181cm rejected.
MVP_APPROACH_PREFLIGHT=reject/cancel/blocked tests normal disabled input and
Escape cleanup before a complete front cycle. blocked uses a labeled unsaved
collision fixture, never a production asset. All four gestures assert physical
contact after the production approach. MVP_CONTACT_VIEW=side is supplemental
unsaved camera framing only; default runs retain production camera transforms.
Pawn teleport supplies interaction geometry; the settled pre-interaction player
viewpoint is restored after Result Continue for exit evidence.
customer navigation, gameplay state, completion and exit are never manipulated.
"""
import os,json,time,traceback,sys
from pathlib import Path
from datetime import datetime,timezone
import unreal
ROOT=Path(unreal.Paths.project_dir());sys.path.insert(0,str(ROOT/'Scripts/Unreal'))
from customer_identity_support import TUTORIAL
from record_expansion_support import RECORD_IDS
from physical_turntable_validation import LISTENING, PARTS, mouse_key, use_physical_part
OUT=Path(os.environ['MVP_RESULT'])
NATIVE_UI=os.environ.get('MVP_NATIVE_UI')=='1'
FLOW='/Game/RecordShop/Core/Flow/BP_GameFlowManager'
TT='/Game/RecordShop/Interaction/Actors/BP_Turntable'
SHELF='/Game/RecordShop/Interaction/Actors/BP_RecordShelf'
DU='/Game/RecordShop/UI/Dialogue/WBP_Dialogue'
SU='/Game/RecordShop/UI/RecordSelection/WBP_RecordSelect'
TU='/Game/RecordShop/UI/Turntable/WBP_Turntable'
RU='/Game/RecordShop/UI/Result/WBP_Result_IntegrationFallback'
CUSTOMER='/Game/RecordShop/Characters/Customers/Common/BP_Customer'
R={'complete':False,'pass':False,'started_utc':datetime.now(timezone.utc).isoformat(),'stages':[],'compiles':{},'fixture':'production TUTORIAL instructions, C01 presentation and shared catalogue; no saved fixture','input':'synthetic Enhanced Input IA_Interact + synthetic Slate Enter; Result uses native Windows Enter or virtual Slate Tab/Enter with production focus asserted; pawn positioned for collision; customer route untouched'}
CHOICE=int(os.environ.get('MVP_RECORD_CHOICE','1'))
assert CHOICE in (1,2,3)
# Preserve the BEST/GOOD/POOR runner choice while deriving the onscreen slot from the official catalogue.
EXPECTED_RECORD=TUTORIAL['candidates'][CHOICE-1]
SLEEVE_SLOT=RECORD_IDS.index(EXPECTED_RECORD)+1
EXPECTED_SCORE={1:3,2:2,3:0}[CHOICE]
EXPECTED_CATEGORY={1:'최고의 선택',2:'좋은 선택',3:'아쉬운 선택'}[CHOICE]
from narrative_validation_support import text_literal,struct_value
import json
OWNER_LINES=[text_literal(row['Text']) for row in json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(unreal.load_asset('/Game/RecordShop/Data/Narrative/DT_TutorialDialogue')))]
R['record_choice']=CHOICE
R['sleeve_slot']=SLEEVE_SLOT
if NATIVE_UI:
 assert os.environ.get('MVP_RESULT_NAVIGATION')!='1', 'Native UI requires --rendered --windowed'
 assert '-renderoffscreen' not in unreal.SystemLibrary.get_command_line().lower()
 assert '-nullrhi' not in unreal.SystemLibrary.get_command_line().lower()
 R['input']='synthetic Enhanced Input IA_Interact and native Windows Enter for every UI button; ordinary button focus assigned by test, Result production focus asserted without correction; no WidgetInteraction component; pawn positioned for collision; customer route untouched'

def save():OUT.write_text(json.dumps(R,indent=2,ensure_ascii=False),encoding='utf-8')
def cls(path):return unreal.load_class(None,path+'.'+path.rsplit('/',1)[1]+'_C')
def widgets(path):return list(unreal.WidgetLibrary.get_all_widgets_of_class(world,cls(path),True))
def mark(stage,**extra):
 R['stages'].append({'stage':stage,'utc':datetime.now(timezone.utc).isoformat(),'state':str(flow.get_editor_property('CurrentState')),'customer':str(flow.get_editor_property('ActiveCustomer')),**extra});save();unreal.log('MVP_STAGE '+stage)
def state(value):assert int(flow.get_editor_property('CurrentState').value)==value,str(flow.get_editor_property('CurrentState'))
def no_modals():assert not any(widgets(x) for x in [DU,SU,TU,RU])
def wait_frames(count=4):
 for _ in range(count):yield

def request_capture(label):
 # Observe the actual viewport only in rendered runs. Requests are evidence,
 # not visual approval; the reviewer must inspect the resulting images.
 if '-nullrhi' in unreal.SystemLibrary.get_command_line().lower():return
 target=OUT.with_name(OUT.stem+'-'+label+'.png')
 unreal.SystemLibrary.execute_console_command(world,'Shot showui filename="'+str(target)+'" -nosuffix')
 R.setdefault('screenshots_requested',[]).append({'stage':label,'path':str(target)});save()

def capture(label):
 if '-nullrhi' in unreal.SystemLibrary.get_command_line().lower():return
 deadline=time.monotonic()+0.3
 while time.monotonic()<deadline:yield
 request_capture(label)
 yield from wait_frames(4)

def observe_customer(route,force=False):
 customer=flow.get_editor_property('ActiveCustomer')
 if not customer:return
 velocity=customer.get_velocity()
 location=customer.get_actor_location()
 acceleration=customer.get_component_by_class(unreal.CharacterMovementComponent).get_current_acceleration()
 sample={'seconds':round(time.monotonic()-start,3),'route':route,
         'location':str(location),'location_xyz':[location.x,location.y,location.z],'velocity':str(velocity),
         'speed_xy':(velocity.x**2+velocity.y**2)**0.5,
         'acceleration_xy':(acceleration.x**2+acceleration.y**2)**0.5,
         'forward':str(customer.get_actor_forward_vector()),
         'state':str(flow.get_editor_property('CurrentState'))}
 mesh=customer.get_component_by_class(unreal.SkeletalMeshComponent)
 if mesh:
  anim=mesh.get_anim_instance()
  sample['presentation']={'mesh':str(mesh.get_editor_property('skeletal_mesh_asset')),
                          'relative_rotation':mesh.get_editor_property('relative_rotation').export_text(),
                          'relative_scale':mesh.get_editor_property('relative_scale3d').export_text(),
                          'anim_class':anim.get_class().get_path_name() if anim else None}
  if anim:
   montage=anim.get_current_active_montage()
   sample['presentation']['montage']=montage.get_path_name() if montage else None
   sample['presentation']['montage_position']=anim.montage_get_position(montage) if montage else None
   sample['presentation']['montage_playing']=anim.montage_is_playing(montage) if montage else False
   for key in ('GroundSpeed','ShouldMove','IsFalling'):
    sample['presentation'][key]=anim.get_editor_property(key)
 samples=R.setdefault('customer_observations',[])
 if force or not samples or samples[-1]['route']!=route or sample['seconds']-samples[-1]['seconds']>=0.1:
  samples.append(sample)
 return sample
def click(widget,name):
 button=widget.get_editor_property(name)
 if not NATIVE_UI:interaction.set_focus(button)
 button.set_keyboard_focus()
 yield from wait_frames()
 if NATIVE_UI:
  yield from native_enter()
  R.setdefault('ui_inputs',[]).append({'button':name,'pathway':'synthetic Windows Enter -> native Slate keyboard user -> focused SButton -> OnClicked; test button focus assigned; no WidgetInteraction component'});save()
  return
 key=unreal.Key();key.import_text('Enter')
 assert interaction.press_and_release_key(key),'Slate Enter not handled for '+name
 yield from wait_frames()
 R.setdefault('ui_inputs',[]).append({'button':name,'pathway':'Slate Enter -> focused SButton -> OnClicked'});save()

def native_window():
 import ctypes
 from ctypes import wintypes
 user32=ctypes.WinDLL('user32',use_last_error=True)
 callback_type=ctypes.WINFUNCTYPE(wintypes.BOOL,wintypes.HWND,wintypes.LPARAM)
 user32.EnumWindows.argtypes=[callback_type,wintypes.LPARAM]
 user32.GetWindowThreadProcessId.argtypes=[wintypes.HWND,ctypes.POINTER(wintypes.DWORD)]
 user32.GetWindowTextW.argtypes=[wintypes.HWND,wintypes.LPWSTR,ctypes.c_int]
 windows=[]
 @callback_type
 def visit(hwnd,param):
  pid=wintypes.DWORD();user32.GetWindowThreadProcessId(hwnd,ctypes.byref(pid))
  if pid.value==os.getpid():
   title=ctypes.create_unicode_buffer(512);user32.GetWindowTextW(hwnd,title,512)
   if title.value.startswith('RecordShop - '):windows.append((hwnd,title.value))
  return True
 user32.EnumWindows(visit,0)
 assert len(windows)==1,windows
 return user32,windows[0]

def native_enter(key_code=0x0D,scan_code=0x1C):
 import ctypes
 from ctypes import wintypes
 user32,(hwnd,title)=native_window()
 user32.PostMessageW.argtypes=[wintypes.HWND,wintypes.UINT,wintypes.WPARAM,wintypes.LPARAM]
 user32.PostMessageW.restype=wintypes.BOOL
 assert user32.PostMessageW(hwnd,0x0100,key_code,1 | (scan_code << 16)),ctypes.get_last_error()
 yield from wait_frames(2)
 assert user32.PostMessageW(hwnd,0x0101,key_code,1 | (scan_code << 16) | (3 << 30)),ctypes.get_last_error()
 yield from wait_frames()

def continue_with_default_focus(result):
 # WidgetInteraction uses a separate Slate virtual user. To exercise the actual
 # PlayerController keyboard focus, post Windows key messages to this editor's
 # window. Do not set focus, activate windows, or call any button/gameplay handler.
 button=result.get_editor_property('Continue')
 assert button.has_keyboard_focus(), 'Production did not focus Result Continue'
 assert button.has_user_focus(pc), 'Continue lacks owning player focus'
 if os.environ.get('MVP_RESULT_NAVIGATION')=='1':
  # NullRHI has no native Windows input window. Exercise ordinary navigation for
  # the separate virtual Slate user, after asserting the real player's focus.
  # There is deliberately no set_focus/set_keyboard_focus call for Result.
  R['result_default_focus']={'keyboard_focus':True,'owning_player_focus':True,'test_focus_correction':False,'input':'virtual Slate Tab then Enter; not native keyboard delivery'}
  key=unreal.Key();key.import_text('Tab');interaction.press_and_release_key(key)
  yield from wait_frames()
  key.import_text('Enter');interaction.press_and_release_key(key)
  yield from wait_frames()
  R.setdefault('ui_inputs',[]).append({'button':'Continue','pathway':'synthetic Slate virtual-user Tab/Enter -> navigation -> OnClicked; native player default focus separately asserted'})
  save();return
 user32,(hwnd,title)=native_window()
 R['result_default_focus']={'keyboard_focus':True,'owning_player_focus':True,'test_focus_correction':False,'window':title}
 save()
 yield from native_enter()
 R.setdefault('ui_inputs',[]).append({'button':'Continue','pathway':'synthetic Windows Enter messages -> Slate keyboard user -> production-focused SButton -> OnClicked; no test-side focus assignment'})
 save()
def interact(actor,path):
 origin,extent=actor.get_actor_bounds(False);component=pawn.get_editor_property('BPC_Interaction')
 movement=pawn.get_component_by_class(unreal.CharacterMovementComponent);movement.set_movement_mode(unreal.MovementMode.MOVE_FLYING);movement.stop_movement_immediately()
 found=False
 candidates=[(0,unreal.Vector(-1,0,0)),(180,unreal.Vector(1,0,0)),(90,unreal.Vector(0,-1,0)),(-90,unreal.Vector(0,1,0))]
 approach=os.environ.get('MVP_TURNTABLE_APPROACH','front')
 assert approach in ('front','left','right','oblique')
 side_offset=float(os.environ.get('MVP_APPROACH_OFFSET','80'))
 assert 0<=side_offset<=180
 if path==TU:candidates=[({'front':90,'left':90,'right':90,'oblique':-60}[approach],unreal.Vector(0,-1,0))]
 for yaw,offset in candidates:
  pos=origin+offset*((extent.x if offset.x else extent.y)+100);pos.z=max(origin.z,100)
  if path==TU:pos=actor.get_actor_location()+unreal.Vector({'front':0,'left':-side_offset,'right':side_offset,'oblique':0}[approach],-80-float(os.environ.get('MVP_APPROACH_FRONT_DISTANCE','25')) if approach=='front' else -80,2.2)
  pawn.set_actor_location_and_rotation(pos,unreal.Rotator(pitch=0,yaw=yaw,roll=0),False,True)
  hit=unreal.SystemLibrary.sphere_trace_single(component,pos,pos+pawn.get_actor_forward_vector()*180,60,unreal.TraceTypeQuery.ECC_INTERACTABLE,False,[],unreal.DrawDebugTrace.NONE,True)
  if hit and actor.get_name() in hit.export_text():found=True;break
 assert found,'No interaction geometry '+actor.get_name()
 if path==TU:
  R['turntable_approach']={'name':approach,'initial_location':pos.export_text(),'initial_yaw':yaw,'provenance':'test sets approach geometry; actual IA_Interact trace must resolve the Turntable'}
  if os.environ.get('MVP_FACING_REVIEW')=='1':
   # Supplemental presentation evidence: a stable observation camera before
   # input, never an actor/state/selection override. Ordinary cycles keep the
   # production camera transitions untouched.
   pc.set_view_target_with_blend(actor.get_editor_property('ListeningCamera'),0)
   yield from capture('review-'+approach+'-before-facing')
  request_capture('interaction-'+approach+'-before-facing')
 yield from wait_frames()
 lib=unreal.get_default_object(unreal.load_class(None,'/Script/Engine.SubsystemBlueprintLibrary'))
 subsystem=lib.call_method('GetLocalPlayerSubSystemFromPlayerController',args=(pc,unreal.EnhancedInputLocalPlayerSubsystem.static_class()))
 action=unreal.load_asset('/Game/RecordShop/Input/IA_Interact');keys=[k.export_text() for k in subsystem.query_keys_mapped_to_action(action)];assert 'E' in keys
 subsystem.inject_input_vector_for_action(action,unreal.Vector(1,0,0),[],[])
 yield from wait_frames()
 assert len(widgets(path))==1,(path,len(widgets(path)))
 if path==TU:movement.set_movement_mode(unreal.MovementMode.MOVE_WALKING)
 R.setdefault('interaction_inputs',[]).append({'target':actor.get_name(),'keys':keys,'trace':hit.export_text(),'pathway':'synthetic Enhanced Input -> IA_Interact -> sphere trace -> interface -> UI'});save()

level=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
save()
for path in [FLOW,TT,SHELF,'/Game/DialogueManager',DU,SU,TU,RU,CUSTOMER,'/Game/RecordShop/Interaction/Components/BPC_Interaction','/Game/RecordShop/Interaction/Interfaces/BPI_Interactable','/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter','/Game/ThirdPerson/Blueprints/BP_ThirdPersonPlayerController']:
 R['compiles'][path]=unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(path))
assert all(R['compiles'].values())
R['dialogue_rows']=json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(unreal.load_asset('/Game/CustomerDialogue')));save()
assert level.load_level('/Game/RecordShop/Maps/Greybox/L_RecordShop_Greybox')
IMMERSIVE=os.environ.get('MVP_IMMERSIVE')=='1'
if IMMERSIVE:
 assert '-nullrhi' not in unreal.SystemLibrary.get_command_line().lower()
 unreal.SystemLibrary.execute_console_command(editor.get_editor_world(),'LevelEditor.ToggleImmersive')
 R['viewport']='Immersive editor viewport for presentation capture; no gameplay or camera override'
if NATIVE_UI:
 import ctypes
 from ctypes import wintypes
 user32,(hwnd,title)=native_window()
 user32.ShowWindow.argtypes=[wintypes.HWND,ctypes.c_int]
 user32.SetWindowPos.argtypes=[wintypes.HWND,wintypes.HWND,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,wintypes.UINT]
 user32.SetWindowPos.restype=wintypes.BOOL
 width,height=map(int,os.environ.get('MVP_NATIVE_SIZE','1280x720').split('x'))
 assert width>=800 and height>=600
 user32.ShowWindow(hwnd,9)
 assert user32.SetWindowPos(hwnd,None,0,0,width,height,0x16),ctypes.get_last_error()
 R['native_window_size']=[width,height];save()
unreal.EditorPythonScripting.set_keep_python_script_alive(True)
if IMMERSIVE:
 # F11 layout + native window resize are test setup, not gameplay. Let Slate
 # settle them before requesting PIE; do not overlap their deferred focus work.
 _viewport_settle_started=time.monotonic()
 def _begin_after_viewport_settles(delta):
  if time.monotonic()-_viewport_settle_started>.5:
   unreal.unregister_slate_post_tick_callback(_begin_handle)
   level.editor_request_begin_play()
 _begin_handle=unreal.register_slate_post_tick_callback(_begin_after_viewport_settles)
else:level.editor_request_begin_play()
start=time.monotonic();phase={'generator':None,'end':None}

def run():
 global world,flow,pc,pawn,interaction
 while not editor.get_game_world():yield
 world=editor.get_game_world();flow=unreal.GameplayStatics.get_all_actors_of_class(world,cls(FLOW))[0]
 pc=unreal.GameplayStatics.get_player_controller(world,0);pawn=unreal.GameplayStatics.get_player_pawn(world,0)
 mark('Greybox startup')
 interaction=None
 if not NATIVE_UI:
  interaction=pawn.call_method('AddComponentByClass',args=(unreal.WidgetInteractionComponent.static_class(),False,unreal.Transform(),False))
  interaction.set_component_tick_enabled(False);interaction.activate(True)
 from prologue_validation_support import exercise_opening
 def advance_opening(panel):
  if NATIVE_UI:yield from native_enter()
  else:yield from click(panel,'Continue')
 R['opening']=yield from exercise_opening(world,flow,pc,pawn,advance_opening,capture)
 save()
 entry_captured=False
 while not widgets(DU):
  assert time.monotonic()-start<70,'Customer did not naturally reach dialogue'
  sample=observe_customer('entry_to_ready')
  active=flow.get_editor_property('ActiveCustomer')
  if not entry_captured and sample and sample['speed_xy']>1 and active.get_distance_to(active.get_editor_property('SeatTarget'))<170:
   entry_captured=True
   request_capture('customer-entering')
  yield
 state(1);customer=flow.get_editor_property('ActiveCustomer');assert customer
 manager=flow.get_editor_property('DialogueManagerRef');assert manager.get_editor_property('CurrentLineIndex')==1
 assert str(struct_value(flow.get_editor_property('ActiveCustomer').get_editor_property('CustomerProfile'),'CustomerID'))=='TUTORIAL'
 assert list(map(str,manager.get_editor_property('DialogueList')))==['TUTORIAL_%02d'%i for i in range(1,6)]
 assert str(manager.get_editor_property('ActiveSequenceID'))=='TUTORIAL_Training'
 assert manager.get_editor_property('CurrentCustomer').export_text()==customer.get_editor_property('CustomerProfile').export_text()
 assert manager.get_editor_property('CurrentMood')=='Quiet'
 assert len(widgets(DU))==1;mark('Spawn -> entry -> Ready -> StartDialogue -> UI',line_index=1)
 ready=observe_customer('ready_dialogue',True)
 mesh=customer.get_component_by_class(unreal.SkeletalMeshComponent)
 assert mesh.get_editor_property('skeletal_mesh_asset').get_name()=='SKM_C01'
 assert mesh.get_anim_instance().get_class().get_name()=='ABP_C01_C'
 talk=mesh.get_anim_instance().get_current_active_montage()
 assert talk and talk.get_name()=='AM_C01_Talk_01', 'Authored talk montage did not start at dialogue handoff'
 assert any(s['route']=='entry_to_ready' and s['speed_xy']>1 and s.get('presentation',{}).get('ShouldMove') for s in R['customer_observations']), 'No natural entry locomotion observed'
 # Ready is connected to AI MoveTo success. The preserved CharacterMovement
 # brakes from its current speed; navigation acceleration must end immediately.
 # Observe every tick so the 0.5 s pose settling budget cannot hide continued
 # movement. Residual travel is bounded by the existing MoveTo acceptance (50 cm).
 previous_speed=ready['speed_xy'];initial_position=mesh.get_anim_instance().montage_get_position(talk)
 settled_at=time.monotonic();stopped_at=None;max_displacement=0
 def check_braking(sample):
  nonlocal previous_speed,stopped_at,max_displacement
  assert sample['acceleration_xy']<=1, 'Navigation acceleration continued after Ready'
  assert not sample['presentation']['ShouldMove'], 'Locomotion input continued after Ready'
  assert sample['speed_xy']<=previous_speed+1, 'Customer gained speed after Ready'
  displacement=sum((a-b)**2 for a,b in zip(sample['location_xyz'],ready['location_xyz']))**0.5
  max_displacement=max(max_displacement,displacement)
  assert displacement<=50, 'Customer braking exceeded the existing MoveTo acceptance radius'
  if stopped_at is not None:assert sample['speed_xy']<=1, 'Customer resumed moving during dialogue'
  if stopped_at is None and sample['speed_xy']<=1:stopped_at=sample['seconds']-ready['seconds']
  previous_speed=sample['speed_xy']
 for _ in range(2):
  yield
  stopped=observe_customer('ready_stopping',True)
  check_braking(stopped)
 anim=mesh.get_anim_instance()
 while time.monotonic()-settled_at<0.5:
  sample=observe_customer('dialogue_observation',True)
  check_braking(sample)
  assert anim.montage_is_playing(talk), 'Talk montage stopped before passive dialogue observation finished'
  yield
 settled=observe_customer('dialogue_settled',True);check_braking(settled)
 assert settled['speed_xy']<=1 and settled['presentation']['GroundSpeed']<=1, 'Customer did not stop within the 0.5 s braking budget'
 R['customer_braking']={'stopped_after_seconds':stopped_at,'max_displacement_cm':max_displacement,'displacement_budget_cm':50,'time_budget_seconds':0.5,'monotonic_decay':True,'no_renewed_acceleration':True}
 assert anim.montage_get_position(talk)>initial_position+0.1, 'Talk montage time did not advance'
 assert pc.get_view_target()==flow.get_editor_property('DialogueCamera')
 yield from capture('dialogue')
 # Save after the player's initial gravity settling, before interaction geometry
 # changes its movement mode or location. The spawn-frame Z is not a floor pose.
 startup_location=pawn.get_actor_location();startup_rotation=pawn.get_actor_rotation();startup_control_rotation=pc.get_control_rotation()
 seen_lines=[]
 while widgets(DU):
  dialogue=widgets(DU)[0]
  speaker=str(dialogue.get_editor_property('Speaker').get_text())
  text=str(dialogue.get_editor_property('DialogueText').get_text())
  next_button=dialogue.get_editor_property('Next')
  geometry=next_button.get_cached_geometry()
  position=unreal.SlateLibrary.local_to_absolute(geometry,unreal.Vector2D(0,0))
  size=unreal.SlateLibrary.get_local_size(geometry)
  R.setdefault('dialogue_next_geometry',[]).append({'line':len(seen_lines)+1,'position':[position.x,position.y],'size':[size.x,size.y],'available':size.x>0 and size.y>0})
  assert speaker=='연습 손님' and text.strip()
  seen_lines.append(text)
  R['authored_lines_observed']=seen_lines;save()
  assert len(seen_lines)<=len(OWNER_LINES)
  yield from capture('dialogue-line-'+str(len(seen_lines)))
  yield from click(dialogue,'Next')
 assert seen_lines==OWNER_LINES, 'Runtime dialogue differs from the tutorial source'
 if '-nullrhi' not in unreal.SystemLibrary.get_command_line().lower():
  positions=[s['position'] for s in R['dialogue_next_geometry'] if s['available']]
  if positions:
   assert len(positions)==len(OWNER_LINES), 'Inconsistent cached geometry availability'
   assert all(abs(p[0]-positions[0][0])<.5 and abs(p[1]-positions[0][1])<.5 for p in positions), 'Next button moved with dialogue length'
  else:R['dialogue_next_position_validation']='Cached Slate geometry unavailable; exact position must be verified from the five rendered screenshots, not zero-valued metadata.'
 assert not manager.get_editor_property('DialogueList') and manager.get_editor_property('ActiveDialogueSource') is None and manager.get_editor_property('PendingDialogueSource') is None
 R['authored_lines_observed']=seen_lines;save()
 assert not widgets(DU);state(2);assert not pc.get_editor_property('show_mouse_cursor');mark('Next -> finished -> RecordSelection')
 assert pc.get_view_target()==pawn, 'Dialogue did not restore player camera'
 waiting=observe_customer('waiting_after_dialogue',True)
 assert waiting['speed_xy']<=1 and not waiting['presentation']['ShouldMove'], 'Customer did not wait idle after dialogue'
 assert not mesh.get_anim_instance().montage_is_playing(talk), 'Talk montage continued after dialogue close'
 idle_at=time.monotonic()
 while time.monotonic()-idle_at<0.5:
  waiting=observe_customer('waiting_idle_observation')
  assert waiting['speed_xy']<=1 and not waiting['presentation']['ShouldMove'], 'Customer moved while waiting for a record'
  assert not anim.montage_is_playing(talk), 'Talk montage restarted after dialogue close'
  yield
 observe_customer('waiting_idle_settled',True)
 yield from capture('customer-waiting')
 shelf=unreal.GameplayStatics.get_all_actors_of_class(world,cls(SHELF))[0]
 yield from interact(shelf,SU);mark('Shelf interaction -> record selection UI')
 selection=widgets(SU)[0]
 assert list(map(str,selection.get_editor_property('ResolvedCandidateIDs')))==RECORD_IDS
 yield from capture('record-selection')
 yield from click(selection,f'BTN_LP0{SLEEVE_SLOT}')
 assert widgets(SU)==[selection] and pc.get_editor_property('show_mouse_cursor')
 assert selection.get_editor_property('BrowsedIndex')==SLEEVE_SLOT
 assert str(struct_value(selection.get_editor_property('BrowsedRecord'),'RecordID'))==EXPECTED_RECORD
 state(2);assert not flow.get_editor_property('RawScoreAvailable')
 yield from click(selection,'RecommendButton')
 tt=unreal.GameplayStatics.get_all_actors_of_class(world,cls(TT))[0]
 assert tt.get_editor_property('HasRecord');assert str(struct_value(tt.get_editor_property('CurrentRecord'),'RecordID'))==EXPECTED_RECORD;assert not widgets(SU);state(3)
 assert flow.get_editor_property('RawScoreAvailable')
 assert flow.get_editor_property('RawRecommendationScore')==EXPECTED_SCORE
 mark('Record selected -> shelf -> GameFlow -> Turntable.SetRecord',record=tt.get_editor_property('CurrentRecord').export_text())
 preflight=os.environ.get('MVP_APPROACH_PREFLIGHT')
 if preflight:
  assert preflight in ('reject','cancel','blocked') and NATIVE_UI
  os.environ['MVP_TURNTABLE_APPROACH']='front'
  os.environ['MVP_APPROACH_FRONT_DISTANCE']='181' if preflight=='reject' else '180'
  obstacle=None
  if preflight=='blocked':
   statics=unreal.get_default_object(unreal.GameplayStatics)
   transform=unreal.Transform(location=tt.get_actor_location()+unreal.Vector(0,-140,0),scale=unreal.Vector(2,.2,2))
   scaling=unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT
   obstacle=statics.call_method('BeginDeferredActorSpawnFromClass',args=(world,unreal.StaticMeshActor.static_class(),transform,unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN,None,scaling))
   obstacle.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
   assert obstacle.static_mesh_component.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cube'))
   obstacle.static_mesh_component.set_collision_profile_name('BlockAll')
   # Config/DefaultEngine.ini maps Interactable to GameTraceChannel1 (14).
   # Obstruct walking, while preserving the ordinary Turntable target trace.
   obstacle.static_mesh_component.set_collision_response_to_channel(unreal.CollisionChannel.ECC_INTERACTABLE,unreal.CollisionResponseType.ECR_IGNORE)
   obstacle=statics.call_method('FinishSpawningActor',args=(obstacle,transform,scaling))
   R['obstacle_fixture']={'transform':obstacle.get_actor_transform().export_text(),'bounds':[v.export_text() for v in obstacle.get_actor_bounds(True)],'collision':str(obstacle.static_mesh_component.get_collision_enabled()),'provenance':'Unsaved diagnostic obstruction; removed before the natural continuation'};save()
  yield from interact(tt,TU)
  panel=widgets(TU)[0];lid=tt.get_editor_property('Lid')
  assert lid.get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION
  lid.get_editor_property('on_clicked').broadcast(lid,mouse_key())
  assert tt.get_editor_property('TurntableStep')==0
  deadline=time.monotonic()+(.1 if preflight=='cancel' else 4.6)
  samples=[]
  while time.monotonic()<deadline:
   samples.append({'location':pawn.get_actor_location().export_text(),'speed':pawn.get_velocity().length(),'ready':tt.get_editor_property('OwnerContactReady')})
   assert lid.get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION and not tt.get_editor_property('OwnerContactReady')
   assert tt.get_editor_property('TurntableStep')==0 and tt.get_editor_property('OwnerMontageRemaining')==0
   yield
  yield from capture('approach-'+preflight+'-feedback')
  if preflight!='cancel':
   assert tt.get_editor_property('OwnerAlignmentRemaining')==0
   note=panel.get_editor_property('PhysicalHint')
   assert isinstance(note,unreal.TextBlock) and '조작 위치에 닿지 않습니다.' in str(note.get_text())
  yield from native_enter(0x1B,0x01)
  assert not widgets(TU) and not pc.get_editor_property('show_mouse_cursor') and pc.get_view_target()==pawn
  assert not tt.get_editor_property('OwnerAlignmentActive')
  assert pawn.get_component_by_class(unreal.CharacterMovementComponent).get_editor_property('orient_rotation_to_movement')
  location=pawn.get_actor_location();yield from wait_frames(8)
  assert (pawn.get_actor_location()-location).length()<1, 'Cancelled approach kept moving'
  R['approach_preflight']={'mode':preflight,'input':'normal IA_Interact, native Enter and Escape; initial geometry fixture only','samples':samples,'blocked_fixture':preflight=='blocked','action_rejected':True,'cleanup':True};save()
  if obstacle:obstacle.destroy_actor()
  os.environ['MVP_APPROACH_FRONT_DISTANCE']='25'
 if os.environ.get('MVP_FACING_REVIEW')=='1':
  assert NATIVE_UI, 'Facing review uses native Escape to close each modal'
  R['facing_review_provenance']='Normal IA_Interact and native Escape; test places initial approach and sets observation camera before input; no downstream state calls'
  R['facing_reviews']=[]
  for approach in ('left','right','oblique'):
   os.environ['MVP_TURNTABLE_APPROACH']=approach
   yield from interact(tt,TU)
   began=time.monotonic();captured=set();samples=[]
   while time.monotonic()-began<1:
    elapsed=time.monotonic()-began;samples.append({'seconds':elapsed,'yaw':pawn.get_actor_rotation().yaw,'location':pawn.get_actor_location().export_text()})
    for threshold in (.1,.3,.7):
     if elapsed>=threshold and threshold not in captured:request_capture('review-'+approach+'-facing-'+str(threshold));captured.add(threshold)
    yield
   desired=unreal.MathLibrary.find_look_at_rotation(pawn.get_actor_location(),tt.get_actor_location()).yaw
   assert abs((pawn.get_actor_rotation().yaw-desired+180)%360-180)<2
   R['facing_reviews'].append({'approach':approach,'initial_yaw':R['turntable_approach']['initial_yaw'],'target_yaw':desired,'samples':samples});save()
   yield from native_enter(0x1B,0x01)
   assert not widgets(TU) and not pc.get_editor_property('show_mouse_cursor')
  os.environ['MVP_TURNTABLE_APPROACH']='front'
 yield from interact(tt,TU);mark('Turntable interaction -> UI')
 assert pc.get_view_target()==tt and tt.get_editor_property('PhysicalCamera').is_active()
 if os.environ.get('MVP_CONTACT_VIEW')=='side':
  camera=tt.get_editor_property('PhysicalCamera')
  R['contact_view']={'provenance':'Supplemental unsaved operation camera framing; no state or player alignment injection','original_transform':camera.get_world_transform().export_text()}
  location=unreal.Vector(280,245,165)
  camera.set_world_location_and_rotation(location,unreal.MathLibrary.find_look_at_rotation(location,unreal.Vector(80,350,115)),False,True)
  camera.set_field_of_view(58)
 owner_mesh=pawn.get_component_by_class(unreal.SkeletalMeshComponent)
 assert owner_mesh.get_editor_property('skeletal_mesh_asset').get_name()=='SKM_ShopOwner1'
 owner_anim=owner_mesh.get_anim_instance()
 assert owner_anim.get_class().get_name()=='ABP_ShopOwner_C'
 # Observe the production swept alignment; the fixture only supplied the initial approach.
 deadline=time.monotonic()+4.5
 previous=pawn.get_actor_location();previous_sample=time.monotonic();alignment=[];alignment_captures=set()
 movement=pawn.get_component_by_class(unreal.CharacterMovementComponent)
 while time.monotonic()<deadline:
  position=pawn.get_actor_location()
  now=time.monotonic()
  alignment.append({'position':position.export_text(),'frame_distance':(position-previous).length(),'sample_interval_seconds':now-previous_sample,'rotation':pawn.get_actor_rotation().export_text(),'speed':pawn.get_velocity().length(),'movement_mode':str(movement.movement_mode)})
  assert pc.get_view_target()==tt, 'Approach changed camera ownership'
  previous_sample=now
  elapsed=4.5-(deadline-time.monotonic())
  for threshold in (.1,.3,.6,.9):
   # Screenshot readback stalls the game thread, especially at1080p. Keep
   # normal continuity measurements free of mid-step readback; explicit
   # supplemental capture runs still retain the same strict snap assertion.
   if os.environ.get('MVP_CAPTURE_ALIGNMENT')=='1' and elapsed>=threshold and threshold not in alignment_captures:
    request_capture('approach-'+R['turntable_approach']['name']+'-'+str(threshold));alignment_captures.add(threshold)
  previous=position
  if tt.get_editor_property('OwnerContactReady'):
   break
  assert tt.get_editor_property('Lid').get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION, 'Cover enabled before actual contact station arrival'
  yield
 R['owner_alignment']=alignment;R['owner_alignment_target']=(tt.get_actor_location()+unreal.Vector(0,-80,2.2)).export_text();save()
 yield from capture('owner-alignment')
 # Every accepted approach must settle to the authored full-arm contact station.
 # Actual walking/collision is observed below; no test-side alignment is applied.
 assert (pawn.get_actor_location()-(tt.get_actor_location()+unreal.Vector(0,-80,2.2))).length()<3, ('Approach missed contact station',R['turntable_approach'],pawn.get_actor_location().export_text())
 assert tt.get_editor_property('OwnerContactReady'), 'Contact readiness did not resolve after approach'
 expected_yaw=unreal.MathLibrary.find_look_at_rotation(pawn.get_actor_location(),tt.get_actor_location()).yaw
 assert abs((pawn.get_actor_rotation().yaw-expected_yaw+180)%360-180)<2, 'Owner did not face actual Turntable geometry'
 assert max(s['frame_distance'] for s in alignment)<15, 'Player visibly snapped during alignment'
 assert max(s['speed'] for s in alignment)<=210.1, 'Alignment exceeded normal walking speed'
 if R['turntable_approach']['name'] in ('left','right'):
  assert max(s['speed'] for s in alignment)>20, 'Side alignment slid without CharacterMovement velocity'
 assert abs(pawn.get_actor_rotation().pitch)<1 and abs(pawn.get_actor_rotation().roll)<1
 R['owner_alignment']=alignment;save()
 yield from capture('turntable-open')
 widget=widgets(TU)[0]
 def owner_arm_pose():
  return {bone:owner_mesh.get_socket_transform(bone,unreal.RelativeTransformSpace.RTS_COMPONENT).translation for bone in ('LeftShoulder','LeftForeArm','LeftHand')}
 def assert_visible_reach(samples,baseline):
  distances={bone:max((unreal.Vector(*s['arm'][bone])-baseline[bone]).length() for s in samples) for bone in baseline}
  assert distances['LeftShoulder']>5 and distances['LeftForeArm']>15 and distances['LeftHand']>25, ('Insufficient full-arm motion',distances)
  return distances
 def finger_mesh_distance(part,side='Left'):
  component=tt.get_editor_property(part)
  vertices,*_=unreal.ProceduralMeshLibrary.get_section_from_static_mesh(component.get_editor_property('static_mesh'),0,0)
  finger=owner_mesh.get_socket_location(side+'HandIndex3')
  return min((finger-unreal.MathLibrary.transform_location(component.get_world_transform(),v)).length() for v in vertices)
 rpm=int(os.environ.get('MVP_RPM','33'));assert rpm in (33,45,78)
 for index,name in enumerate(PARTS[:-1]):
  baseline=owner_arm_pose()
  evidence=yield from use_physical_part(world,pc,tt,index,rpm)
  R.setdefault('physical_steps',[]).append(evidence)
  if name in ('Lid','RPMKnob'):
   label='cover' if name=='Lid' else 'rpm'
   montage=unreal.load_asset('/Game/RecordShop/Animation/Player/Montages/AM_ShopOwner_'+('CoverReach' if label=='cover' else 'RPMAdjust'))
   assert owner_anim.montage_is_playing(montage), 'Accepted '+label+' action did not animate the player'
   began=time.monotonic();captures=set();samples=[]
   while time.monotonic()-began<2.8:
    elapsed=time.monotonic()-began
    hand=owner_mesh.get_socket_transform('LeftHand',unreal.RelativeTransformSpace.RTS_WORLD)
    samples.append({'seconds':elapsed,'position':owner_anim.montage_get_position(montage),'active':owner_anim.montage_is_active(montage),'hand':hand.export_text(),'lid_pitch':tt.get_editor_property('Lid').get_editor_property('relative_rotation').pitch,'rpm':tt.get_editor_property('SelectedRPM'),'arm':{b:[v.x,v.y,v.z] for b,v in owner_arm_pose().items()}})
    finger=owner_mesh.get_socket_location('LeftHandIndex3')
    contact=unreal.MathLibrary.transform_location(tt.get_editor_property('Lid').get_world_transform(),unreal.Vector(-24,-33.75,15)) if label=='cover' else tt.get_actor_location()+unreal.Vector(35,-31,24.4)
    samples[-1].update(finger_world=[finger.x,finger.y,finger.z],contact_world=[contact.x,contact.y,contact.z],finger_contact_distance_cm=(finger-contact).length())
    for threshold in [.1,.35,.7,.95,1.1,1.3,2.5]:
     if elapsed>=threshold and threshold not in captures:request_capture(label+'-reach-'+str(threshold));captures.add(threshold)
    yield
   assert not owner_anim.montage_is_active(montage), label+' montage survived recovery'
   assert not tt.get_editor_property('OwnerAlignmentActive'), 'Alignment survived gesture recovery'
   assert movement.get_editor_property('orient_rotation_to_movement'), 'Gesture did not restore normal movement facing'
   R[label+'_arm_travel_cm']=assert_visible_reach(samples,baseline);R['owner_'+label]=samples;save()
   contact_samples=[s for s in samples if .8<=s['position']<=1.1]
   assert contact_samples, 'No observed '+label+' contact frames'
   assert min(s['finger_contact_distance_cm'] for s in contact_samples)<8, label+' fingers remained far from physical contact'
   if label=='rpm':assert tt.get_editor_property('SelectedRPM')==rpm
  if name=='Base':
   montage=unreal.load_asset('/Game/RecordShop/Animation/Player/Montages/AM_ShopOwner_PlaceRecord')
   assert owner_anim.montage_is_playing(montage), 'Accepted PlaceRecord did not animate the player'
   began=time.monotonic();captures=set();samples=[]
   while time.monotonic()-began<2.8:
    elapsed=time.monotonic()-began
    samples.append({'seconds':elapsed,'position':owner_anim.montage_get_position(montage),'active':owner_anim.montage_is_active(montage),'left_hand':owner_mesh.get_socket_location('LeftHand').export_text(),'right_hand':owner_mesh.get_socket_location('RightHand').export_text(),'record_z':tt.get_editor_property('Record').get_world_location().z})
    samples[-1]['arm']={b:[v.x,v.y,v.z] for b,v in owner_arm_pose().items()}
    samples[-1]['finger_mesh_distance_cm']=finger_mesh_distance('Record')
    for threshold,label in [(.1,'place-before-contact'),(.65,'place-reach'),(1.0,'place-maximum-extension'),(2.5,'record-placed-owner-return')]:
     if elapsed>=threshold and label not in captures:request_capture(label);captures.add(label)
    yield
   assert not owner_anim.montage_is_active(montage), 'Placement montage outlived the guarded presentation interval'
   R['owner_place_record']=samples;R['place_arm_travel_cm']=assert_visible_reach(samples,baseline);save()
   assert min(s['finger_mesh_distance_cm'] for s in samples if .8<=s['position']<=1.1)<8, 'Placement fingers missed actual record geometry'
  if name=='Tonearm':
   montage=unreal.load_asset('/Game/RecordShop/Animation/Player/Montages/AM_ShopOwner_HandInteraction')
   assert owner_anim.montage_is_playing(montage), 'Accepted tonearm action did not animate the player'
   began=time.monotonic();captures=set();samples=[]
   while time.monotonic()-began<2.8:
    elapsed=time.monotonic()-began
    samples.append({'seconds':elapsed,'position':owner_anim.montage_get_position(montage),'alpha':owner_anim.get_editor_property('TonearmHandAlpha'),'left_hand':owner_mesh.get_socket_location('LeftHand').export_text(),'tonearm_alpha':tt.get_editor_property('TonearmMotionAlpha')})
    samples[-1]['arm']={b:[v.x,v.y,v.z] for b,v in owner_arm_pose().items()}
    samples[-1]['finger_mesh_distance_cm']=finger_mesh_distance('Tonearm')
    for threshold,label in [(.25,'tonearm-hand-approach'),(.95,'tonearm-hand-contact'),(1.1,'stylus-contact-hand'),(2.5,'tonearm-hand-released')]:
     if elapsed>=threshold and label not in captures:request_capture(label);captures.add(label)
    yield
   assert max(s['alpha'] for s in samples)>.9
   assert owner_anim.get_editor_property('TonearmHandAlpha')<.05, 'Hand presentation alpha survived its montage'
   assert not owner_anim.montage_is_active(montage)
   R['owner_tonearm_hand']=samples;R['tonearm_arm_travel_cm']=assert_visible_reach(samples,baseline);save()
   assert min(s['finger_mesh_distance_cm'] for s in samples if .8<=s['position']<=1.1)<8, 'Tonearm fingers missed actual mesh geometry'
  if name in ('Lid','Base','Tonearm'):
   yield from capture('motion-'+name)
   R.setdefault('natural_turntable_motion',[]).append({'action':name,'lid_pitch':tt.get_editor_property('Lid').get_editor_property('relative_rotation').pitch,'record_z':tt.get_editor_property('Record').get_editor_property('relative_location').z,'tonearm_yaw':tt.get_editor_property('TonearmPivot').get_editor_property('relative_rotation').yaw})
   save()
 deadline=time.monotonic()+1.05
 while time.monotonic()<deadline:yield
 assert abs(tt.get_editor_property('Lid').get_editor_property('relative_rotation').pitch+70)<0.1
 assert abs(tt.get_editor_property('Record').get_editor_property('relative_location').z-22.383362)<0.1
 assert abs(tt.get_editor_property('TonearmPivot').get_editor_property('relative_rotation').yaw-35)<0.1
 mark('Ordered turntable setup',rpm=tt.get_editor_property('SelectedRPM'))
 yield from capture('turntable-ready')
 if os.environ.get('MVP_CAPTURE_AUDIO')=='1':
  unreal.AudioMixerLibrary.start_recording_output(world,45)
 evidence=yield from use_physical_part(world,pc,tt,4,rpm)
 R['physical_steps'].append(evidence)
 assert flow.get_editor_property('ListeningWidgetRef').get_class()==unreal.load_class(None,LISTENING)
 assert not widgets(TU) and not pc.get_editor_property('enable_click_events')
 audio=tt.get_editor_property('PlaybackAudio')
 assert audio and audio.is_playing(), 'Selected production LP did not start'
 sound=audio.get_editor_property('sound')
 assert sound.get_name()=={'RS002':'RS002_Good','RS005':'RS005_SmallTable','RS003':'RS003_Poor'}[EXPECTED_RECORD]
 assert tt.get_editor_property('TonearmMotionAlpha')==1, 'Audio began before stylus contact'
 R['selected_audio']={'path':sound.get_path_name(),'duration':sound.get_editor_property('duration'),'component':audio.get_path_name(),'tonearm_alpha_at_start':1,'fade_state_at_start':str(audio.get_play_state())};save()
 listening_started=unreal.GameplayStatics.get_time_seconds(world)
 # Observe the configured ten-second listening window and physical arm return.
 # No completion calls or state writes supply this transition.
 deadline=time.monotonic()+50
 captured=set()
 while not widgets(RU):
  assert time.monotonic()<deadline, 'Playback/arm return did not naturally reach Result'
  remaining=tt.get_editor_property('SilentPlaybackRemaining')
  returning=tt.get_editor_property('TonearmReturnAlpha')
  # OnAudioFinished destroys its component. Reacquire the owner's live
  # reference; a retained Python proxy may already have been collected by UE.
  active_audio=tt.get_editor_property('PlaybackAudio')
  playing=bool(active_audio and active_audio.is_playing())
  hint=flow.get_editor_property('TutorialHintRef')
  if playing and time.monotonic()>deadline-49.6:
   assert hint is None or hint.get_visibility()==unreal.SlateVisibility.COLLAPSED, 'Tutorial hint interrupts Listening'
  label='selected-LP-playing' if playing and returning>=1 else ('tonearm-lifting' if returning<0.35 else 'tonearm-returning')
  rot=tt.get_editor_property('TonearmPivot').get_editor_property('relative_rotation')
  R.setdefault('natural_playback_motion',[]).append({'stage':label,'roll':rot.roll,'yaw':rot.yaw,'return_alpha':returning,'remaining':remaining,'audio_playing':playing})
  visible_phase = (playing and returning>=1) or (0.25 <= returning < 0.35) or (0.6 <= returning < 0.85)
  if label not in captured and visible_phase:
   captured.add(label);request_capture(label)
  yield
 R['listening_to_result_seconds']=unreal.GameplayStatics.get_time_seconds(world)-listening_started
 assert 9.5<=R['listening_to_result_seconds']<=14, R['listening_to_result_seconds']
 assert {'selected-LP-playing','tonearm-lifting','tonearm-returning'} <= captured
 assert min(s['roll'] for s in R['natural_playback_motion']) < -12, 'No visible arm lift'
 assert tt.get_editor_property('TurntableStep')==5;assert tt.get_editor_property('CompletionSent');assert len(widgets(RU))==1;assert not widgets(TU);state(5)
 assert widget.get_editor_property('TurntableRef') is None
 result=widgets(RU)[0];assert str(result.get_editor_property('RecordID').get_text())==EXPECTED_RECORD
 assert str(result.get_editor_property('ScoreStatus').get_text()).startswith(EXPECTED_CATEGORY)
 R['result_feedback']=str(result.get_editor_property('ScoreStatus').get_text());save()
 assert tt.get_editor_property('PlaybackAudio') is None
 assert not any(component.is_playing() for component in tt.get_components_by_class(unreal.AudioComponent)), 'Turntable audio survived Result'
 mark('Selected LP natural audio completion -> arm lift/return -> Result',score_available=True,score=EXPECTED_SCORE,category=EXPECTED_CATEGORY,audio_component_played=True)
 if os.environ.get('MVP_CAPTURE_AUDIO')=='1':
  deadline=time.monotonic()+1
  while time.monotonic()<deadline:yield
  unreal.AudioMixerLibrary.stop_recording_output(world,unreal.AudioRecordingExportType.WAV_FILE,OUT.stem+'-master-output',str(OUT.parent))
  R['audio_output_capture']=str(OUT.with_name(OUT.stem+'-master-output.wav'));save()
 yield from capture('result')
 assert pc.get_view_target()==flow.get_editor_property('ResultCamera'), 'Result camera was overwritten'
 # Guard the owner-reviewed occlusion: the waiting player must not sit on the
 # camera/customer sightline. Rendered captures remain the visual acceptance.
 camera_location=pc.get_view_target().get_actor_location()
 customer_location=customer.get_actor_location();owner_location=pawn.get_actor_location()
 dx=customer_location.x-camera_location.x;dy=customer_location.y-camera_location.y
 along=max(0,min(1,((owner_location.x-camera_location.x)*dx+(owner_location.y-camera_location.y)*dy)/(dx*dx+dy*dy)))
 clearance=((owner_location.x-camera_location.x-along*dx)**2+(owner_location.y-camera_location.y-along*dy)**2)**.5
 required=pawn.get_component_by_class(unreal.CapsuleComponent).get_scaled_capsule_radius()+10
 R['result_framing']={'camera':str(pc.get_view_target()),'camera_location':camera_location.export_text(),'customer_location':customer_location.export_text(),'owner_location':owner_location.export_text(),'sightline_clearance_cm':clearance,'required_clearance_cm':required,'approach':R['turntable_approach']['name']};save()
 assert clearance>required, 'ShopOwner obstructs the Result customer sightline'
 for _ in range(30):
  assert pc.get_view_target()==flow.get_editor_property('ResultCamera'), 'Result camera changed while waiting for Continue'
  assert result.get_editor_property('Continue').has_keyboard_focus(), 'Result lost production keyboard focus'
  yield
 assert not flow.get_editor_property('TutorialComplete'), 'Tutorial completed before Result Continue'
 before=customer.get_actor_location();yield from continue_with_default_focus(result)
 assert not widgets(RU);assert flow.get_editor_property('ResultSubmitted');assert not pc.get_editor_property('show_mouse_cursor')
 store=flow.get_editor_property('StoreBGMRef');assert store and store.is_playing(), 'Result Continue did not restore Store BGM'
 assert store.get_editor_property('sound')==struct_value(tt.get_editor_property('CurrentRecord'),'Audio')
 assert str(flow.get_editor_property('CurrentStoreBGMRecordID'))==EXPECTED_RECORD
 R['store_bgm_after_result']=store.get_editor_property('sound').get_path_name();save()
 mark('Result Continue -> FinishResult -> customer exit route',before_exit=str(before))
 # The interaction fixture moved the player to the turntable. Restore only the
 # player's settled pre-interaction viewpoint after the real Continue handler; customer and
 # gameplay state are untouched, and exit is sampled during camera settling.
 pawn.set_actor_location_and_rotation(startup_location,startup_rotation,False,True)
 pc.set_control_rotation(startup_control_rotation)
 R.setdefault('viewpoint_observations',[]).append({'stage':'exit','provenance':'Test restores settled pre-interaction player transform/control rotation after actual Result Continue; no customer/state mutation','location':str(startup_location),'rotation':str(startup_rotation),'control_rotation':str(startup_control_rotation)})
 exit_captured=False
 exit_view_frames=0
 while flow.get_editor_property('ActiveCustomer'):
  assert not flow.get_editor_property('TutorialComplete'), 'Tutorial completed before customer exit'
  assert time.monotonic()-start<150,'Exit route did not finish'
  sample=observe_customer('exit',exit_view_frames<4)
  exit_view_frames+=1
  if not exit_captured and exit_view_frames>4 and sample and sample['speed_xy']>100:
   exit_captured=True
   request_capture('customer-exiting')
  yield
 assert any(s['route']=='exit' and s['speed_xy']>1 and s.get('presentation',{}).get('ShouldMove') for s in R['customer_observations']), 'No natural exit locomotion observed'
 assert max(s['speed_xy'] for s in R['customer_observations']) <= 181, 'Customer exceeded measured walking pace'
 state(0);no_modals();assert not pc.get_editor_property('show_mouse_cursor');assert flow.get_editor_property('DialogueWidgetRef') is None;assert flow.get_editor_property('ResultWidgetRef') is None
 assert pc.get_view_target()==pawn, 'Result did not restore player camera'
 assert flow.get_editor_property('TutorialComplete') and flow.get_editor_property('PrologueStage')==5
 assert flow.get_editor_property('TutorialResultSubmitted')
 mark('CustomerExited -> ActiveCustomer cleared -> Explore',after_exit='destroyed after actual exit',tutorial_complete=True)
 yield from capture('explore')
 # Exercise restored game input rather than only checking cursor/camera flags.
 lib=unreal.get_default_object(unreal.load_class(None,'/Script/Engine.SubsystemBlueprintLibrary'))
 sub=lib.call_method('GetLocalPlayerSubSystemFromPlayerController',args=(pc,unreal.EnhancedInputLocalPlayerSubsystem.static_class()))
 move_action=unreal.load_asset('/Game/Input/Actions/IA_Move')
 move_start=pawn.get_actor_location();deadline=time.monotonic()+.35;control_samples=[]
 while time.monotonic()<deadline:
  sub.inject_input_vector_for_action(move_action,unreal.Vector(0,-.25,0),[],[])
  control_samples.append(pawn.get_velocity().length());yield
 assert (pawn.get_actor_location()-move_start).length()>5 and max(control_samples)>50, 'Explore did not accept normal movement input'
 R['restored_control']={'input':'synthetic Enhanced Input IA_Move after natural Explore; no input/focus correction','distance_cm':(pawn.get_actor_location()-move_start).length(),'max_speed':max(control_samples)};save()
 yield from capture('restored-player-control')
 if os.environ.get('MVP_WIDE_CAPTURE')=='1' and '-nullrhi' not in unreal.SystemLibrary.get_command_line().lower():
  # Additional presentation observation AFTER the entire natural cycle. This
  # temporary camera is never saved and is not evidence of gameplay progression.
  loc=unreal.Vector(-230,-410,245)
  transform=unreal.Transform(location=loc,rotation=unreal.MathLibrary.find_look_at_rotation(loc,unreal.Vector(30,190,120)))
  statics=unreal.get_default_object(unreal.GameplayStatics)
  scaling=unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT
  camera=statics.call_method('BeginDeferredActorSpawnFromClass',args=(world,unreal.CameraActor.static_class(),transform,unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN,None,scaling))
  camera=statics.call_method('FinishSpawningActor',args=(camera,transform,scaling))
  camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(85)
  pc.set_view_target_with_blend(camera,0)
  yield from capture('wide-store-diagnostic-camera')
  pc.set_view_target_with_blend(pawn,0);camera.destroy_actor()
  R.setdefault('viewpoint_observations',[]).append({'stage':'wide-store','provenance':'Temporary diagnostic camera after completed natural Explore; restored player view; no asset saves or gameplay state changes'})
 # Queue handoff replaces the old permanently-idle Explore expectation.
 deadline=time.monotonic()+12
 while not flow.get_editor_property('ActiveCustomer'):
  assert time.monotonic()<deadline, 'Tutorial did not hand off to Day 1'
  yield
 assert flow.get_editor_property('CurrentDay')==1 and flow.get_editor_property('CurrentCustomerIndex')==0
 visit=flow.get_editor_property('ActiveVisit')
 assert str(visit.get_editor_property('CustomerID'))=='A' and visit.get_editor_property('VisitNumber')==1
 assert len(unreal.GameplayStatics.get_all_actors_of_class(world,cls(CUSTOMER)))==1, 'Tutorial customer survived or duplicated Day 1'
 R['day_1_handoff']={'day':1,'customer_id':'A','visit':1,'index':0,'one_customer':True}
 assert flow.get_editor_property('TutorialHintRef') is None
 R['tutorial_hint_released']=True;save()
 if interaction:interaction.destroy_component(pawn)
 R['pass']=True;R['complete']=True;save()

def tick(delta):
 if phase.get('busy'):return
 phase['busy']=True
 try:
  if phase['end'] is not None:
   if time.monotonic()-phase['end']>3:
    if IMMERSIVE:
     assert editor.get_game_world() is None, 'PIE did not finish before viewport restoration'
     unreal.SystemLibrary.execute_console_command(editor.get_editor_world(),'LevelEditor.ToggleImmersive')
    unreal.unregister_slate_post_tick_callback(handle)
    # Return shutdown ownership to -ExecutePythonScript so its Slate notification
    # is released before the engine's core ticker/internationalization teardown.
    unreal.EditorPythonScripting.set_keep_python_script_alive(False)
   return
  if phase['generator'] is None:phase['generator']=run()
  assert time.monotonic()-start<180,'Cycle timeout'
  next(phase['generator'])
 except StopIteration:
  level.editor_request_end_play();phase['end']=time.monotonic()
 except Exception:
  R['fatal']=traceback.format_exc();R['complete']=True;save();level.editor_request_end_play();phase['end']=time.monotonic()
 finally:phase['busy']=False
handle=unreal.register_slate_post_tick_callback(tick)
