"""Author a single original Blueprint for the existing shopfront leaves."""
import json, os, sys, traceback
from pathlib import Path

import unreal as u
u.InternationalizationLibrary.set_current_language("en", False)

from_path = Path(u.Paths.project_dir()).resolve()
assert from_path == Path(os.environ["PHASE8C_PROJECT"]).resolve()
assert from_path.parent.name == "Phase8C"
sys.path.insert(0,str(from_path/"Scripts/Unreal"))
from day_graph_helpers import L, G, calc, assign, branch, invoke, get, setv, call, pin, valid, link, val, layout, evgraph, fn, selfref, item, array_len, cls, param

ENGINE="/Script/Engine."
DOOR="/Game/RecordShop/Art/Environment/Phase8CArchitecture/BP_Phase8C_ShopDoor"
CUSTOMER="/Game/RecordShop/Characters/Customers/Common/BP_Customer"
ACTOR="/Script/Engine.Actor"
TARGETS=("DoorLeftPivot","DoorRightPivot")


def pass_value(graph, function, **wires):
    node=call(graph,function)
    for key,value in wires.items():
        if hasattr(value,"is_valid"):
            link(value,pin(node,key))
        else:
            val(pin(node,key),value)
    return pin(node,"ReturnValue",True)


def put_pivot(graph, entry, name, tag):
    end, lookup=invoke(graph,entry,ENGINE+"GameplayStatics.GetAllActorsWithTag",Tag=tag)
    many=pin(lookup,"OutActors",True)
    has_actor=calc(graph,"Greater_IntInt",A=array_len(graph,many),B=0)
    yes,_=branch(graph,end,has_actor)
    return assign(graph,yes,name,item(graph,many,0))


def setup():
    blueprint=u.load_asset(DOOR) if u.EditorAssetLibrary.does_asset_exist(DOOR) else None
    if not blueprint:
        f=u.BlueprintFactory()
        f.set_editor_property("parent_class",u.Actor)
        package,name=DOOR.rsplit("/",1)
        blueprint=u.AssetToolsHelpers.get_asset_tools().create_asset(name,package,u.Blueprint,f)
        assert blueprint,DOOR
        actor_ref=L.get_object_reference_type(u.Actor.static_class())
        source=u.load_asset("/Game/RecordShop/Interaction/Actors/BP_Turntable")
        real=L.get_member_variable_type(source,"TonearmMotionAlpha")
        for key,kind in [(n,actor_ref) for n in TARGETS]+[("DoorAngle",real),("DesiredAngle",real)]:
            assert L.add_member_variable(blueprint,key,kind),key
        assert L.compile_blueprint(blueprint)
    real=L.get_member_variable_type(blueprint,"DoorAngle")

    bind=fn(blueprint,"ResolveLeafPivots")
    entry=bind.find_graph_entry_pin()
    on_left=put_pivot(bind,entry,TARGETS[0],"RecordShopDoorPivotLeft")
    put_pivot(bind,on_left,TARGETS[1],"RecordShopDoorPivotRight")
    layout(bind)
    assert L.compile_blueprint(blueprint)

    rotate=fn(blueprint,"RotateLeafPivots")
    delta=param(rotate,"DeltaSeconds",real)
    entry=rotate.find_graph_entry_pin()
    left_ready,left_missing=valid(rotate,get(rotate,TARGETS[0]),entry)
    right_ready,right_missing=valid(rotate,get(rotate,TARGETS[1]),left_ready)
    gc=blueprint.generated_class().get_path_name()
    bind_call=call(rotate,gc+":ResolveLeafPivots")
    link(left_missing,bind_call.find_execute_pin())
    link(right_missing,bind_call.find_execute_pin())

    end=assign(rotate,right_ready,"DoorAngle",calc(rotate,"FInterpTo_Constant",Current=get(rotate,"DoorAngle"),
            Target=get(rotate,"DesiredAngle"),DeltaTime=delta,InterpSpeed=250))
    for name,side in zip(TARGETS,(-1,1),strict=True):
        angle=get(rotate,"DoorAngle")
        yaw=calc(rotate,"Multiply_DoubleDouble",A=angle,B=side)
        orient=calc(rotate,"MakeRotator",Roll=0,Pitch=0,Yaw=yaw)
        end,_=invoke(rotate,end,ACTOR+".K2_SetActorRotation",self=get(rotate,name),NewRotation=orient,bTeleportPhysics="false")
    layout(rotate)
    assert L.compile_blueprint(blueprint)

    update=fn(blueprint,"FollowCustomer")
    delta=param(update,"DeltaSeconds",real)
    end,find=invoke(update,update.find_graph_entry_pin(),ENGINE+"GameplayStatics.GetActorOfClass",ActorClass=cls(CUSTOMER).get_path_name())
    customer=pin(find,"ReturnValue",True)
    here,absent=valid(update,customer,end)
    other=pass_value(update,ACTOR+".K2_GetActorLocation",self=customer)
    door=pass_value(update,ACTOR+".K2_GetActorLocation")
    distance=calc(update,"Vector_Distance2D",V1=other,V2=door)
    near,far=branch(update,here,calc(update,"Less_DoubleDouble",A=distance,B=168))
    opening=assign(update,near,"DesiredAngle",95)
    closing=assign(update,far,"DesiredAngle",0)
    empty=assign(update,absent,"DesiredAngle",0)
    step=call(update,gc+":RotateLeafPivots")
    for end in (opening,closing,empty):
        link(end,step.find_execute_pin())
    link(delta,pin(step,"DeltaSeconds"))
    layout(update)
    assert L.compile_blueprint(blueprint)

    graph=evgraph(blueprint)
    tick=next(n for n in graph.list_all_nodes() if n.get_class().get_name()=="K2Node_Event" and n.find_output_pin("DeltaSeconds").is_valid())
    tick.find_then_pin().break_pin_links()
    call_tick=call(graph,gc+":FollowCustomer")
    link(tick.find_then_pin(),call_tick.find_execute_pin())
    link(pin(tick,"DeltaSeconds",True),pin(call_tick,"DeltaSeconds"))
    layout(graph)
    assert L.compile_blueprint(blueprint)
    assert u.EditorAssetLibrary.save_loaded_asset(blueprint,False)
    return blueprint.get_path_name()


info={"complete":True,"pass":False}
try:
    info["blueprint"]=setup()
    info["pass"]=True
except Exception:
    info["fatal"]=traceback.format_exc()
Path(os.environ["MVP_RESULT"]).write_text(json.dumps(info,indent=2),encoding="utf8")

