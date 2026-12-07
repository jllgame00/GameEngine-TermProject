"""Production six-sleeve UX and 96 independent GameFlow scoring assertions."""
import unreal,os,json,sys,time,traceback,itertools,hashlib
from pathlib import Path
ROOT=Path(unreal.Paths.project_dir());sys.path.insert(0,str(ROOT/'Scripts/Unreal'))
from narrative_graph_helpers import *
from narrative_validation_support import assert_reference_integrity,official_cover_path,returned_flag,struct_value
from record_expansion_support import SCORES,RECORD_IDS,candidates
from phase3_recommendation import ALTERNATIVES, expected_visit_score
from phase3_narrative_support import expected_feedback
FC='/Game/RecordShop/Core/Flow/BP_GameFlowManager.BP_GameFlowManager_C';MC='/Game/DialogueManager.DialogueManager_C'
VC='/Game/RecordShop/Data/Schedule/BP_CustomerVisitDefinition.BP_CustomerVisitDefinition_C';EC='/Game/RecordShop/Data/History/BP_RecommendationHistoryEntry.BP_RecommendationHistoryEntry_C'
CC='/Game/RecordShop/Characters/Customers/Common/BP_Customer.BP_Customer_C';C01='/Game/RecordShop/Characters/Customers/Customer01/Blueprints/BP_Customer01.BP_Customer01_C'
OUT=Path(os.environ['MVP_RESULT']);R={'complete':False,'pass':False,'scope':'real GFM six-record scoring, every visit official shelf order, browse-only details and explicit single commit; isolated fixtures, natural playback tested by full week','cases':[]}
def save():OUT.write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding='utf8')
def frames(n=2):
 for _ in range(n):yield
factory=unreal.BlueprintFactory();factory.set_editor_property('parent_class',unreal.Actor)
probe=unreal.AssetToolsHelpers.get_asset_tools().create_asset('BP_RecordExpansionProbe','/Game/RecordShop/Dev/RecordExpansionValidation',unreal.Blueprint,factory)
NT=L.get_basic_type_by_name('name');IT=L.get_basic_type_by_name('int');TT=L.get_basic_type_by_name('text');FT=L.get_object_reference_type(unreal.load_class(None,FC));NA=L.get_array_type(NT)
for key,typ in [('Lines',L.get_array_type(L.get_basic_type_by_name('string'))),('Speakers',L.get_array_type(L.get_basic_type_by_name('string'))),('Finishes',IT),('FlowRef',FT)]:assert L.add_member_variable(probe,key,typ)
g=function(probe,'SetFixture');a=inputs(g,[('Flow',FT),('Visit',L.get_object_reference_type(unreal.load_class(None,VC))),('History',L.get_array_type(L.get_object_reference_type(unreal.load_class(None,EC)))),('Profile',L.get_struct_type(unreal.load_asset('/Game/CustomerData')))])
end=g.find_graph_entry_pin()
for key,value in [('ActiveVisit',a['Visit']),('RecommendationHistory',a['History']),('CurrentDay',field(g,a['Visit'],'Day',VC))]:
 n=g.add_set_member_variable_node(key,FC);link(a['Flow'],pin(n,'self'));link(value,pin(n,key));link(end,n.find_execute_pin());end=n.find_then_pin()
n=g.add_set_member_variable_node('CustomerProfile',CC);link(field(g,a['Flow'],'ActiveCustomer',FC),pin(n,'self'));link(a['Profile'],pin(n,'CustomerProfile'));link(end,n.find_execute_pin());end=n.find_then_pin()
end=assign(g,end,'FlowRef',a['Flow']);end=clear(g,end,get(g,'Lines'));clear(g,end,get(g,'Speakers'))
eg=evgraph(probe)
unreal.log('SINGLE_VISIT_PROBE_BUILD_LINE')
line=signature_event(probe,'ObserveLine',[('Speaker',TT),('DialogueText',TT)])
end=line.find_then_pin()
for source,target in [('DialogueText','Lines'),('Speaker','Speakers')]:
 conv=call(eg,'/Script/Engine.KismetTextLibrary.Conv_TextToString');link(pin(line,source,True),pin(conv,'InText'));end=append(eg,end,get(eg,target),pin(conv,'ReturnValue',True))
unreal.log('SINGLE_VISIT_PROBE_BUILD_FINISH')
finish=signature_event(probe,'ObserveFinish',[]);assign(eg,finish.find_then_pin(),'Finishes',calc(eg,'Add_IntInt',A=get(eg,'Finishes'),B=1))
unreal.log('SINGLE_VISIT_PROBE_BUILD_BIND')
bind=signature_event(probe,'BindObservers',[('Flow',FT),('Manager',L.get_object_reference_type(unreal.load_class(None,MC)))]);end=bind.find_then_pin()
for title,event,target,kind in [('OnUpdateDialogueUI',line,'Manager',MC),('OnDialogueFinished',finish,'Manager',MC)]:
 node=action(eg,'Bind Event to '+title,[pin(bind,target,True)],unreal.load_class(None,kind));link(pin(event,'OutputDelegate',True),pin(node,'Delegate'));link(pin(bind,target,True),pin(node,'self'));link(end,node.find_execute_pin());end=node.find_then_pin()
unreal.log('SINGLE_VISIT_PROBE_FINAL_COMPILE')
assert L.compile_blueprint(probe);observer=unreal.get_default_object(probe.generated_class())
assert L.add_member_variable(probe,'Selections',NA)
eg=evgraph(probe);selected=signature_event(probe,'ObserveRecord',[('Record',L.get_struct_type(unreal.load_asset('/Game/RecordShop/Data/Structs/ST_RecordData')))])
split=action(eg,'Break ST Record Data',[pin(selected,'Record',True)]);link(pin(selected,'Record',True),pin(split,'ST_RecordData'));append(eg,selected.find_then_pin(),get(eg,'Selections'),struct_field(split,'RecordID'))
record_bind=signature_event(probe,'BindRecord',[('Widget',L.get_object_reference_type(unreal.load_class(None,'/Game/RecordShop/UI/RecordSelection/WBP_RecordSelect.WBP_RecordSelect_C')))])
n=action(eg,'Bind Event to On Record Selected',[pin(record_bind,'Widget',True)],unreal.load_class(None,'/Game/RecordShop/UI/RecordSelection/WBP_RecordSelect.WBP_RecordSelect_C'));link(pin(record_bind,'Widget',True),pin(n,'self'));link(pin(selected,'OutputDelegate',True),pin(n,'Delegate'));link(record_bind.find_then_pin(),n.find_execute_pin());assert L.compile_blueprint(probe);observer=unreal.get_default_object(probe.generated_class())
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem);level=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assert level.load_level('/Game/RecordShop/Maps/Greybox/L_RecordShop_Greybox');unreal.EditorPythonScripting.set_keep_python_script_alive(True);level.editor_request_begin_play()
started=time.monotonic();phase={'gen':None,'end':None,'busy':False}

UI='/Game/RecordShop/UI/RecordSelection/WBP_RecordSelect.WBP_RecordSelect_C'
RESULT_UI='/Game/RecordShop/UI/Result/WBP_Result_IntegrationFallback.WBP_Result_IntegrationFallback_C'

def profile_key(identity,visit):return 'B1'if identity=='F'or identity=='B'and visit==1 else {'G':'C','H':'D'}.get(identity,identity)if identity in ('A','B','C','D','E','G','H','I','J')else 'A'

def create_card(world,pc,widget_class=UI):return unreal.get_default_object(unreal.load_class(None,'/Script/UMG.WidgetBlueprintLibrary')).call_method('Create',args=(world,unreal.load_class(None,widget_class),pc))

def click(panel,name):
 panel.get_editor_property(name).get_editor_property('on_clicked').broadcast()

def check_card(panel,ids):
 assert panel.get_editor_property('CandidateSetReady') and list(map(str,panel.get_editor_property('ResolvedCandidateIDs')))==ids
 for index,identity in enumerate(ids,1):
  record=panel.get_editor_property(f'CardRecord{index}')
  assert str(struct_value(record,'RecordID'))==identity
  image=panel.get_editor_property(f'RecordCover{index}')
  title=panel.get_editor_property(f'SleeveTitle{index}')
  assert isinstance(image,unreal.Image) and isinstance(image.get_parent(),unreal.ScaleBox)
  assert isinstance(title,unreal.RichTextBlock)
  assert str(title.get_text())==str(struct_value(record,'Title'))
  cover=struct_value(record,'Cover')
  assert cover and cover.get_path_name()==official_cover_path(identity)
  assert image.get_editor_property('brush').get_editor_property('resource_object')==cover
  assert image.get_visibility()==unreal.SlateVisibility.HIT_TEST_INVISIBLE
  assert panel.get_editor_property(f'BTN_LP0{index}').get_is_enabled()
 assert panel.get_editor_property('RecommendButton').get_is_enabled()

def check_details(panel,index,identity):
 assert panel.get_editor_property('BrowsedIndex')==index
 record=panel.get_editor_property('BrowsedRecord')
 assert str(struct_value(record,'RecordID'))==identity
 for field in ('Title','Artist'):
  assert str(panel.get_editor_property('Detail'+field).get_text())==str(struct_value(record,field))
 assert str(panel.get_editor_property('DetailDescription').get_text()).strip()
 detail_cover=panel.get_editor_property('DetailCover').get_editor_property('brush').get_editor_property('resource_object')
 assert detail_cover==struct_value(record,'Cover')
 assert panel.get_editor_property(f'SleeveSelected{index}').get_visibility()==unreal.SlateVisibility.HIT_TEST_INVISIBLE

def run():
 while not editor.get_game_world():yield
 world=editor.get_game_world();flow=unreal.GameplayStatics.get_all_actors_of_class(world,unreal.load_class(None,FC))[0];flow.set_editor_property('EnableDaySchedule',False);pc=unreal.GameplayStatics.get_player_controller(world,0)
 for _ in range(3):flow.call_method('AdvancePrologue');yield from frames()
 deadline=time.monotonic()+40
 while True:
  dm=flow.get_editor_property('DialogueManagerRef')
  if dm and flow.get_editor_property('DialogueWidgetRef') and str(dm.get_editor_property('ActiveSequenceID'))=='TUTORIAL_Training':break
  assert time.monotonic()<deadline,('Tutorial dialogue is not ready',str(dm.get_editor_property('ActiveSequenceID')) if dm else None)
  yield
 for _ in range(5):flow.get_editor_property('DialogueWidgetRef').get_editor_property('Next').get_editor_property('on_clicked').broadcast();yield from frames()
 assert not flow.get_editor_property('RecommendationHistory')
 profile=unreal.get_default_object(unreal.load_class(None,C01)).get_editor_property('CustomerProfile');original=profile.export_text();state=flow.get_editor_property('CurrentState');cat=flow.get_editor_property('RecordCatalogue')
 week=unreal.load_asset('/Game/RecordShop/Data/Schedule/DA_TemporaryWeek')
 for day in week.get_editor_property('Days'):
  for visit in day.get_editor_property('Visits'):
   identity=str(visit.get_editor_property('CustomerID'));number=visit.get_editor_property('VisitNumber');authored_ids=candidates(identity,number)
   dm.call_method('CancelDialogueSequence');observer.call_method('SetFixture',args=(flow,visit,[],profile));flow.call_method('ApplyVisitContext');flow.call_method('PrepareRevisitMemory')
   assert list(map(str,flow.call_method('GetActiveCandidateRecordIDs')))==RECORD_IDS
   scores=[]
   result_widget=create_card(world,pc,RESULT_UI)
   result_cases=[]
   for rid in RECORD_IDS:
    found,record=cat.call_method('ResolvePlayableRecord',args=(rid,));assert found
    flow.call_method('SetGameFlowState',args=(state,));flow.call_method('ResetRawScore');flow.call_method('HandleRecordSelected',args=(record,))
    base_score=SCORES[profile_key(identity,number)][int(rid[-1])-1]
    score=expected_visit_score(base_score,identity,number,rid)
    assert flow.get_editor_property('RawScoreAvailable') and flow.get_editor_property('RawRecommendationScore')==score, (identity,number,rid,flow.get_editor_property('RawRecommendationScore'),score)
    assert dm.call_method('CalculateLPScore',args=tuple(str(struct_value(record,k))for k in ('Mood','Genre','Theme')))==base_score
    if (identity,number,rid) in ALTERNATIVES:
     assert base_score==1 and score==2
     for other in (0,2,3):
      assert flow.call_method('ResolveVisitRecommendationScore',args=(other,visit,rid))==other
     assert flow.call_method('ResolveVisitRecommendationScore',args=(1,visit,'INVALID_RECORD'))==1
     assert flow.call_method('ResolveVisitRecommendationScore',args=(1,None,rid))==1
    scores.append(score)
   for score in (0,2,3):
    result_widget.call_method('SetRawScoreDisplay',args=(True,score))
    text=str(result_widget.get_editor_property('ScoreStatus').get_text())
    assert text==expected_feedback(identity,number,score),(identity,number,score,text)
    grade_line,reaction_copy=text.split('\n',1)
    assert str(result_widget.get_editor_property('ResultReaction').get_text())==reaction_copy
    grade_label=str(result_widget.get_editor_property('ResultOutcome').get_text())
    assert grade_label==grade_line.replace('취향 ','추천 ').replace(' 일치','점'),(identity,number,score,grade_label)
    result_cases.append({'score':score,'reachable':min(scores)<2 if score==0 else score in scores,'text':text})
   panel=create_card(world,pc)
   assert returned_flag(panel.call_method('ConfigureRecordCandidates',args=(cat,RECORD_IDS)))
   panel.add_to_viewport(50);yield from frames(6)
   check_card(panel,RECORD_IDS);check_details(panel,1,RECORD_IDS[0])
   for _ in range(3):
    panel.call_method('InitializeDefaultCandidates')
    check_card(panel,RECORD_IDS);check_details(panel,1,RECORD_IDS[0])
   capture=None
   if '-nullrhi' not in unreal.SystemLibrary.get_command_line().lower():
    capture=OUT.with_name(OUT.stem+'-'+identity+str(number)+'-cards.png')
    unreal.SystemLibrary.execute_console_command(world,'Shot showui filename="'+str(capture)+'" -nosuffix')
    yield from frames(4)
   panel.remove_from_parent()
   grades=[SCORES[profile_key(identity,number)][RECORD_IDS.index(r)] for r in authored_ids]
   assert len(authored_ids)==len(set(authored_ids))==3
   if identity in ('D','H'):assert sorted(grades)==[0,1,3]
   elif not identity.startswith('TEMP_D7_'):
    assert sorted(grades)==[0,2,3] or (identity=='I' or identity=='B' and number>1) and sorted(grades)==[1,2,3]
   R['cases'].append(dict(id=identity,visit=number,shelf_ids=RECORD_IDS,scores=scores,
                          historical_candidates=authored_ids,historical_candidate_scores=grades,
                          capture=str(capture) if capture else None,result_cases=result_cases));save()
 assert len(R['cases'])==16 and all(len(case['scores'])==len(RECORD_IDS) for case in R['cases'])
 # Exercise the canonical shelf and all 18 historic permutation slots on six-card fixtures.
 permuted=('RS006','RS002','RS004')
 remaining=[record_id for record_id in RECORD_IDS if record_id not in permuted]
 fixtures=[(RECORD_IDS,range(1,7))]
 fixtures.extend(([*order,*remaining],range(1,4)) for order in itertools.permutations(permuted))
 for ids,slots in fixtures:
  for index in slots:
   identity=ids[index-1]
   panel=create_card(world,pc)
   assert returned_flag(panel.call_method('ConfigureRecordCandidates',args=(cat,ids)))
   panel.add_to_viewport(50);yield from frames(3);check_card(panel,ids)
   observer.call_method(str(record_bind.get_node_title()),args=(panel,))
   before=len(observer.get_editor_property('Selections'))
   click(panel,f'BTN_LP0{index}');yield from frames()
   assert len(observer.get_editor_property('Selections'))==before and panel.is_in_viewport()
   check_details(panel,index,identity)
   click(panel,'RecommendButton');yield from frames()
   assert len(observer.get_editor_property('Selections'))==before+1
   assert str(observer.get_editor_property('Selections')[-1])==identity
   assert not panel.is_in_viewport() and panel.get_editor_property('RecommendationCommitted')
   panel.call_method('ConfirmRecommendation')
   assert len(observer.get_editor_property('Selections'))==before+1
 invalid_sets=[
  [*RECORD_IDS[:-1],'MISSING'],
  [*RECORD_IDS[:-1],RECORD_IDS[0]],
  RECORD_IDS[:-1],
  [*RECORD_IDS,'MISSING'],
 ]
 for ids in invalid_sets:
  panel=create_card(world,pc)
  assert returned_flag(panel.call_method('ConfigureRecordCandidates',args=(cat,RECORD_IDS)))
  panel.add_to_viewport(50);yield from frames(3)
  assert not returned_flag(panel.call_method('ConfigureRecordCandidates',args=(cat,ids)))
  assert not panel.get_editor_property('CandidateSetReady') and not panel.get_editor_property('ResolvedCandidateIDs')
  assert panel.get_editor_property('BrowsedIndex')==0
  assert all(not panel.get_editor_property(f'BTN_LP0{i}').get_is_enabled() for i in range(1,7))
  assert all(not panel.get_editor_property(name).get_is_enabled() for name in ('RecommendButton','PreviewButton'))
  observer.call_method(str(record_bind.get_node_title()),args=(panel,))
  before=len(observer.get_editor_property('Selections'))
  click(panel,'BTN_LP01');click(panel,'RecommendButton')
  assert len(observer.get_editor_property('Selections'))==before
  panel.remove_from_parent()
 assert not flow.get_editor_property('RecommendationHistory')
 assert unreal.get_default_object(unreal.load_class(None,C01)).get_editor_property('CustomerProfile').export_text()==original
 R.update(actual_score_paths=len(R['cases'])*len(RECORD_IDS),browse_and_commit_paths=sum(len(slots) for _,slots in fixtures),permutation_clicks=sum(len(slots) for _,slots in fixtures[1:]),invalid_sets=len(invalid_sets),reference_integrity=assert_reference_integrity(official_covers=True),complete=True,**{'pass':True});save()

def tick(delta):
 if phase['busy']:return
 phase['busy']=True
 try:
  if phase['end']is not None:
   if time.monotonic()-phase['end']>3:unreal.unregister_slate_post_tick_callback(handle);unreal.EditorPythonScripting.set_keep_python_script_alive(False)
   return
  if phase['gen']is None:phase['gen']=run()
  assert time.monotonic()-started<240
  next(phase['gen'])
 except StopIteration:level.editor_request_end_play();phase['end']=time.monotonic()
 except Exception:R['fatal']=traceback.format_exc();R['complete']=True;save();level.editor_request_end_play();phase['end']=time.monotonic()
 finally:phase['busy']=False
handle=unreal.register_slate_post_tick_callback(tick)

