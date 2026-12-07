"""Read-only six-sleeve asset, audio, historical catalogue and narrative contract."""
import unreal,os,json,sys,traceback,hashlib
from pathlib import Path
ROOT=Path(unreal.Paths.project_dir());sys.path.insert(0,str(ROOT/'Scripts/Unreal'))
from narrative_validation_support import assert_reference_integrity,official_cover_path,struct_value
from record_expansion_support import DATA,RECORD_IDS,DEFAULT_IDS,candidates,narrative_fields
from customer_identity_support import integrated_rows
R={'complete':False,'pass':False,'records':[],'visits':[]}
try:
 cat=unreal.load_asset('/Game/RecordShop/Data/Records/DA_RecordCatalogue')
 for identity in RECORD_IDS:
  ok,record=cat.call_method('ResolvePlayableRecord',args=(identity,));assert ok,'Missing playable '+identity
  assert str(struct_value(record,'RecordID'))==identity
  sound=struct_value(record,'Audio');cover=struct_value(record,'Cover');assert sound and cover
  assert cover.get_path_name()==official_cover_path(identity) and cover.blueprint_get_size_x()==cover.blueprint_get_size_y()==1024
  entry=dict(id=identity,audio=sound.get_path_name(),cover=cover.get_path_name(),duration=sound.get_editor_property('duration'))
  source=DATA['records'].get(identity)
  if source:
   for key in ('Title','Artist','Mood','Genre','Theme','Energy'):assert str(struct_value(record,key))==source[key],(identity,key)
   assert sound.get_path_name()=='/Game/RecordShop/Audio/Music/'+source['Audio']+'.'+source['Audio']
   assert 25<=sound.get_editor_property('duration')<=35 and sound.get_editor_property('num_channels')==2
   assert sound.get_editor_property('sample_rate')==48000 and not sound.get_editor_property('looping')
   assert abs(sound.get_editor_property('volume')-.8)<.0001 and sound.get_editor_property('compression_quality')==80
   entry['recommended_rpm']=source['RecommendedRPM']
  R['records'].append(entry)
 assert list(map(str,unreal.DataTableFunctionLibrary.get_data_table_row_names(cat.get_editor_property('Table'))))==RECORD_IDS
 assert list(map(str,cat.get_editor_property('DefaultCandidateRecordIDs')))==RECORD_IDS
 assert not cat.call_method('ResolveRecord',args=('MISSING',))[0]
 ui=unreal.load_asset('/Game/RecordShop/UI/RecordSelection/WBP_RecordSelect')
 source_widget=unreal.EditorUtilityLibrary.find_source_widget_by_name
 for i in range(1,7):
  image=source_widget(ui,f'RecordCover{i}')
  assert isinstance(image,unreal.Image) and isinstance(image.get_parent(),unreal.ScaleBox)
  assert isinstance(source_widget(ui,f'SleeveTitle{i}'),unreal.RichTextBlock)
  assert isinstance(source_widget(ui,f'BTN_LP0{i}'),unreal.Button)
 assert isinstance(source_widget(ui,'RecommendButton'),unreal.Button)
 R['original_records']=assert_reference_integrity(official_covers=True)
 week=unreal.load_asset('/Game/RecordShop/Data/Schedule/DA_TemporaryWeek')
 for day in week.get_editor_property('Days'):
  for visit in day.get_editor_property('Visits'):
   identity=str(visit.get_editor_property('CustomerID'));number=visit.get_editor_property('VisitNumber');definition=visit.get_editor_property('Narrative');ids=candidates(identity,number)
   assert len(ids)==len(set(ids))==3 and all(cat.call_method('ResolvePlayableRecord',args=(i,))[0]for i in ids)
   if identity.startswith('TEMP_D7_'):assert definition is None and ids==DEFAULT_IDS
   else:assert list(map(str,definition.get_editor_property('CandidateRecordIDs')))==ids
   R['visits'].append(dict(id=identity,visit=number,day=visit.get_editor_property('Day'),historical_candidates=ids,shelf_ids=RECORD_IDS))
 assert len(R['visits'])==16
 # Narrative body/memory/profile/reaction content must remain unchanged.
 baseline=json.loads((ROOT/'Scripts/Unreal/record_expansion_reference.json').read_text(encoding='utf8'))
 for path,fields in baseline['narrative_fields'].items():
  visit=path.split('DA_',1)[1].split('_',1)[0]
  expected={**fields,'OrderedRows':integrated_rows(fields['OrderedRows'],visit[0],int(visit[1:]))}
  assert narrative_fields(unreal.load_asset(path))==expected,path
 R['current_data_contract_pass']=True
 # Exhaustive comparison to the historical expansion commit remains independently visible.
 differences=[]
 for path,sha in baseline['unchanged_sha256'].items():
  full_path=ROOT/path
  actual=hashlib.sha256(full_path.read_bytes()).hexdigest() if full_path.is_file() else None
  if actual!=sha:differences.append(dict(path=path,expected=sha,actual=actual))
 R['historical_package_snapshot']={'pass':not differences,'total':len(baseline['unchanged_sha256']),'differences':differences}
 assert not differences,'Historical expansion snapshot drift: '+str(len(differences))+' files. See historical_package_snapshot.'
 R['pass']=True
except Exception:R['fatal']=traceback.format_exc()
R['complete']=True;Path(os.environ['MVP_RESULT']).write_text(json.dumps(R,indent=2,ensure_ascii=False),encoding='utf8')
