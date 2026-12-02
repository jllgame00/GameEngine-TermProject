"""One continuous production week: actual navigation/exit, Slate UI, ten-second audio.
Only player approach geometry is a fixture. No day/index/exit/completion state writes.
Direct calls only probe rejection of duplicates and premature day/exit transitions.
"""
import os,json,time,traceback,sys,re
from pathlib import Path
import unreal
ROOT=Path(unreal.Paths.project_dir());sys.path.insert(0,str(ROOT/'Scripts/Unreal'))
from day_graph_helpers import *
from narrative_validation_support import canonical_record,digest,struct_value
from record_expansion_support import RECORD_IDS,DATA
from customer_ij_validation_support import DATA as IJ_DATA,PROFILES as IJ_PROFILES,expected_rows as expected_ij_rows,expected_feedback as ij_feedback
from phase3_narrative_support import expected_feedback as phase3_feedback, expected_lines
from phase3_day_validation_support import check_customer_attire, check_day_card
from customer_identity_support import BY_CLASS,TUTORIAL,integrated_lines,integrated_rows,memory_line,score_for_tags
from physical_turntable_validation import play_physical
from phase2_shelf_validation import browse_shelf,preview_state,snapshot,stopped
SOUNDTRACK_TEST=os.environ.get('MVP_PHASE4C_MUSIC')=='1'
if SOUNDTRACK_TEST:
 from phase4c_validation_support import CHOICES, MUSIC
 RECORD_IDS=list(MUSIC)
REFERENCE=json.loads((ROOT/'Scripts/Unreal/narrative_reference_baseline.json').read_text(encoding='utf8'))
HISTORY_TEST=os.environ.get('MVP_HISTORY_VALIDATION')=='1'
DAY7_ONLY=os.environ.get('MVP_DAY7_ONLY')=='1'
assert not (DAY7_ONLY and HISTORY_TEST)
if HISTORY_TEST:
 from history_validation_support import MemoryChecks
 memory=MemoryChecks()
OUT=Path(os.environ['MVP_RESULT']);R={'complete':False,'pass':False,'cycles':[],'spawns':[],'scope':'production Prologue + tutorial + all 16 visits; real navigation, Slate buttons and audio; player geometry fixtures; direct calls only test rejection guards'}
FLOW='/Game/RecordShop/Core/Flow/BP_GameFlowManager';FC=FLOW+'.BP_GameFlowManager_C'
CUSTOMER='/Game/RecordShop/Characters/Customers/Common/BP_Customer'
TT='/Game/RecordShop/Interaction/Actors/BP_Turntable';SHELF='/Game/RecordShop/Interaction/Actors/BP_RecordShelf'
DU='/Game/RecordShop/UI/Dialogue/WBP_Dialogue';SU='/Game/RecordShop/UI/RecordSelection/WBP_RecordSelect';TU='/Game/RecordShop/UI/Turntable/WBP_Turntable';RU='/Game/RecordShop/UI/Result/WBP_Result_IntegrationFallback'
VC='/Game/RecordShop/Data/Schedule/BP_CustomerVisitDefinition.BP_CustomerVisitDefinition_C'
EXPECTED=[('A',1,1,1),('E',1,1,2),('B',1,2,1),('C',1,2,2),('A',2,3,1),('F',1,3,2),('D',1,3,3),('B',2,4,1),('C',2,4,2),('A',3,5,1),('G',1,5,2),('B',3,6,1),('D',2,6,2),('H',1,6,3),('I',1,7,1),('J',1,7,2)]
def save():OUT.write_text(json.dumps(R,indent=2,ensure_ascii=False),encoding='utf8')
def frames(n=4):
 for _ in range(n):yield

def capture_view(world,label):
 if '-nullrhi' in unreal.SystemLibrary.get_command_line().lower():return
 path=OUT.with_name(OUT.stem+'-'+label+'.png')
 unreal.SystemLibrary.execute_console_command(world,'Shot showui filename="'+str(path)+'" -nosuffix')
 yield from frames(4)

def widgets(path):return list(unreal.WidgetLibrary.get_all_widgets_of_class(world,cls(path),True))

def verify_modal_input(panel):
 assert flow.get_editor_property('GameplayModalWidget')==panel
 assert pc.is_move_input_ignored()==bool(panel)
 assert pc.is_look_input_ignored()==bool(panel)

def observe_result_input():
 move=unreal.load_asset('/Game/Input/Actions/IA_Move')
 look=unreal.load_asset('/Game/Input/Actions/IA_Look')
 origin=pawn.get_actor_location();rotation=pc.get_control_rotation();until=time.monotonic()+.25
 while time.monotonic()<until:
  sub.inject_input_vector_for_action(move,unreal.Vector(0,-1,0),[],[])
  sub.inject_input_vector_for_action(look,unreal.Vector(.12,0,0),[],[])
  yield
 travel=pawn.get_actor_location()-origin
 aim=unreal.MathLibrary.normalized_delta_rotator(pc.get_control_rotation(),rotation)
 assert abs(travel.x)<.5 and abs(travel.y)<.5 and max(abs(aim.yaw),abs(aim.pitch))<.025
 R['result_input_probe']={'horizontal_travel_cm':(travel.x**2+travel.y**2)**.5,'aim_delta_deg':max(abs(aim.yaw),abs(aim.pitch))}

def wait(predicate,seconds=20):
 deadline=time.monotonic()+seconds
 while not predicate():
  assert time.monotonic()<deadline,'Timed out '+str(predicate)
  yield

def click(widget,name):
 button=widget.get_editor_property(name);assert button.get_is_enabled(),name
 interaction.set_focus(button);button.set_keyboard_focus();yield from frames(2)
 key=unreal.Key();key.import_text('Enter');assert interaction.press_and_release_key(key),name
 yield from frames(3)

def interact(actor,path,expect_open=True,approach=(0,-105,90)):
 movement=pawn.get_component_by_class(unreal.CharacterMovementComponent);movement.stop_movement_immediately();movement.set_movement_mode(unreal.MovementMode.MOVE_FLYING)
 origin,extent=actor.get_actor_bounds(False);component=pawn.get_editor_property('BPC_Interaction');found=False
 candidates=[(0,unreal.Vector(-1,0,0)),(180,unreal.Vector(1,0,0)),(90,unreal.Vector(0,-1,0)),(-90,unreal.Vector(0,1,0))]
 if path==TU:candidates=[(approach[2],unreal.Vector(0,-1,0))]
 # The other side of the shelf is outside the playable shop.
 if path==SU:candidates=[(180,unreal.Vector(1,0,0))]
 for yaw,offset in candidates:
  pos=origin+offset*((extent.x if offset.x else extent.y)+100);pos.z=max(origin.z,100)
  if path==SU:pos.z=pawn.get_component_by_class(unreal.CapsuleComponent).get_scaled_capsule_half_height()+2
  if path==TU:pos=actor.get_actor_location()+unreal.Vector(approach[0],approach[1],2.2)
  pawn.set_actor_location_and_rotation(pos,unreal.Rotator(pitch=0,yaw=yaw,roll=0),False,True)
  hit=unreal.SystemLibrary.sphere_trace_single(component,pos,pos+pawn.get_actor_forward_vector()*180,60,unreal.TraceTypeQuery.ECC_INTERACTABLE,False,[],unreal.DrawDebugTrace.NONE,True)
  if hit and actor.get_name() in hit.export_text():found=True;break
 assert found,actor.get_name()
 yield from frames()
 if path==SU and flow.get_editor_property('CurrentDay')==1 and not R.get('near_shelf_hint'):
  hud=flow.get_editor_property('ExploreHudRef');hint=hud.get_editor_property('InteractionText')
  yield from wait(lambda:hint.is_visible(),2)
  assert 'E' in str(hint.get_text()) and '음반' in str(hint.get_text())
  R['near_shelf_hint']=str(hint.get_text())
  pc.set_control_rotation(unreal.Rotator(pitch=-8,yaw=180))
  yield from frames(8)
  yield from capture_view(world,'explore-near-shelf')
 sub.inject_input_vector_for_action(unreal.load_asset('/Game/RecordShop/Input/IA_Interact'),unreal.Vector(1,0,0),[],[])
 yield from frames()
 assert len(widgets(path))==int(expect_open),path
 if path==TU:movement.set_movement_mode(unreal.MovementMode.MOVE_WALKING)

# Unsaved observer records the actual production dispatchers, including duplicates.
factory=unreal.BlueprintFactory();factory.set_editor_property('parent_class',unreal.Actor)
probe=unreal.AssetToolsHelpers.get_asset_tools().create_asset('BP_DayObserver','/Game/RecordShop/Dev/DayValidation',unreal.Blueprint,factory)
observer_fields=[('StartedDays','int'),('EndedDays','int'),('FinishedIDs','name'),('FinishedVisits','int'),('FinalEvents','name')]
if HISTORY_TEST:observer_fields += [('MemoryIDs','name'),('MemoryVisits','int'),('MemoryPrevious','bool')]
for name,kind in observer_fields:assert L.add_member_variable(probe,name,L.get_array_type(L.get_basic_type_by_name(kind)))
assert L.compile_blueprint(probe)
# Unsaved observer distinguishes natural EOF loops from accidental restarts.
assert L.add_member_variable(probe,'NaturalBGMFinishes',L.get_basic_type_by_name('int'))
assert L.compile_blueprint(probe)
ambient_event=signature_event(probe,'ObserveAmbientFinish',[]);g=evgraph(probe)
assign(g,ambient_event.find_then_pin(),'NaturalBGMFinishes',calc(g,'Add_IntInt',A=get(g,'NaturalBGMFinishes'),B=1))
ambient_bind=signature_event(probe,'BindAmbientFinish',[('Audio',L.get_object_reference_type(unreal.AudioComponent))]);g=evgraph(probe)
node=action(g,'Bind Event to On Audio Finished',[pin(ambient_bind,'Audio',True)],unreal.AudioComponent)
link(pin(ambient_bind,'Audio',True),pin(node,'self'));link(pin(ambient_event,'OutputDelegate',True),pin(node,'Delegate'));link(ambient_bind.find_then_pin(),node.find_execute_pin())
ambient_bind_name=str(ambient_bind.get_node_title())
events=[]
event_specs=[
 ('OnDayStarted',[('Day',L.get_basic_type_by_name('int'))],[('StartedDays','Day')]),
 ('OnDayEnded',[('Day',L.get_basic_type_by_name('int'))],[('EndedDays','Day')]),
 ('OnCustomerVisitCompleted',[('Visit',L.get_object_reference_type(unreal.load_class(None,VC)))],[('FinishedIDs','CustomerID'),('FinishedVisits','VisitNumber')]),
 ('OnFinalStoryEvent',[('EventID',L.get_basic_type_by_name('name'))],[('FinalEvents','EventID')])]
if HISTORY_TEST:event_specs.append(('OnRevisitMemoryReady',[('CustomerID',L.get_basic_type_by_name('name')),('VisitNumber',L.get_basic_type_by_name('int')),('HasPrevious',L.get_basic_type_by_name('bool'))],[('MemoryIDs','CustomerID'),('MemoryVisits','VisitNumber'),('MemoryPrevious','HasPrevious')]))
for dispatcher,parameters,fields in event_specs:
 event=signature_event(probe,'Observe'+dispatcher,parameters);g=evgraph(probe);end=event.find_then_pin()
 for member,source in fields:
  value=field(g,pin(event,'Visit',True),source,VC) if dispatcher=='OnCustomerVisitCompleted' else pin(event,source,True)
  add=call(g,'/Script/Engine.KismetArrayLibrary.Array_Add');link(get(g,member),pin(add,'TargetArray'));link(value,pin(add,'NewItem'));link(end,add.find_execute_pin());end=add.find_then_pin()
 events.append((dispatcher,event))
observer_bind=signature_event(probe,'BindDayEvents',[('Flow',L.get_object_reference_type(cls(FLOW)))])
g=evgraph(probe);end=observer_bind.find_then_pin()
for name,event in events:
 bind=action(g,'Bind Event to '+name,[pin(observer_bind,'Flow',True)],cls(FLOW));link(pin(event,'OutputDelegate',True),pin(bind,'Delegate'));link(end,bind.find_execute_pin());end=bind.find_then_pin()
assert L.compile_blueprint(probe);observer=unreal.get_default_object(probe.generated_class());bind_name=str(observer_bind.get_node_title())

def observed():
 return {key:[str(x) if key in ('FinishedIDs','FinalEvents','MemoryIDs') else int(x) for x in observer.get_editor_property(key)] for key in (['StartedDays','EndedDays','FinishedIDs','FinishedVisits','FinalEvents']+(['MemoryIDs','MemoryVisits','MemoryPrevious'] if HISTORY_TEST else []))}
if DAY7_ONLY:
 # Unsaved entry fixture skips earlier days; every I/J operation then uses production flow.
 fixture=unreal.load_asset(FLOW);g=fn(fixture,'BeginDay7Fixture');end=g.find_graph_entry_pin()
 end=own(g,end,'/Script/UMG.Widget','RemoveFromParent',self=get(g,'PrologueWidgetRef'))
 for key,value in [('PrologueWidgetRef','None'),('TutorialComplete','true'),('PrologueStage',5),('CurrentDay',6),('DayPhase','DayEnding')]:end=assign(g,end,key,value)
 end=restore(g,end);end=own(g,end,FC,'SetFrontEndShot');own(g,end,FC,'BeginDay',DayNumber=7);assert L.compile_blueprint(fixture)
 R['scope']='isolated unsaved Day7 entry; natural I/J navigation/UI/playback/result/exit and final hook'
level=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
assert level.load_level('/Game/RecordShop/Maps/Greybox/L_RecordShop_Greybox')
unreal.EditorPythonScripting.set_keep_python_script_alive(True);level.editor_request_begin_play();started=time.monotonic();phase={'gen':None,'end':None,'busy':False}
def run():
 global world,flow,pc,pawn,interaction,sub
 while not editor.get_game_world():yield
 world=editor.get_game_world();flow=unreal.GameplayStatics.get_all_actors_of_class(world,cls(FLOW))[0];pc=unreal.GameplayStatics.get_player_controller(world,0);pawn=unreal.GameplayStatics.get_player_pawn(world,0)
 profile=os.environ.get('MVP_WEEK_PROFILE')=='1'
 if profile:
  unreal.SystemLibrary.execute_console_command(world,'au.MinLogTimeBetweenUnderrunWarnings 0')
  unreal.SystemLibrary.execute_console_command(world,'CSVProfile Start')
 if os.environ.get('MVP_COLD_TITLE')=='1':
  from ending_runtime_support import new_game
  yield from wait(lambda:flow.get_editor_property('FrontEndInputReady'),12)
  if profile:
   settled=time.monotonic()+2
   while time.monotonic()<settled:yield
  yield from capture_view(world,'title-cold')
  world,flow,pc,pawn=yield from new_game(editor,flow);R['cold_title_to_fresh_new_game']=True
 observer.call_method(bind_name,args=(flow,))
 interaction=pawn.call_method('AddComponentByClass',args=(unreal.WidgetInteractionComponent.static_class(),False,unreal.Transform(),False));interaction.set_component_tick_enabled(False);interaction.activate(True)
 lib=unreal.get_default_object(unreal.load_class(None,'/Script/Engine.SubsystemBlueprintLibrary'));sub=lib.call_method('GetLocalPlayerSubSystemFromPlayerController',args=(pc,unreal.EnhancedInputLocalPlayerSubsystem.static_class()))
 from prologue_validation_support import exercise_opening
 def advance(panel):yield from click(panel,'Continue')
 def capture_opening(label):yield from capture_view(world,label)
 if DAY7_ONLY:flow.call_method('BeginDay7Fixture');R['opening']='unsaved Day7 entry fixture'
 else:R['opening']=yield from exercise_opening(world,flow,pc,pawn,advance,capture_opening)
 save()
 tt=flow.get_editor_property('TurntableRef');shelf=unreal.GameplayStatics.get_all_actors_of_class(world,cls(SHELF))[0]
 home=pawn.get_actor_transform();home_control=pc.get_control_rotation();previous_day=0;previous_bgm_id=None
 for index in (range(15,17)if DAY7_ONLY else range(17)):
  yield from wait(lambda:len(widgets(DU))==1,35)
  verify_modal_input(widgets(DU)[0])
  assert not tt.get_editor_property('HasRecord') and str(struct_value(tt.get_editor_property('CurrentRecord'),'RecordID'))=='None'
  customer=flow.get_editor_property('ActiveCustomer');assert customer
  assert len(unreal.GameplayStatics.get_all_actors_of_class(world,cls(CUSTOMER)))==1,'Duplicate customer'
  current_day=flow.get_editor_property('CurrentDay');visit=flow.get_editor_property('ActiveVisit')
  if current_day!=previous_day or index==0:
   assert flow.get_editor_property('StoreBGMRef')is None and not flow.get_editor_property('StoreBGMRequested')
   assert str(flow.get_editor_property('CurrentStoreBGMRecordID'))=='None'
   if current_day>0:
    assert not tt.get_editor_property('HasRecord')and str(struct_value(tt.get_editor_property('CurrentRecord'),'RecordID'))=='None'
   R.setdefault('day_audio_reset',[]).append(current_day)
  elif previous_bgm_id:
   ambient=flow.get_editor_property('StoreBGMRef');assert ambient and ambient.is_playing()
   assert str(flow.get_editor_property('CurrentStoreBGMRecordID'))==previous_bgm_id
   ok,prior=flow.get_editor_property('RecordCatalogue').call_method('ResolvePlayableRecord',args=(previous_bgm_id,));assert ok and ambient.get_editor_property('sound')==struct_value(prior,'Audio')
   R.setdefault('dialogue_bgm',[]).append({'customer_index':index,'record':previous_bgm_id,'component':ambient.get_path_name()})
  dialogue_bgm=flow.get_editor_property('StoreBGMRef')
  dialogue_bgm_path=dialogue_bgm.get_path_name()if dialogue_bgm else None
  dialogue_finish_count=observer.get_editor_property('NaturalBGMFinishes')
  if dialogue_bgm:observer.call_method(ambient_bind_name,args=(dialogue_bgm,))
  dialogue_bgm=None
  if index==0:
   assert current_day==0 and visit is None and not flow.get_editor_property('TutorialComplete')
   expected=('TUTORIAL',0,0,0)
  else:
   expected=EXPECTED[index-1];assert flow.get_editor_property('TutorialComplete')
   actual=(str(visit.get_editor_property('CustomerID')),visit.get_editor_property('VisitNumber'),current_day,visit.get_editor_property('OrderInDay'))
   assert actual==expected,(actual,expected)
   assert flow.get_editor_property('CurrentCustomerIndex')==expected[3]-1
   profile=customer.get_editor_property('CustomerProfile');field_name=re.search(r'CustomerID_[A-Za-z0-9_]+(?==)',profile.export_text()).group(0)
   assert str(profile.get_editor_property(field_name))==expected[0],profile.export_text()
  if HISTORY_TEST:memory.before(flow,expected,index)
  customer_class=customer.get_class().get_name()
  assert customer_class==BY_CLASS.get(expected[0],'BP_Customer01')+'_C',(expected,customer_class)
  if visit:assert customer.get_class()==visit.get_editor_property('CustomerClass')
  attire=check_customer_attire(customer,expected[0])
  if attire:R.setdefault('phase3_attire',[]).append({'visit':expected[:2],**attire})
  actor_path=customer.get_path_name();assert actor_path not in [x['actor'] for x in R['spawns']]
  R['spawns'].append({'actor':actor_path,'class':customer_class,'id':expected[0],'visit':expected[1],'day':expected[2],'order':expected[3]});R['events']=observed();save();unreal.log('DAY_VALIDATION_VISIT '+str(expected))
  # Direct negative probes must not advance or produce another pawn.
  before=(flow.get_editor_property('CurrentDay'),flow.get_editor_property('CurrentCustomerIndex'),flow.get_editor_property('ActiveCustomer'))
  for _ in range(3):
   flow.call_method('SpawnQueuedCustomer');flow.call_method('SpawnTutorialCustomer');flow.call_method('HandleCustomerExited');flow.call_method('EndCurrentDay');flow.call_method('FinishDayTransition')
  assert before==(flow.get_editor_property('CurrentDay'),flow.get_editor_property('CurrentCustomerIndex'),flow.get_editor_property('ActiveCustomer'))
  manager=flow.get_editor_property('DialogueManagerRef')
  shot=flow.get_editor_property('DialogueCamera')
  camera=unreal.GameplayStatics.get_player_camera_manager(world,0)
  distance=(camera.get_camera_location()-shot.get_actor_location()).length()
  orientation=unreal.MathLibrary.normalized_delta_rotator(camera.get_camera_rotation(),shot.get_actor_rotation())
  assert pc.get_view_target()==shot and distance<.5 and max(abs(orientation.pitch),abs(orientation.yaw),abs(orientation.roll))<.11
  assert pawn.get_editor_property('hidden') and manager.get_editor_property('CurrentLineIndex')==1
  first_frame=None
  if index in (0,1):
   first_frame=OUT.with_name(OUT.stem+'-'+expected[0]+'-first-dialogue.png')
   unreal.SystemLibrary.execute_console_command(world,'Shot showui filename="'+str(first_frame)+'" -nosuffix')
  elif expected[0]=='J':
   first_frame=OUT.with_name(OUT.stem+'-J1-line1.png')
  R.setdefault('first_dialogue_frames',[]).append({'customer':expected[0],'visit':expected[1],
   'camera_error_cm':distance,'pawn_hidden':True,'capture':str(first_frame) if first_frame else None})
  if index==0:assert str(struct_value(customer.get_editor_property('CustomerProfile'),'CustomerID'))=='TUTORIAL' and str(manager.get_editor_property('ActiveSequenceID'))=='TUTORIAL_Training'
  if index==1:assert list(map(str,manager.get_editor_property('DialogueList')))==['C01_Quiet_%02d'%i for i in range(1,6)] and str(manager.get_editor_property('ActiveSequenceID'))=='A_Visit1'
  R.setdefault('dialogue_sequences',[]).append({'customer':expected[0],'visit':expected[1],'sequence':str(manager.get_editor_property('ActiveSequenceID')),'rows':list(map(str,manager.get_editor_property('DialogueList')))})
  sequence_rows=list(map(str,manager.get_editor_property('DialogueList')))
  if expected[0]=='A'and expected[1]in (2,3):
   from customer_a_validation_support import expected_a_rows
   def previous_result(num):
    e=flow.call_method('GetRecommendationForVisit',args=('A',num));return str(e.get_editor_property('RecommendationResult'))if e else None
   assert str(manager.get_editor_property('ActiveSequenceID'))=='A_Visit'+str(expected[1])
   assert sequence_rows==integrated_rows(expected_a_rows(expected[1],previous_result(1),previous_result(2)if expected[1]==3 else None),*expected[:2])
  elif expected[0]=='B':
   from customer_b_validation_support import expected_b_rows
   def previous_b_result(num):
    e=flow.call_method('GetRecommendationForVisit',args=('B',num));return str(e.get_editor_property('RecommendationResult'))if e else None
   assert str(manager.get_editor_property('ActiveSequenceID'))=='B_V'+str(expected[1])
   assert sequence_rows==integrated_rows(expected_b_rows(expected[1],previous_b_result(1)if expected[1]>1 else None,previous_b_result(2)if expected[1]==3 else None),*expected[:2])
  elif expected[0]in ('C','D'):
   from customer_cd_validation_support import expected_cd_rows
   prior=flow.call_method('GetRecommendationForVisit',args=(expected[0],1))if expected[1]==2 else None
   assert str(manager.get_editor_property('ActiveSequenceID'))==expected[0]+'_V'+str(expected[1])
   assert sequence_rows==integrated_rows(expected_cd_rows(expected[0],expected[1],str(prior.get_editor_property('RecommendationResult'))if prior else None),*expected[:2])
  elif expected[0]in ('I','J'):
   assert str(manager.get_editor_property('ActiveSequenceID'))==expected[0]+'_V1'
   assert sequence_rows==expected_ij_rows(expected[0])
   assert not flow.call_method('GetActiveVisitMemory')[3]and not flow.get_editor_property('NarrativeMemoryVisits')
  elif expected[0]in ('E','F','G','H'):
   from customer_efgh_validation_support import expected_efgh_rows
   assert str(manager.get_editor_property('ActiveSequenceID'))==expected[0]+'_V1'
   assert sequence_rows==expected_efgh_rows(expected[0])
   assert not flow.call_method('GetActiveVisitMemory')[3]and not flow.get_editor_property('NarrativeMemoryVisits')
  else:assert len(sequence_rows)==5
  active_profile=customer.get_editor_property('CustomerProfile')
  profile_tags=[str(struct_value(active_profile,k))for k in ('Mood','MusicPreference','Personality')]
  from customer_cd_validation_support import PROFILES
  from customer_efgh_validation_support import PROFILES as SINGLE_PROFILES
  PROFILES={**PROFILES,**SINGLE_PROFILES,**IJ_PROFILES}
  expected_tags=list(PROFILES[expected[0]])if expected[0]in PROFILES else ['Restless'if expected[1]==1 else 'Quiet','Electronic','Adventurous']if expected[0]=='B'else ['Quiet','Jazz','Traditional']
  if index==0:expected_tags=TUTORIAL['profile']
  assert profile_tags==expected_tags
  R.setdefault('runtime_profiles',[]).append({'customer':expected[0],'visit':expected[1],'tags':profile_tags})
  lines=0;seen=[]
  while widgets(DU):
   lines+=1;assert lines<=len(sequence_rows)
   seen.append(str(widgets(DU)[0].get_editor_property('DialogueText').get_text()))
   if expected[0]=='A'and expected[1]in (2,3):
    capture=OUT.with_name(OUT.stem+'-A'+str(expected[1])+'-line'+str(lines)+'.png')
    unreal.SystemLibrary.execute_console_command(world,'Shot showui filename="'+str(capture)+'" -nosuffix')
    R.setdefault('a_revisit_ui_captures',[]).append(str(capture));yield from frames(4)
   if expected[0]=='B':
    capture=OUT.with_name(OUT.stem+'-B'+str(expected[1])+'-line'+str(lines)+'.png')
    unreal.SystemLibrary.execute_console_command(world,'Shot showui filename="'+str(capture)+'" -nosuffix')
    R.setdefault('b_ui_captures',[]).append(str(capture));yield from frames(4)
   if expected[0]in ('C','D'):
    capture=OUT.with_name(OUT.stem+'-'+expected[0]+str(expected[1])+'-line'+str(lines)+'.png')
    unreal.SystemLibrary.execute_console_command(world,'Shot showui filename="'+str(capture)+'" -nosuffix')
    R.setdefault('cd_ui_captures',[]).append(str(capture));yield from frames(4)
   if expected[0]in SINGLE_PROFILES or expected[0]in IJ_PROFILES:
    capture=OUT.with_name(OUT.stem+'-'+expected[0]+'1-line'+str(lines)+'.png')
    unreal.SystemLibrary.execute_console_command(world,'Shot showui filename="'+str(capture)+'" -nosuffix')
    R.setdefault('efgh_ui_captures',[]).append(str(capture));yield from frames(4)
   yield from click(widgets(DU)[0],'Next')
  assert lines==len(sequence_rows)
  history_context=flow.call_method('GetActiveVisitMemory')
  previous_grade=None
  if history_context[3]:
   prior_id=str(history_context[4].get_editor_property('RecordID'))
   previous_grade=str(history_context[4].get_editor_property('RecommendationResult'))
   found,prior=flow.get_editor_property('RecordCatalogue').call_method('ResolveRecord',args=(prior_id,))
   assert found
   prior_title=str(struct_value(prior,'Title'))
   first=seen[0].split('\n지난 추천 음반 ',1)[0]
   assert seen[0]==memory_line(first,prior_title),(expected,prior_id,seen[0])
   assert all('\n지난 추천 음반 ' not in line for line in seen[1:])
   R.setdefault('memory_titles',[]).append({'visit':expected[:2],'record':prior_id,'title':prior_title,'first_line':seen[0]})
   seen[0]=first
  else:
   assert all('\n지난 추천 음반 ' not in line for line in seen)
  if expected[0]=='A'and expected[1]in (2,3):
   authored=json.loads((Path(unreal.Paths.project_dir())/'Scripts/Unreal/customer_a_dialogue.json').read_text(encoding='utf-8-sig'))['rows']
   assert seen==[expected_lines(*expected[:2],authored)[row]for row in sequence_rows]
  if expected[0]=='B':
   authored=json.loads((Path(unreal.Paths.project_dir())/'Scripts/Unreal/customer_b_dialogue.json').read_text(encoding='utf-8-sig'))['rows']
   assert seen==[expected_lines(*expected[:2],authored)[row]for row in sequence_rows]
  if expected[0]in ('C','D'):
   authored=json.loads((ROOT/'Scripts/Unreal/customer_cd_dialogue.json').read_text(encoding='utf-8-sig'))[expected[0]]['rows']
   assert seen==[expected_lines(*expected[:2],authored)[row]for row in sequence_rows]
  if expected[0]in SINGLE_PROFILES:
   authored=json.loads((ROOT/'Scripts/Unreal/customer_efgh_dialogue.json').read_text(encoding='utf8'))[expected[0]]['rows']
   assert seen==[expected_lines(*expected[:2],authored)[row]for row in sequence_rows]
  if expected[0]in IJ_PROFILES:assert seen==list(IJ_DATA[expected[0]]['rows'].values())
  if index==1:assert digest(seen)==REFERENCE['a1_display_lines_sha256']
  if index==0:assert all(seen[sequence_rows.index(key)]==value for key,value in expected_lines('TUTORIAL',0,TUTORIAL['rows']).items())
  assert not manager.get_editor_property('DialogueList') and manager.get_editor_property('ActiveDialogueSource') is None and manager.get_editor_property('PendingDialogueSource') is None
  assert pc.get_view_target()==pawn and not pc.get_editor_property('show_mouse_cursor')
  verify_modal_input(None)
  if current_day:
   hud=flow.get_editor_property('ExploreHudRef');assert hud and hud.is_in_viewport()
   yield from wait(lambda:hud.is_visible(),2)
   day_label=str(hud.get_editor_property('DayText').get_text())
   progress=str(hud.get_editor_property('ProgressText').get_text())
   assert day_label==f'DAY {current_day} / 07'
   assert progress==f'응대 {expected[3]-1} / {len(flow.get_editor_property("CustomerQueue"))} 완료'
   if index in (1,2):
    bgm_id=flow.get_editor_property('CurrentStoreBGMRecordID')
    track=hud.get_editor_property('TrackText')
    if str(bgm_id)=='None':assert not track.get_parent().get_parent().is_visible()
    else:
     valid_track, bgm_record=flow.call_method('ResolveRecommendationRecord',args=(bgm_id,));assert valid_track
     assert str(track.get_text())==str(struct_value(bgm_record,'Title'))
    settle=time.monotonic()+.45
    while time.monotonic()<settle:yield
    yield from capture_view(world,'explore-'+expected[0]+str(expected[1]))
   R.setdefault('live_hud',[]).append({'visit':expected[:2],'day':day_label,'progress':progress})
  if index==0:
   from prologue_validation_support import verify_tutorial_selection_hint
   R['tutorial_selection_hint']=yield from verify_tutorial_selection_hint(world,flow,pc,pawn,interaction,shelf)
   verify_modal_input(None)
   yield from interact(tt,TU,expect_open=False)
   verify_modal_input(None)
   hint=flow.get_editor_property('MissingRecordHintRef')
   assert hint and hint.is_in_viewport() and str(hint.get_editor_property('ScoreStatus').get_text())=='먼저 LP를 고르세요.'
   R['empty_turntable_rejected']=True
   if '-nullrhi' not in unreal.SystemLibrary.get_command_line().lower():
    capture=OUT.with_name(OUT.stem+'-unselected-turntable.png')
    unreal.SystemLibrary.execute_console_command(world,'Shot showui filename="'+str(capture)+'" -nosuffix')
    R['empty_turntable_capture']=str(capture);yield from frames(4)
  yield from interact(shelf,SU)
  choice=(2 if index==1 else index%3+1)if HISTORY_TEST else index%3+1
  if expected[0]=='B':choice=3 if expected[1]==1 else 4
  elif expected[0]in ('C','G'):choice=5
  elif expected[0]in ('D','H'):choice=6
  elif expected[0]in SINGLE_PROFILES:choice={'E':2,'F':3}[expected[0]]
  elif expected[0]in IJ_PROFILES:choice={'BEST':{'I':4,'J':1},'GOOD':{'I':3,'J':2},'POOR':{'I':1,'J':3}}[os.environ.get('MVP_DAY7_GRADE','BEST')][expected[0]]
  if expected[0] in BY_CLASS:
   probe_choices=json.loads(os.environ.get('MVP_CUSTOMER_MODEL_CHOICES','{}'))
   choice=probe_choices.get(expected[0]+str(expected[1]),choice)
  phase3_choices=json.loads(os.environ.get('MVP_PHASE3_CHOICES','{}'))
  choice=phase3_choices.get(expected[0]+str(expected[1]),choice)
  if SOUNDTRACK_TEST:choice=CHOICES.get(expected[0]+str(expected[1]),choice)
  ids=RECORD_IDS;selection=widgets(SU)[0]
  if index==0:
   choice=int(TUTORIAL['training_record'][-1])
  verify_modal_input(selection)
  hud=flow.get_editor_property('ExploreHudRef')
  if hud:assert hud.get_visibility()==unreal.SlateVisibility.COLLAPSED
  shelf_camera=flow.get_editor_property('ShelfPresentationCamera')
  camera_manager=unreal.GameplayStatics.get_player_camera_manager(world,0)
  yield from wait(lambda:pc.get_view_target()==shelf_camera and
                  (camera_manager.get_camera_location()-shelf_camera.get_actor_location()).length()<1,3)
  assert flow.get_editor_property('MissingRecordHintRef') is None
  assert list(map(str,flow.call_method('GetActiveCandidateRecordIDs')))==ids
  assert list(map(str,selection.get_editor_property('ResolvedCandidateIDs')))==ids
  card_evidence=[]
  for slot,identity in enumerate(ids,1):
   card=selection.get_editor_property('CardRecord'+str(slot));button=selection.get_editor_property(f'BTN_LP{slot:02}')
   assert str(struct_value(card,'RecordID'))==identity and button.get_is_enabled()
   cover=struct_value(card,'Cover');image=selection.get_editor_property('RecordCover'+str(slot))
   assert image.get_editor_property('brush').get_editor_property('resource_object')==cover
   assert cover and image.is_visible()
   card_evidence.append({'slot':slot,'record':identity,'cover':cover.get_path_name()if cover else None})
  capture=OUT.with_name(OUT.stem+'-'+expected[0]+str(expected[1])+'-candidates.png')
  unreal.SystemLibrary.execute_console_command(world,'Shot showui filename="'+str(capture)+'" -nosuffix');yield from frames(4)
  R.setdefault('candidate_ui',[]).append({'customer':expected[0],'visit':expected[1],'cards':card_evidence,'capture':str(capture)})
  yield from wait(lambda:selection.get_editor_property('BTN_LP01').has_keyboard_focus(),1.5)
  from phase3_recommendation import A1_SHELF_NOTE, expected_visit_score
  assert str(selection.get_editor_property('ShelfQuote').get_text())==(A1_SHELF_NOTE if index==1 else seen[-1])
  from customer_b_validation_support import expected_result,expected_score
  matrix=[]
  for rid in RECORD_IDS:
   valid_record,canonical=flow.call_method('ResolveRecommendationRecord',args=(rid,));assert valid_record and str(struct_value(canonical,'RecordID'))==rid
   base=manager.call_method('CalculateLPScore',args=tuple(str(struct_value(canonical,key)) for key in ('Mood','Genre','Theme')))
   target=(expected_score(expected[0],expected[1],int(rid[2:])) if index else score_for_tags(TUTORIAL['profile'],canonical_record(canonical)))
   assert base==target,(expected,rid,base,target)
   actual=flow.call_method('ResolveVisitRecommendationScore',args=(base,visit,rid))
   target=expected_visit_score(target,*expected[:2],rid)
   grade=str(flow.call_method('ClassifyRecommendationScore',args=(actual,)))
   assert actual==target and grade==expected_result(target),(expected,rid,actual,target,grade)
   matrix.append({'record':rid,'base_score':base,'score':actual,'grade':grade})
  assert any(row['grade']=='BEST' for row in matrix)
  assert not flow.call_method('ResolveRecommendationRecord',args=('INVALID_RECORD',))[0]
  R.setdefault('live_recommendation_matrix',[]).append({'visit':expected[:2],'rows':matrix})
  def capture_shelf(label):
   image_path=OUT.with_name(OUT.stem+'-'+expected[0]+str(expected[1])+'-'+label+'.png')
   unreal.SystemLibrary.execute_console_command(world,'Shot showui filename="'+str(image_path)+'" -nosuffix')
   yield from frames(4)
  recording=index==0 and os.environ.get('MVP_PHASE2_RECORD_PREVIEW')=='1'
  if recording:unreal.AudioMixerLibrary.start_recording_output(world,10)
  browse=yield from browse_shelf(world,flow,tt,selection,click,wait,capture_shelf,index)
  if recording:
   unreal.AudioMixerLibrary.stop_recording_output(world,unreal.AudioRecordingExportType.WAV_FILE,OUT.stem+'-preview-output',str(OUT.parent))
   R['audio_output_capture']=str(OUT.with_name(OUT.stem+'-preview-output.wav'))
  R.setdefault('shelf_browsing',[]).append({'visit':expected[:2],**browse})
  if index==1:
   before=snapshot(flow,tt)
   interaction.set_focus(selection);selection.set_keyboard_focus();yield from frames(2)
   escape=unreal.Key();escape.import_text('Escape');assert interaction.press_and_release_key(escape)
   yield from wait(lambda:not widgets(SU),4)
   stopped(selection);verify_modal_input(None);assert snapshot(flow,tt)==before
   assert pc.get_view_target()==pawn
   R['preview_escape_cleanup']=True
   yield from interact(shelf,SU);selection=widgets(SU)[0]
   verify_modal_input(selection)
  if dialogue_bgm_path:
   ambient=flow.get_editor_property('StoreBGMRef');assert ambient and ambient.is_playing()
   assert str(flow.get_editor_property('CurrentStoreBGMRecordID'))==previous_bgm_id
   ok,prior=flow.get_editor_property('RecordCatalogue').call_method('ResolvePlayableRecord',args=(previous_bgm_id,));assert ok and ambient.get_editor_property('sound')==struct_value(prior,'Audio')
   finishes=observer.get_editor_property('NaturalBGMFinishes')-dialogue_finish_count
   if ambient.get_path_name()!=dialogue_bgm_path:
    assert finishes>0,'Dialogue restarted BGM without natural audio completion'
    R.setdefault('natural_dialogue_loops',[]).append({'customer_index':index,'record':previous_bgm_id,'before':dialogue_bgm_path,'after':ambient.get_path_name(),'natural_finishes':finishes})
   else:assert finishes==0
   assert len([a for a in unreal.ObjectIterator(unreal.AudioComponent)if a.is_playing()and a.get_world()==world])==1
  selected_id=f'RS{choice:03}';slot=ids.index(selected_id)+1
  selected_record=selection.get_editor_property('CardRecord'+str(slot));selected_audio=struct_value(selected_record,'Audio');assert selected_audio
  old_bgm=flow.get_editor_property('StoreBGMRef');old_bgm_path=old_bgm.get_path_name()if old_bgm else None
  old_bgm=None
  yield from click(selection,f'BTN_LP{slot:02}')
  if index==3:
   yield from click(selection,'PreviewButton');preview_state(selection,selected_audio)
  yield from click(selection,'RecommendButton')
  stopped(selection)
  assert pc.get_view_target()==pawn
  after=snapshot(flow,tt)
  flow.call_method('HandleRecordSelected',args=(selected_record,))
  assert snapshot(flow,tt)==after
  verify_modal_input(None)
  assert not flow.get_editor_property('StoreBGMRequested')
  score=expected_score(expected[0],expected[1],choice)
  if index==0:score=score_for_tags(TUTORIAL['profile'],canonical_record(selected_record))
  score=expected_visit_score(score,*expected[:2],selected_id)
  assert flow.get_editor_property('RawRecommendationScore')==score
  assert str(struct_value(tt.get_editor_property('CurrentRecord'),'RecordID'))==selected_id
  assert struct_value(tt.get_editor_property('CurrentRecord'),'Audio')==selected_audio
  if HISTORY_TEST:memory.selected(flow)
  yield from interact(tt,TU);panel=widgets(TU)[0]
  verify_modal_input(panel)
  rpm=(33,45,78)[index%3]
  captures=OUT.with_name(OUT.stem+'-'+expected[0]+str(expected[1])+'-physical') if index in (0,3,4) else None
  actions=yield from play_physical(world,pc,tt,panel,rpm=rpm,capture=captures)
  R.setdefault('physical_cycles',[]).append({'visit':expected[:2],'rpm':rpm,'steps':actions})
  audio=tt.get_editor_property('PlaybackAudio');assert audio and audio.is_playing()
  listening_panel=flow.get_editor_property('ListeningWidgetRef')
  assert listening_panel and listening_panel.is_in_viewport() and not widgets(TU)
  assert not pc.get_editor_property('enable_click_events')
  playback_observed=unreal.GameplayStatics.get_time_seconds(world)
  if SOUNDTRACK_TEST:
   assert pc.get_view_target()==tt and tt.get_editor_property('PhysicalCamera').is_active()
   if index in (0,1,8,9,16):yield from capture_view(world,f'{expected[0]}{expected[1]}-platter-intro')
  assert pawn.get_editor_property('hidden')
  assert str(listening_panel.get_editor_property('RecordTitle').get_text())==str(struct_value(selected_record,'Title'))
  assert str(listening_panel.get_editor_property('ListeningArtist').get_text())==str(struct_value(selected_record,'Artist'))
  verify_modal_input(listening_panel)
  yield from wait(lambda:listening_panel.get_editor_property('ListenThrough').has_keyboard_focus(),1.5)
  assert flow.get_editor_property('StoreBGMRef')is None
  assert old_bgm_path not in [a.get_path_name()for a in unreal.ObjectIterator(unreal.AudioComponent)if a.is_playing()and a.get_world()==world],'Previous BGM overlaps Listening'
  assert audio.get_editor_property('sound')==selected_audio,(selected_id,audio.get_editor_property('sound'),selected_audio)
  record_mesh=tt.get_editor_property('Record');assert record_mesh.is_visible()
  sample_at=unreal.GameplayStatics.get_time_seconds(world)
  last_yaw=record_mesh.get_editor_property('relative_rotation').yaw
  while unreal.GameplayStatics.get_time_seconds(world)-sample_at < .12:yield
  spun=abs((record_mesh.get_editor_property('relative_rotation').yaw-last_yaw+180)%360-180)
  actual_speed=spun/(unreal.GameplayStatics.get_time_seconds(world)-sample_at)
  assert abs(actual_speed-rpm*6)<rpm*.9,(rpm,actual_speed)
  R['physical_cycles'][-1]['lp_degrees_per_second']=actual_speed
  listening_mode=({'B2':'full','C2':'skip'}.get(expected[0]+str(expected[1]),'default')
                  if os.environ.get('MVP_LISTENING_VARIANTS')=='1' else 'default')
  if not (SOUNDTRACK_TEST and listening_mode=='skip'):
   yield from wait(lambda:pc.get_view_target()==flow.get_editor_property('DialogueCamera'),3)
   if SOUNDTRACK_TEST:
    camera_elapsed=unreal.GameplayStatics.get_time_seconds(world)-playback_observed
    assert .7<=camera_elapsed<2.5,camera_elapsed
    R['physical_cycles'][-1]['platter_intro_seconds']=camera_elapsed
    if index in (0,1,8,16):
     camera=flow.get_editor_property('DialogueCamera')
     yield from wait(lambda:(camera_manager.get_camera_location()-camera.get_actor_location()).length()<.6,3)
     yield from capture_view(world,f'{expected[0]}{expected[1]}-customer-listening')
  if SOUNDTRACK_TEST and listening_mode=='full':
   yield from click(listening_panel,'ListenThrough')
   assert flow.get_editor_property('ListenThroughRequested')
  listen_start=unreal.GameplayStatics.get_time_seconds(world)
  if SOUNDTRACK_TEST:listen_start=playback_observed
  if listening_mode=='full':
   if not SOUNDTRACK_TEST:yield from click(listening_panel,'ListenThrough')
   assert flow.get_editor_property('ListenThroughRequested')
   flow.call_method('AutoEndListening')
   assert not flow.get_editor_property('ListeningEndRequested'),'The old short timer ended a full track'
   capture=OUT.with_name(OUT.stem+'-listen-through.png')
   unreal.SystemLibrary.execute_console_command(world,'Shot showui filename="'+str(capture)+'" -nosuffix')
   # Renderer or mixer stalls can make wall time longer than the track's world-time duration.
   # The elapsed assertion below still gates the natural ending against the track itself.
   yield from wait(lambda:flow.get_editor_property('ListeningEndRequested'),
                   selected_audio.get_editor_property('duration')+45)
   if listening_panel.is_in_viewport():
    # Race a duplicate widget event with the already-observed natural audio EOF.
    listening_panel.get_editor_property('FinishListening').get_editor_property('on_clicked').broadcast()
  elif listening_mode=='skip':
   if SOUNDTRACK_TEST:assert pc.get_view_target()==tt,'Skip must begin during the platter shot'
   yield from click(listening_panel,'FinishListening')
   assert flow.get_editor_property('ListeningEndRequested')
   listening_panel.get_editor_property('FinishListening').get_editor_property('on_clicked').broadcast()
  yield from wait(lambda:len(widgets(RU))==1,16)
  elapsed=unreal.GameplayStatics.get_time_seconds(world)-listen_start
  if listening_mode=='full':
   duration=selected_audio.get_editor_property('duration')
   assert duration-.4<=elapsed<=duration+4,elapsed
  elif listening_mode=='skip':assert .5<=elapsed<7,elapsed
  else:assert 9.5<=elapsed<=14,elapsed
  assert not flow.get_editor_property('ListeningWidgetRef') and not pawn.get_editor_property('hidden')
  R.setdefault('listening_modes',[]).append({'visit':expected[:2],'mode':listening_mode,'seconds':elapsed})
  assert tt.get_editor_property('PlaybackAudio') is None
  result_bgm=flow.get_editor_property('StoreBGMRef');assert result_bgm and result_bgm.is_playing()
  assert result_bgm.get_editor_property('sound')==selected_audio and str(flow.get_editor_property('CurrentStoreBGMRecordID'))==selected_id
  result_bgm_path=result_bgm.get_path_name();result_finish_count=observer.get_editor_property('NaturalBGMFinishes')
  observer.call_method(ambient_bind_name,args=(result_bgm,));result_bgm=None
  if HISTORY_TEST:memory.result(flow,expected,index,choice)
  if DAY7_ONLY:
   from history_validation_support import payload
   before_history=[payload(x)for x in flow.get_editor_property('RecommendationHistory')]
   assert len(before_history)==index-14 and before_history[-1]['CustomerID']==expected[0]
   for _ in range(3):flow.call_method('HandleTurntableCompleted');flow.call_method('CommitRecommendationHistory')
   assert [payload(x)for x in flow.get_editor_property('RecommendationHistory')]==before_history
  result=widgets(RU)[0];assert result.get_editor_property('Continue').has_keyboard_focus()
  verify_modal_input(result)
  if index==0:yield from observe_result_input()
  feedback=str(result.get_editor_property('ScoreStatus').get_text())
  expected_feedback=phase3_feedback(*expected[:2],score,selected_id,previous_grade)
  assert feedback==expected_feedback,(expected,feedback,expected_feedback)
  reaction_copy=feedback.split('\n',1)[1]
  assert str(result.get_editor_property('ResultReaction').get_text())==reaction_copy
  grade_label=str(result.get_editor_property('ResultOutcome').get_text())
  assert grade_label==feedback.split('\n',1)[0].replace('취향 ','추천 ').replace(' 일치','점')
  R.setdefault('phase3_reactions',[]).append({'visit':expected[:2],'record':selected_id,
    'grade':expected_result(score),'text':reaction_copy})
  if expected[0]in IJ_PROFILES:
   feedback=str(result.get_editor_property('ScoreStatus').get_text());assert feedback.endswith(ij_feedback(expected[0],score).split('\n\n',1)[1])
   capture=OUT.with_name(OUT.stem+'-'+expected[0]+'1-result.png')
   unreal.SystemLibrary.execute_console_command(world,'Shot showui filename="'+str(capture)+'" -nosuffix');yield from frames(4)
   R.setdefault('ij_result_feedback',[]).append({'customer':expected[0],'score':score,'text':feedback,'capture':str(capture)})
  if expected[0]in ('A','B','C','D','E','F','G','H'):
   R.setdefault('b_result_feedback'if expected[0]=='B'else 'efgh_result_feedback'if expected[0]in SINGLE_PROFILES else 'cd_result_feedback',[]).append({'customer':expected[0],'visit':expected[1],'score':score,'text':feedback})
   capture=OUT.with_name(OUT.stem+'-'+expected[0]+str(expected[1])+'-result.png')
   unreal.SystemLibrary.execute_console_command(world,'Shot showui filename="'+str(capture)+'" -nosuffix');R.setdefault('b_ui_captures'if expected[0]=='B'else 'efgh_ui_captures'if expected[0]in SINGLE_PROFILES else 'cd_ui_captures',[]).append(str(capture));yield from frames(4)
  # Virtual Slate user activation; production owning-user focus is asserted above.
  yield from click(result,'Continue')
  verify_modal_input(None)
  store=flow.get_editor_property('StoreBGMRef');assert store and store.is_playing()
  if store.get_path_name()!=result_bgm_path:assert observer.get_editor_property('NaturalBGMFinishes')>result_finish_count,'Continue restarted BGM without natural completion'
  assert store.get_editor_property('sound')==selected_audio
  previous_day=current_day;previous_bgm_id=selected_id
  # Restore fixture-only approach location so the player cannot block the exit route.
  pawn.set_actor_transform(home,False,True);pc.set_control_rotation(home_control)
  yield from wait(lambda:flow.get_editor_property('ActiveCustomer') is None,15)
  if index==0 or (current_day and expected[3]==len(flow.get_editor_property('CustomerQueue')) and current_day<7):
   yield from wait(lambda:flow.get_editor_property('DayTransitionRef') is not None,4)
   phase='opening' if index==0 else 'closing'
   day_card=check_day_card(flow,phase,None if index==0 else str(struct_value(selected_record,'Title')))
   R.setdefault('day_cards',[]).append({'index':index,**day_card})
   yield from capture_view(world,f'day-{day_card["day"]}-{phase}')
   if index==0 or index==2:yield from capture_view(world,'day-transition-'+str(index))
   if index and current_day<7:
    yield from wait(lambda: str(flow.get_editor_property('DayPhase'))=='DayStarting'
                    and flow.get_editor_property('CurrentDay')==current_day+1,8)
    opening_card=check_day_card(flow,'opening')
    R['day_cards'].append({'index':index,**opening_card})
    yield from capture_view(world,f'day-{opening_card["day"]}-opening')
  if index==16 and flow.get_editor_property('EndingWidgetRef'):
   assert pc.get_view_target()==flow.get_editor_property('RecordPresentationCamera') and pawn.get_editor_property('hidden')
  else:
   assert pc.get_view_target()==pawn and not pawn.get_editor_property('hidden')
  assert pc.get_editor_property('show_mouse_cursor')==(index==16)
  assert not any(widgets(p) for p in (DU,SU,TU,RU))
  for _ in range(3):flow.call_method('HandleCustomerExited')
  R['cycles'].append({'id':expected[0],'visit':expected[1],'day':expected[2],'listening_to_result_seconds':elapsed,'choice':choice,'slot':slot,'candidates':ids,'audio':selected_audio.get_path_name(),'score':score,'store_bgm_played':True,'store_bgm_id':selected_id,'store_bgm_component':result_bgm_path,'no_overlap':True,'continue_no_restart':True,'recovered':True});R['events']=observed();save()
 if not DAY7_ONLY:
  expected_playback=set(RECORD_IDS if SOUNDTRACK_TEST else DATA['records'])
  assert expected_playback.issubset({f"RS{cycle['choice']:03}" for cycle in R['cycles']})
 R['modal_input_cycles_checked']=len(R['cycles'])
 yield from wait(lambda:flow.get_editor_property('FinalStoryEventTriggered'),8)
 events=observed();assert events['StartedDays']==events['EndedDays']==([7]if DAY7_ONLY else list(range(1,8))),events
 assert list(zip(events['FinishedIDs'],events['FinishedVisits']))==[(x[0],x[1]) for x in (EXPECTED[-2:]if DAY7_ONLY else EXPECTED)],events
 assert events['FinalEvents']==['FinalStoryEvent'],events
 for _ in range(5):flow.call_method('FinishDayTransition');flow.call_method('EndCurrentDay');flow.call_method('SpawnQueuedCustomer')
 until=time.monotonic()+1
 while time.monotonic()<until:yield
 assert observed()==events and flow.get_editor_property('CurrentDay')==7 and str(flow.get_editor_property('DayPhase'))=='FinalStoryEvent'
 assert flow.get_editor_property('ActiveCustomer') is None and not unreal.GameplayStatics.get_all_actors_of_class(world,cls(CUSTOMER))
 assert str(flow.get_editor_property('PresentationPhase'))=='EndingDialogue'
 assert flow.get_editor_property('StoreBGMRef')and flow.get_editor_property('StoreBGMRef').is_playing()
 assert str(flow.get_editor_property('CurrentStoreBGMRecordID'))==previous_bgm_id
 assert pc.get_view_target()==flow.get_editor_property('RecordPresentationCamera') and pawn.get_editor_property('hidden')
 record_mesh=tt.get_editor_property('Record')
 assert tt.get_editor_property('HasRecord') and tt.get_editor_property('SelectedRPM')>0 and record_mesh.is_visible()
 yaw_before=record_mesh.get_editor_property('relative_rotation').yaw
 until=time.monotonic()+.15
 while time.monotonic()<until:yield
 yaw_after=record_mesh.get_editor_property('relative_rotation').yaw
 assert abs((yaw_after-yaw_before+180)%360-180)>1.0,'Final LP mesh did not rotate'
 R['ending_record_motion']={'visible':True,'rpm':tt.get_editor_property('SelectedRPM'),'yaw_before':yaw_before,'yaw_after':yaw_after}
 before=pawn.get_actor_location();until=time.monotonic()+.35
 while time.monotonic()<until:
  sub.inject_input_vector_for_action(unreal.load_asset('/Game/Input/Actions/IA_Move'),unreal.Vector(0,-.25,0),[],[]);yield
 assert (pawn.get_actor_location()-before).length()<.5,'Ending leaked gameplay movement'
 R.update(events=events,final_day=7,queue_visits=2 if DAY7_ONLY else 16,tutorial_customers=0 if DAY7_ONLY else 1)
 if DAY7_ONLY:
  R['history']=[payload(x)for x in flow.get_editor_property('RecommendationHistory')]
  assert [x['CustomerID']for x in R['history']]==['I','J']
 if HISTORY_TEST:
  R['complete']=False;R['pass']=False
  R['history']=memory.finish(flow)
  assert events['MemoryIDs']==[x[0] for x in EXPECTED] and events['MemoryVisits']==[x[1] for x in EXPECTED]
  assert events['MemoryPrevious']==[int(x[1]>1) for x in EXPECTED]
 from ending_runtime_support import finish_ending,new_game
 R['complete']=False;R['pass']=False
 title_context=yield from finish_ending(editor,flow,interaction,R,OUT,captures=not DAY7_ONLY)
 fresh_world,fresh,fresh_pc,fresh_pawn=yield from new_game(editor,title_context[1])
 R['ending_to_credits_to_title']=True;R['title_new_game_fresh_world']=True
 if HISTORY_TEST:
  assert not fresh.get_editor_property('RecommendationHistory') and fresh.get_editor_property('CurrentDay')==0 and not fresh.get_editor_property('TutorialComplete')
  for identity in ('A','B','C','D','E','F','G','H','I','J'):
   assert not fresh.call_method('HasPreviousVisit',args=(identity,)) and not fresh.call_method('GetRecommendationHistory',args=(identity,))
  R['history']['new_game_fresh_session_empty']=True
  # Finish the new session's actual Tutorial too, rather than inferring Day1 from reset defaults.
  world,flow,pc,pawn=fresh_world,fresh,fresh_pc,fresh_pawn
  interaction=pawn.call_method('AddComponentByClass',args=(unreal.WidgetInteractionComponent.static_class(),False,unreal.Transform(),False));interaction.set_component_tick_enabled(False);interaction.activate(True)
  sub=lib.call_method('GetLocalPlayerSubSystemFromPlayerController',args=(pc,unreal.EnhancedInputLocalPlayerSubsystem.static_class()))
  R['restart_opening']=yield from exercise_opening(world,flow,pc,pawn,advance)
  restart_home=pawn.get_actor_transform();restart_control=pc.get_control_rotation()
  yield from wait(lambda:len(widgets(DU))==1,35)
  assert str(flow.get_editor_property('DialogueManagerRef').get_editor_property('ActiveSequenceID'))=='TUTORIAL_Training'
  for _ in range(5):yield from click(widgets(DU)[0],'Next')
  assert not widgets(DU)and not flow.get_editor_property('RecommendationHistory')
  shelf=unreal.GameplayStatics.get_all_actors_of_class(world,cls(SHELF))[0];tt=flow.get_editor_property('TurntableRef')
  yield from interact(shelf,SU);selection=widgets(SU)[0]
  training_slot=RECORD_IDS.index(TUTORIAL['training_record'])+1
  assert str(struct_value(selection.get_editor_property('CardRecord'+str(training_slot)),'RecordID'))==TUTORIAL['training_record']
  yield from click(selection,f'BTN_LP{training_slot:02}');yield from click(selection,'RecommendButton')
  yield from interact(tt,TU);panel=widgets(TU)[0]
  yield from play_physical(world,pc,tt,panel)
  assert tt.get_editor_property('PlaybackAudio')and tt.get_editor_property('PlaybackAudio').is_playing()
  yield from wait(lambda:len(widgets(RU))==1,16);assert not flow.get_editor_property('RecommendationHistory')
  yield from click(widgets(RU)[0],'Continue');pawn.set_actor_transform(restart_home,False,True);pc.set_control_rotation(restart_control)
  yield from wait(lambda:flow.get_editor_property('TutorialComplete')and flow.get_editor_property('CurrentDay')==1 and flow.get_editor_property('ActiveVisit')is not None,20)
  assert str(flow.get_editor_property('ActiveVisit').get_editor_property('CustomerID'))=='A'
  assert not flow.get_editor_property('RecommendationHistory')and not flow.get_editor_property('FinalStoryEventTriggered')
  assert str(flow.get_editor_property('PresentationPhase'))=='Playing'and flow.get_editor_property('EndingWidgetRef')is None and flow.get_editor_property('TitleWidgetRef')is None
  assert not tt.get_editor_property('HasRecord')and flow.get_editor_property('StoreBGMRef')is None
  R['restart_tutorial_to_day1']={'additional_new_session_tutorial_cycles':1,'day':1,'customer':'A','history':0,'audio_leak':False,'ui_leak':False}
  R['complete']=True;R['pass']=True
 if profile:
  unreal.SystemLibrary.execute_console_command(world,'CSVProfile Stop')
  yield from frames(12)
 R.update(complete=True,**{'pass':True})
 save()

def tick(delta):
 if phase['busy']:return
 phase['busy']=True
 try:
  if phase['end'] is not None:
   if time.monotonic()-phase['end']>3:
    unreal.unregister_slate_post_tick_callback(handle);unreal.EditorPythonScripting.set_keep_python_script_alive(False)
   return
  if phase['gen'] is None:phase['gen']=run()
  assert time.monotonic()-started<(1200 if SOUNDTRACK_TEST else 850),'Full week timeout'
  next(phase['gen'])
 except StopIteration:level.editor_request_end_play();phase['end']=time.monotonic()
 except Exception:R['fatal']=traceback.format_exc();R['pass']=False;R['complete']=True;save();level.editor_request_end_play();phase['end']=time.monotonic()
 finally:phase['busy']=False
handle=unreal.register_slate_post_tick_callback(tick)
