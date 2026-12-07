"""Author the six-sleeve shelf, owned previews, and the canonical confirm guard."""
import json
import os
from pathlib import Path
import sys
import traceback

import unreal

ROOT = Path(unreal.Paths.project_dir())
sys.path.insert(0, str(ROOT/'Scripts/Unreal'))
from narrative_graph_helpers import *
from phase2_record_shelf_layout import layout_shelf
from record_preview_content import RECORD_PREVIEWS


SHOP = '/Game/RecordShop/'
UI = SHOP+'UI/RecordSelection/WBP_RecordSelect'
UC = UI+'.WBP_RecordSelect_C'
CAT = SHOP+'Data/Records/DA_RecordCatalogue'
KC = SHOP+'Data/Records/BP_RecordCatalogue.BP_RecordCatalogue_C'
FLOW = SHOP+'Core/Flow/BP_GameFlowManager'
FC = FLOW+'.BP_GameFlowManager_C'
SHELF = SHOP+'Interaction/Actors/BP_RecordShelf'
LISTENING = SHOP+'UI/Listening/WBP_Listening.WBP_Listening_C'
RT = L.get_struct_type(unreal.load_asset(SHOP+'Data/Structs/ST_RecordData'))
INT, NAME, TEXT, BOOL = (L.get_basic_type_by_name(t) for t in ('int','name','text','bool'))
CID = L.get_object_reference_type(unreal.load_class(None, KC))
AC = L.get_object_reference_type(unreal.AudioComponent)
NAMES = L.get_array_type(NAME)
GS = '/Script/Engine.GameplayStatics.'
audio = '/Script/Engine.AudioComponent.'
umg = '/Script/UMG.'
records = tuple(f'RS{i:03}' for i in range(1,7))


def join(g, *exits):
    n = g.add_branch_node()
    val(pin(n,'Condition'),'true')
    for out in exits:
        link(out,n.find_execute_pin())
    return pin(n,'then',True)


def split_record(g, record):
    n = action(g,'Break ST Record Data',[record])
    link(record,pin(n,'ST_RecordData'))
    return n


def write(g, end, name, value):
    return invoke(g,end,umg+'RichTextBlock.SetText',self=get(g,name),InText=value)[0]


def set_cover(g, end, name, texture):
    return invoke(g,end,umg+'Image.SetBrushFromTexture',self=get(g,name),Texture=texture,bMatchSize='false')[0]


def catalogue_record(g, catalogue, identity):
    n = call(g,KC+':ResolvePlayableRecord')
    link(catalogue,pin(n,'self'))
    link(identity,pin(n,'RecordID'))
    return n


def flow_actor(g, end):
    end, n = invoke(g,end,GS+'GetActorOfClass',ActorClass=FC)
    return end,pin(n,'ReturnValue',True)


def bool_not(g, operand):
    return calc(g,'Not_PreBool',A=operand)


def init_functions(bp):
    for i in range(4,7):
        assert L.add_member_variable(bp,f'CardRecord{i}',RT)
    for name,kind in [('BrowsedRecord',RT),('BrowsedIndex',INT),('RecommendationCommitted',BOOL),
                      ('PreviewAudioRef',AC),('PausedStoreBGMRef',AC)]:
        assert L.add_member_variable(bp,name,kind)
    for name, ins, outs in (
        ('BrowseRecord',[('Index',INT)],[]),
        ('RecordDescription',[('RecordID',NAME)],[('Description',TEXT)]),
        ('SetShelfQuote',[('Quote',TEXT)],[]),
        ('StopPreview',[],[]), ('TogglePreview',[],[]),
        ('ConfirmRecommendation',[],[]), ('CloseShelf',[],[]),
    ):
        g=fn(bp,name)
        inputs(g,ins)
        outputs(g,outs)
        if name=='RecordDescription':g.set_is_pure_function(True)
    assert L.compile_blueprint(bp),bp.get_name()


def build_browse(bp):
    g=fn(bp,'SetShelfQuote')
    quote=param(g,'Quote',TEXT)
    empty=call(g,'/Script/Engine.KismetTextLibrary.TextIsEmpty')
    link(quote,pin(empty,'InText'))
    no_line, has_line=branch(g,g.find_graph_entry_pin(),pin(empty,'ReturnValue',True))
    write(g,no_line,'ShelfQuote','음반을 살펴보고 손님과 듣고 싶은 한 장을 골라 주세요.')
    write(g,has_line,'ShelfQuote',quote)
    layout(g)

    g=fn(bp,'BrowseRecord')
    index=param(g,'Index',INT)
    end=check(g,g.find_graph_entry_pin(),get(g,'CandidateSetReady'))
    end=check(g,end,bool_not(g,get(g,'RecommendationCommitted')))
    changed=check(g,end,calc(g,'NotEqual_IntInt',A=index,B=get(g,'BrowsedIndex')))
    paths=[]
    for i in range(1,7):
        use,changed=branch(g,changed,calc(g,'EqualEqual_IntInt',A=index,B=i))
        paths.append(assign(g,use,'BrowsedRecord',get(g,f'CardRecord{i}')))
    end=own(g,join(g,*paths),UC,'StopPreview')
    end=assign(g,end,'BrowsedIndex',index)
    for i in range(1,7):
        yes,no=branch(g,end,calc(g,'EqualEqual_IntInt',A=index,B=i))
        mark=get(g,f'SleeveSelected{i}')
        end=join(g,visibility(g,yes,mark,'HitTestInvisible'),visibility(g,no,mark,'Hidden'))
    split=split_record(g,get(g,'BrowsedRecord'))
    genre=call(g,UC+':RecordTagLabel')
    link(struct_field(split,'Genre'),pin(genre,'Tag'))
    detail=call(g,UC+':RecordDescription')
    link(struct_field(split,'RecordID'),pin(detail,'RecordID'))
    end=set_cover(g,end,'DetailCover',struct_field(split,'Cover'))
    for key,value in [('Title',struct_field(split,'Title')),('Artist',struct_field(split,'Artist')),
                      ('Genre',pin(genre,'Label',True)),('Description',pin(detail,'Description',True))]:
        end=write(g,end,'Detail'+key,value)
    layout(g)

    g=fn(bp,'ConfigureRecordCandidates')
    catalogue=param(g,'Catalogue',CID)
    ids=param(g,'CandidateIDs',NAMES)
    end=assign(g,g.find_graph_entry_pin(),'CandidateSetReady','false')
    end=assign(g,end,'CandidateSetInitialized','true')
    end=assign(g,end,'BrowsedIndex',0)
    end=clear(g,end,get(g,'ResolvedCandidateIDs'))
    for name in [*(f'BTN_LP0{i}' for i in range(1,7)),'PreviewButton','RecommendButton']:
        end=invoke(g,end,umg+'Widget.SetIsEnabled',self=get(g,name),bInIsEnabled='false')[0]
    end,no=valid(g,catalogue,end)
    ret(g,no,Ready='false')
    end,no=branch(g,end,calc(g,'EqualEqual_IntInt',A=array_len(g,ids),B=6))
    ret(g,no,Ready='false')
    assert g.add_local_variable('SeenIDs',NAMES)
    for i in range(1,7):
        identity=item(g,ids,i-1)
        contains=call(g,'/Script/Engine.KismetArrayLibrary.Array_Contains')
        link(local_get(g,'SeenIDs'),pin(contains,'TargetArray'))
        link(identity,pin(contains,'ItemToFind'))
        found,end=branch(g,end,pin(contains,'ReturnValue',True))
        ret(g,found,Ready='false')
        end=append(g,end,local_get(g,'SeenIDs'),identity)
        resolved=catalogue_record(g,catalogue,identity)
        end,no=branch(g,end,pin(resolved,'Found',True))
        ret(g,no,Ready='false')
        end=assign(g,end,f'CardRecord{i}',pin(resolved,'Record',True))
        split=split_record(g,get(g,f'CardRecord{i}'))
        end=write(g,end,f'SleeveTitle{i}',struct_field(split,'Title'))
        end=set_cover(g,end,f'RecordCover{i}',struct_field(split,'Cover'))
    end=assign(g,end,'RecordCatalogue',catalogue)
    end=assign(g,end,'ResolvedCandidateIDs',ids)
    end=assign(g,end,'CandidateSetReady','true')
    for name in [*(f'BTN_LP0{i}' for i in range(1,7)),'PreviewButton','RecommendButton']:
        end=invoke(g,end,umg+'Widget.SetIsEnabled',self=get(g,name),bInIsEnabled='true')[0]
    end=own(g,end,UC,'BrowseRecord',Index=1)
    ret(g,end,Ready='true')
    layout(g)


def build_preview(bp):
    g=fn(bp,'StopPreview')
    end=clear_timer(g,g.find_graph_entry_pin(),'StopPreview')
    yes,no=valid(g,get(g,'PreviewAudioRef'),end)
    yes=invoke(g,yes,audio+'Stop',self=get(g,'PreviewAudioRef'))[0]
    yes=invoke(g,yes,'/Script/Engine.ActorComponent.K2_DestroyComponent',self=get(g,'PreviewAudioRef'))[0]
    end=assign(g,join(g,yes,no),'PreviewAudioRef','None')
    yes,no=valid(g,get(g,'PausedStoreBGMRef'),end)
    yes=invoke(g,yes,audio+'SetPaused',self=get(g,'PausedStoreBGMRef'),bPause='false')[0]
    end=assign(g,join(g,yes,no),'PausedStoreBGMRef','None')
    write(g,end,'PreviewButtonLabel','미리 듣기')
    layout(g)

    g=fn(bp,'TogglePreview')
    end=check(g,g.find_graph_entry_pin(),get(g,'CandidateSetReady'))
    end=check(g,end,bool_not(g,get(g,'RecommendationCommitted')))
    active,end=valid(g,get(g,'PreviewAudioRef'),end)
    own(g,active,UC,'StopPreview')
    viewed=call(g,umg+'Widget.IsInViewport')
    end=check(g,end,pin(viewed,'ReturnValue',True))
    split=split_record(g,get(g,'BrowsedRecord'))
    sound=struct_field(split,'Audio')
    end,_=valid(g,sound,end)
    end,flow=flow_actor(g,end)
    has_flow,no_flow=valid(g,flow,end)
    ambient=field(g,flow,'StoreBGMRef',FC)
    has_audio,no_audio=valid(g,ambient,has_flow)
    has_audio=assign(g,has_audio,'PausedStoreBGMRef',ambient)
    has_audio=invoke(g,has_audio,audio+'SetPaused',self=get(g,'PausedStoreBGMRef'),bPause='true')[0]
    end,n=invoke(g,join(g,has_audio,no_audio,no_flow),GS+'SpawnSound2D',Sound=sound,
                 VolumeMultiplier=.55,bPersistAcrossLevelTransition='false',bAutoDestroy='false')
    end=assign(g,end,'PreviewAudioRef',pin(n,'ReturnValue',True))
    end,failed=valid(g,get(g,'PreviewAudioRef'),end)
    own(g,failed,UC,'StopPreview')
    end=write(g,end,'PreviewButtonLabel','■  미리 듣기 정지')
    invoke(g,end,'/Script/Engine.KismetSystemLibrary.K2_SetTimer',
           Object=selfref(g),FunctionName='StopPreview',bLooping='false')
    layout(g)


def preview_outputs(bp, name, fields, rows, defaults):
    g=fn(bp,name)
    entry=g.find_graph_entry_pin().get_owning_node()
    identity=next((output for output in entry.list_output_pins() if str(output.get_pin_name())=='RecordID'),None)
    if identity is None:
        identity=g.add_graph_input_parameter('RecordID',NAME)
    outputs(g,fields)
    fallback,*old_returns=[node for node in g.list_all_nodes()
                           if node.get_class().get_name()=='K2Node_FunctionResult']
    if old_returns:
        g.remove_nodes(old_returns)
    g.set_is_pure_function(True)
    names=[field_name for field_name,_ in fields]
    end=g.find_graph_entry_pin()
    for key,values in zip(records,rows,strict=True):
        yes,end=branch(g,end,calc(g,'EqualEqual_NameName',A=identity,B=key))
        ret(g,yes,**dict(zip(names,values,strict=True)))
    for field_name,value in zip(names,defaults,strict=True):
        val(pin(fallback,field_name),value)
    link(end,fallback.find_execute_pin())
    layout(g)


def build_record_preview_content(bp):
    clips=[RECORD_PREVIEWS[key] for key in records]
    g=G.get_graph_editor_by_name(bp,'TogglePreview')
    nodes=[(node,{str(p.get_pin_name()):p for p in node.list_input_pins()}) for node in g.list_all_nodes()]
    spawn,=[node for node,pins in nodes if {'Sound','StartTime'} <= pins.keys()]
    stop_timer,=[node for node,pins in nodes if 'FunctionName' in pins
                 and pins['FunctionName'].get_pin_value()=='StopPreview']
    start=pin(spawn,'StartTime')
    length=pin(stop_timer,'Time')
    preview_outputs(bp,'RecordDescription',[('Description',TEXT)],[(desc,) for _,_,desc in clips],('',))
    preview_outputs(bp,'RecordPreviewRange',[('StartTime',start.get_pin_type()),('Duration',length.get_pin_type())],
                    [(offset,duration) for offset,duration,_ in clips],(0,4))
    assert L.compile_blueprint(bp),bp.get_name()
    if not start.list_connected_pins():
        sound,=pin(spawn,'Sound').list_connected_pins()
        lookup=call(g,UC+':RecordPreviewRange')
        link(struct_field(sound.get_owning_node(),'RecordID'),pin(lookup,'RecordID'))
        link(pin(lookup,'StartTime',True),start)
        link(pin(lookup,'Duration',True),length)
        layout(g)


def apply_record_preview_content():
    widget=unreal.load_asset(UI)
    build_record_preview_content(widget)
    assert L.compile_blueprint(widget),widget.get_name()
    assert unreal.EditorAssetLibrary.save_loaded_asset(widget,False),widget.get_path_name()
    return widget.get_path_name()


def bind_button(g, end, name, method, **args):
    button=get(g,name)
    handler=g.add_custom_event_node('Activate_'+name)
    own(g,handler.find_then_pin(),UC,method,**args)
    bind=action(g,'Bind Event to OnClicked',[button],unreal.Button)
    link(button,pin(bind,'self'))
    link(pin(handler,'OutputDelegate',True),pin(bind,'Delegate'))
    link(end,bind.find_execute_pin())
    return bind.find_then_pin()


def build_events(bp):
    g=evgraph(bp)
    start=byname(g,'K2Node_Event_1')
    endplay=byname(g,'K2Node_Event_3')
    broadcast=byname(g,'K2Node_CallDelegate_2')
    g.remove_nodes([n for n in g.list_all_nodes() if n.get_name() not in
                    (start.get_name(),endplay.get_name(),broadcast.get_name(),'K2Node_ClearDelegate_0')])
    emit=g.add_custom_event_node('BroadcastBrowsedRecord')
    link(emit.find_then_pin(),broadcast.find_execute_pin())
    link(get(g,'BrowsedRecord'),pin(broadcast,'Record'))
    assert L.compile_blueprint(bp)

    g=fn(bp,'CloseShelf')
    end=own(g,g.find_graph_entry_pin(),UC,'StopPreview')
    end,flow=flow_actor(g,end)
    yes,no=valid(g,flow,end)
    yes=own(g,yes,FC,'SetGameplayModalInput',self=flow,Widget=selfref(g),Locked='false')
    end=invoke(g,join(g,yes,no),umg+'Widget.RemoveFromParent')[0]
    pc=pin(call(g,GS+'GetPlayerController'),'ReturnValue',True)
    setter=g.add_set_member_variable_node('bShowMouseCursor','/Script/Engine.PlayerController')
    link(pc,pin(setter,'self'))
    val(pin(setter,'bShowMouseCursor'),'false')
    link(end,setter.find_execute_pin())
    end=invoke(g,setter.find_then_pin(),umg+'WidgetBlueprintLibrary.SetInputMode_GameOnly',PlayerController=pc)[0]
    invoke(g,end,umg+'WidgetBlueprintLibrary.SetFocusToGameViewport')
    layout(g)

    g=fn(bp,'ConfirmRecommendation')
    end=check(g,g.find_graph_entry_pin(),get(g,'CandidateSetReady'))
    end=check(g,end,bool_not(g,get(g,'RecommendationCommitted')))
    end=check(g,end,calc(g,'Greater_IntInt',A=get(g,'BrowsedIndex'),B=0))
    visible=call(g,umg+'Widget.IsInViewport')
    end=check(g,end,pin(visible,'ReturnValue',True))
    end=assign(g,end,'RecommendationCommitted','true')
    end=own(g,end,UC,'StopPreview')
    end=own(g,end,UC,'BroadcastBrowsedRecord')
    own(g,end,UC,'CloseShelf')
    layout(g)

    g=G.get_graph_editor_by_name(bp,'OnKeyDown')
    remove=byname(g,'K2Node_CallFunction_1')
    before,=remove.find_execute_pin().list_connected_pins()
    before.break_pin_links()
    return_handled=byname(g,'K2Node_FunctionResult_1')
    return_handled.find_execute_pin().break_pin_links()
    end=own(g,before,UC,'CloseShelf')
    link(end,return_handled.find_execute_pin())
    keep={'K2Node_FunctionEntry_0','K2Node_FunctionResult_0','K2Node_FunctionResult_1',
          'K2Node_CallFunction_0','K2Node_CallFunction_2','K2Node_CallFunction_3',
          'K2Node_PromotableOperator_0','K2Node_IfThenElse_0'}
    g.remove_nodes([n for n in g.list_all_nodes() if n.get_name() not in keep
                    and str(n.get_node_title()).replace(' ','')!='CloseShelf'])
    layout(g)

    g=evgraph(bp)
    end=own(g,start.find_then_pin(),UC,'InitializeDefaultCandidates')
    for i in range(1,7):
        end=bind_button(g,end,f'BTN_LP0{i}','BrowseRecord',Index=i)
    for name,method in [('PreviewButton','TogglePreview'),('RecommendButton','ConfirmRecommendation'),('ShelfClose','CloseShelf')]:
        end=bind_button(g,end,name,method)
    stop=call(g,UC+':StopPreview')
    splice(endplay.find_then_pin(),stop)
    layout(g)


def build_gameflow(bp):
    assert L.add_member_variable(bp,'RecordShelfDialogueQuote',TEXT)
    g=fn(bp,'ResolveRecommendationRecord')
    inputs(g,[('RecordID',NAME)])
    outputs(g,[('Found',BOOL),('Record',RT)])
    assert L.compile_blueprint(bp)
    g=fn(bp,'ResolveRecommendationRecord')
    identity=param(g,'RecordID',NAME)
    cat=get(g,'RecordCatalogue')
    end,invalid=valid(g,cat,g.find_graph_entry_pin())
    ret(g,invalid,Found='false')
    resolve=catalogue_record(g,cat,identity)
    ret(g,end,Found=pin(resolve,'Found',True),Record=pin(resolve,'Record',True))
    layout(g)

    g=fn(bp,'GetActiveCandidateRecordIDs')
    cat=get(g,'RecordCatalogue')
    yes,no=valid(g,cat,g.find_graph_entry_pin())
    ret(g,yes,RecordIDs=field(g,cat,'DefaultCandidateRecordIDs',KC))
    ret(g,no)
    layout(g)

    g=evgraph(bp)
    display=byname(g,'K2Node_CallFunction_4')
    quote,=pin(display,'LineText').list_connected_pins()
    assign(g,display.find_then_pin(),'RecordShelfDialogueQuote',quote)
    resolve_event=byname(g,'K2Node_CustomEvent_0')
    guard=byname(g,'K2Node_IfThenElse_7')
    stop=byname(g,'K2Node_CallFunction_73')
    output=pin(guard,'then',True)
    output.break_pin_links()
    end=check(g,output,calc(g,'EqualEqual_ByteByte',A=get(g,'CurrentState'),B=2))
    split=split_record(g,pin(resolve_event,'Record',True))
    end,n=invoke(g,end,FC+':ResolveRecommendationRecord',RecordID=struct_field(split,'RecordID'))
    end=check(g,end,pin(n,'Found',True))
    link(end,stop.find_execute_pin())
    target=pin(byname(g,'K2Node_CallFunction_5'),'Record')
    target.break_pin_links()
    link(pin(n,'Record',True),target)

    old,=[node for node in g.list_all_nodes() if str(node.get_node_title()).replace(' ','')=='SetListeningTitle']
    widget,=pin(old,'self').list_connected_pins()
    title,=pin(old,'Title').list_connected_pins()
    artist=struct_field(title.get_owning_node(),'Artist')
    before,=old.find_execute_pin().list_connected_pins()
    following=list(old.find_then_pin().list_connected_pins())
    g.remove_nodes([old])
    end=own(g,before,LISTENING,'SetListeningRecord',self=widget,Title=title,Artist=artist)
    for next_pin in following:
        link(end,next_pin)


def build_shelf(bp):
    g=evgraph(bp)
    flow=pin(byname(g,'K2Node_CallFunction_8'),'ReturnValue',True)
    ui=pin(byname(g,'K2Node_CreateWidget_0'),'ReturnValue',True)
    configure=byname(g,'K2Node_CallFunction_10')
    capture=call(g,UC+':SetShelfQuote')
    link(ui,pin(capture,'self'))
    link(field(g,flow,'RecordShelfDialogueQuote',FC),pin(capture,'Quote'))
    splice(configure.find_then_pin(),capture)
    focus_shelf(bp)


def focus_shelf(bp):
    g=evgraph(bp)
    mode=byname(g,'K2Node_CallFunction_14')
    end,=mode.find_execute_pin().list_connected_pins()
    old_focus=[p.get_owning_node() for p in mode.find_then_pin().list_connected_pins()]
    assert all(str(n.get_node_title()).replace(' ','')=='SetKeyboardFocus' for n in old_focus)
    g.remove_nodes([mode,*old_focus])
    ui=pin(byname(g,'K2Node_CreateWidget_0'),'ReturnValue',True)
    player=pin(byname(g,'K2Node_CallFunction_2'),'ReturnValue',True)
    first=field(g,ui,'BTN_LP01',UC)
    end=invoke(g,end,umg+'WidgetBlueprintLibrary.SetInputMode_UIOnlyEx',PlayerController=player,
               InWidgetToFocus=first,bFlushInput='false')[0]
    end=invoke(g,end,umg+'Widget.SetUserFocus',self=first,PlayerController=player)[0]
    invoke(g,end,umg+'Widget.SetKeyboardFocus',self=first)


def add_shelf_view(shelf,selector):
    g=evgraph(shelf)
    focus,=[n for n in g.list_all_nodes() if str(n.get_node_title()).replace(' ','')=='SetKeyboardFocus']
    flow=pin(byname(g,'K2Node_CallFunction_8'),'ReturnValue',True)
    end,_=valid(g,flow,focus.find_then_pin())
    camera=field(g,flow,'ShelfPresentationCamera',FC)
    end,_=valid(g,camera,end)
    player=pin(byname(g,'K2Node_CallFunction_2'),'ReturnValue',True)
    invoke(g,end,'/Script/Engine.PlayerController.SetViewTargetWithBlend',
           self=player,NewViewTarget=camera,BlendTime=.20)

    g=G.get_graph_editor_by_name(selector,'CloseShelf')
    restore,=[n for n in g.list_all_nodes() if str(n.get_node_title()).replace(' ','')=='SetFocusToGameViewport']
    player=pin(call(g,GS+'GetPlayerController'),'ReturnValue',True)
    pawn=pin(call(g,GS+'GetPlayerPawn'),'ReturnValue',True)
    end,_=valid(g,pawn,restore.find_then_pin())
    invoke(g,end,'/Script/Engine.PlayerController.SetViewTargetWithBlend',
           self=player,NewViewTarget=pawn,BlendTime=.20)
    layout(g)


def import_covers():
    catalogue=unreal.load_asset(CAT)
    table=catalogue.get_editor_property('Table')
    table_api=unreal.DataTableFunctionLibrary
    rows=json.loads(table_api.export_data_table_to_json_string(table))
    assert sorted(row['RecordID'] for row in rows)==list(records)
    unchanged=[row.copy() for row in rows]
    covers=[]
    folder=SHOP+'Art/Records/Covers'
    for row in rows:
        key=row['RecordID']
        if key not in records[:3]:continue
        name=f'T_{key}_Cover'
        texture=unreal.EditorAssetLibrary.load_asset(folder+'/'+name) if unreal.EditorAssetLibrary.does_asset_exist(folder+'/'+name) else None
        if not texture:
            task=unreal.AssetImportTask()
            for prop,value in [('filename',str(ROOT/f'ArtSource/Records/Covers/{name}.png')),
                               ('destination_path',folder),('destination_name',name),('automated',True),('save',False)]:
                task.set_editor_property(prop,value)
            unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
            texture=unreal.load_asset(folder+'/'+name)
        assert isinstance(texture,unreal.Texture2D),key
        texture.set_editor_property('srgb',True)
        row['Cover']=f"/Script/Engine.Texture2D'{texture.get_path_name()}'"
        covers.append(texture)
    assert table_api.fill_data_table_from_json_string(table,json.dumps(rows,ensure_ascii=False),
                                                    unreal.load_asset(SHOP+'Data/Structs/ST_RecordData'))
    updated=json.loads(table_api.export_data_table_to_json_string(table))
    assert [{k:v for k,v in row.items() if k!='Cover'} for row in updated]==[
        {k:v for k,v in row.items() if k!='Cover'} for row in unchanged]
    catalogue.set_editor_property('DefaultCandidateRecordIDs',list(records))
    return [*covers,table,catalogue]


def main():
    report={'complete':True,'pass':False,'saved':[]}
    try:
        unreal.InternationalizationLibrary.set_current_language('en',False)
        widget,flow,shelf=(unreal.load_asset(p) for p in (UI,FLOW,SHELF))
        art=import_covers()
        layout_shelf(widget)
        assert L.compile_blueprint(widget)
        init_functions(widget)
        build_browse(widget)
        build_preview(widget)
        build_record_preview_content(widget)
        build_events(widget)
        assert L.compile_blueprint(widget),widget.get_path_name()
        build_gameflow(flow)
        assert L.compile_blueprint(flow),flow.get_path_name()
        build_shelf(shelf)
        add_shelf_view(shelf,widget)
        assert L.compile_blueprint(shelf),shelf.get_path_name()
        for asset in [*art,widget,flow,shelf]:
            assert unreal.EditorAssetLibrary.save_loaded_asset(asset,False),asset.get_path_name()
            report['saved'].append(asset.get_path_name())
        report['pass']=True
    except Exception:
        report['fatal']=traceback.format_exc()
    Path(os.environ['MVP_RESULT']).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')


if __name__=='__main__':main()
