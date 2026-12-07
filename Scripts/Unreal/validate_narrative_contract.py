"""RED-first foundation API/data contract; fresh Editor, no asset saves."""
import os,json,traceback,hashlib
from pathlib import Path
import unreal,sys
sys.path.insert(0,str(Path(unreal.Paths.project_dir())/"Scripts/Unreal"))
from narrative_validation_support import assert_reference_integrity,official_record_ids
from record_expansion_support import candidates,narrative_fields
R={'complete':False,'pass':False}

def validate_row_routes(definition, row_struct):
 fields=narrative_fields(definition)
 table=definition.get_editor_property('SourceTable')
 assert table and table.get_row_struct()==row_struct,definition.get_path_name()
 assert fields['ReviewStatus']=='READY' and fields['OrderedRows'],definition.get_path_name()
 available=set(map(str,unreal.DataTableFunctionLibrary.get_data_table_row_names(table)))
 routes={key:rows for key,rows in fields.items() if key.endswith('Rows')}
 for key,rows in routes.items():
  assert set(rows)<=available,(definition.get_path_name(),key,sorted(set(rows)-available))
 return {'definition':definition.get_path_name(),'sequence':fields['SequenceID'],'source':fields['SourceTable'],'routes':routes}

try:
 dm=unreal.load_asset('/Game/DialogueManager')
 names=[g.get_name() for g in unreal.BlueprintEditorLibrary.list_graphs(dm)]
 for n in ('SetPendingDialogueSequence','ClearPendingDialogueSequence','CancelDialogueSequence'):assert n in names,'Missing sequence API: '+n
 assert 'OnLPScoreEvaluated' in names,'Missing recommendation score dispatcher'
 catalogue=unreal.load_asset('/Game/RecordShop/Data/Records/DA_RecordCatalogue');assert catalogue
 RECORD_IDS=official_record_ids(catalogue)
 assert catalogue.call_method('ResolveRecord',args=('RS001',))[0]
 for n in RECORD_IDS:
  result=catalogue.call_method('ResolvePlayableRecord',args=(n,));assert result[0],n
 table=catalogue.get_editor_property('Table');assert list(map(str,unreal.DataTableFunctionLibrary.get_data_table_row_names(table)))==RECORD_IDS
 rows=json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(unreal.load_asset('/Game/CustomerDialogue')))
 assert [r['Name'] for r in rows]==['C01_Quiet_%02d'%i for i in range(1,6)]
 assert unreal.load_asset('/Game/RecordShop/Data/Narrative/DA_A1_Narrative')
 R['reference_integrity']=assert_reference_integrity(official_covers=True)
 visit=unreal.load_asset('/Game/RecordShop/Data/Schedule/DA_Visit_A_1');definition=visit.get_editor_property('Narrative')
 assert definition.get_editor_property('SourceTable')==unreal.load_asset('/Game/CustomerDialogue')
 assert list(map(str,definition.get_editor_property('OrderedRows')))==['C01_Quiet_%02d'%i for i in range(1,6)]
 assert list(map(str,definition.get_editor_property('CandidateRecordIDs')))==candidates('A',1)
 week=unreal.load_asset('/Game/RecordShop/Data/Schedule/DA_TemporaryWeek')
 row_struct=unreal.load_asset('/Game/DialogueData')
 flow=unreal.load_class(None,'/Game/RecordShop/Core/Flow/BP_GameFlowManager.BP_GameFlowManager_C')
 tutorial=unreal.get_default_object(flow).get_editor_property('TutorialNarrative')
 R['row_routes']=[validate_row_routes(tutorial,row_struct)]
 for day in week.get_editor_property('Days'):
  for v in day.get_editor_property('Visits'):
   if str(v.get_editor_property('CustomerID'))=='A' and v.get_editor_property('VisitNumber')in (2,3):
    assert v.get_editor_property('Narrative')==unreal.load_asset('/Game/RecordShop/Data/Narrative/DA_A'+str(v.get_editor_property('VisitNumber'))+'_Narrative')
   elif str(v.get_editor_property('CustomerID'))in ('B','C','D','E','F'):
    identity=str(v.get_editor_property('CustomerID'))
    suffix='_FinalNarrative' if identity in 'DEF' else '_Narrative'
    assert v.get_editor_property('Narrative')==unreal.load_asset('/Game/RecordShop/Data/Narrative/DA_'+identity+str(v.get_editor_property('VisitNumber'))+suffix)
   elif v!=visit:assert v.get_editor_property('Narrative') is None, v.get_name()
   R['row_routes'].append(validate_row_routes(v.get_editor_property('Narrative'),row_struct))
 assert len(R['row_routes'])==12
 R['pass']=True
except Exception:R['fatal']=traceback.format_exc()
R['complete']=True
Path(os.environ['MVP_RESULT']).write_text(json.dumps(R,indent=2),encoding='utf8')
