"""Integrate exterior transit into the existing map without changing the customer queue."""
import json
import os
from pathlib import Path
import traceback

import unreal as u

project=Path(u.Paths.project_dir()).resolve()
assert project == Path(os.environ["PHASE8C_PROJECT"]).resolve() and project.parent.name=="Phase8C"
BASE="/Game/RecordShop/Maps/Greybox/L_RecordShop_Greybox"
R={"complete":True,"pass":False,"maps":[]}
LEVELS=u.get_editor_subsystem(u.LevelEditorSubsystem)
EDIT=u.get_editor_subsystem(u.UnrealEditorSubsystem)
OPS=u.get_editor_subsystem(u.EditorActorSubsystem)
DENOTE="/Game/RecordShop/Art/Environment/Phase8CArchitecture/BP_Phase8C_ShopDoor.BP_Phase8C_ShopDoor_C"

def load(name):
    assert LEVELS.load_level(name),name
    world=EDIT.get_editor_world()
    assert LEVELS.set_current_level_by_name(world.get_name()),name
    return world,{x.get_actor_label():x for x in OPS.get_all_level_actors()}

def save(name):
    assert LEVELS.save_current_level(),name
    R["maps"].append(name)

def move(actor,pos):
    target=u.Vector(*pos)
    actor.set_actor_location(target,False,True)
    assert (actor.get_actor_location()-target).length()<.1,actor.get_actor_label()


def apiece(actor,pivot):
    mesh=actor.get_component_by_class(u.StaticMeshComponent)
    assert mesh,actor.get_actor_label()
    mesh.set_mobility(u.ComponentMobility.MOVABLE)
    if hasattr(mesh,"set_can_ever_affect_navigation"):
        mesh.set_can_ever_affect_navigation(False)
    else:
        mesh.set_editor_property("can_ever_affect_navigation",False)
    assert not mesh.get_editor_property("can_ever_affect_navigation")
    rules=(u.AttachmentRule.KEEP_WORLD,)*3
    assert actor.attach_to_actor(pivot,u.Name("None"),*rules,False),actor.get_actor_label()


def leaf(actors, side, x):
    label="ShopDoorPivot_"+side
    existed=actors.get(label)
    if existed:
        anchor=existed
    else:
        anchor=OPS.spawn_actor_from_class(u.TargetPoint,u.Vector(x,-610,0),u.Rotator(0,0,0))
        anchor.set_actor_label(label)
        anchor.set_editor_property("tags",[u.Name("RecordShopDoorPivot"+side)])
        anchor.get_editor_property("root_component").set_mobility(u.ComponentMobility.MOVABLE)
    code="L" if side=="Left" else "R"
    names=(f"EXT_Door_Glass_{code}",f"EXT_Door_Stile_M{code}",f"EXT_Door_Handle_Out_{code}",f"EXT_Door_Handle_In_{code}")
    for label in names:
        apiece(actors[label],anchor)
    return names


def exterior():
    name=BASE+"_Exterior"
    _,actors=load(name)
    R["leaf_parts"]=[leaf(actors,"Left",-78),leaf(actors,"Right",78)]
    sill=actors["EXT_Door_Rail_Bottom"]
    move(sill,(0,-610,-1.5))
    sill.set_actor_scale3d(u.Vector(1.6,.32,.03))
    sign=actors["EXT_Door_SignBoard"]
    move(sign,(166,-610,183))
    save(name)


def sign_texts():
    for season in ("Morning","Rain","Sunset","Closing"):
        name=BASE.rsplit("/",1)[0]+"/L_RecordShop_Light_"+season
        _,actors=load(name)
        signs=[a for key,a in actors.items() if "DoorSign" in key]
        assert len(signs)==2,[(x.get_actor_label(),str(x.get_class())) for x in signs]
        for sign in signs:
            p=sign.get_actor_location()
            # One double-sided placard is fixed to the mullion next to both moving leaves.
            move(sign,(166.,-612.2 if sign.get_actor_label().endswith("SignOut") else -607.8,p.z))
        save(name)


def main_map():
    _,actors=load(BASE)
    markers={"TP_CustomerSpawn":(-625,-742,20),"TP_CustomerExit":(625,-742,20)}
    for label,pos in markers.items():
        move(actors[label],pos)
    R["markers"]={k:list(v) for k,v in markers.items()}
    nav=actors["NavMeshBoundsVolume"]
    move(nav,(0,-275,100))
    nav.set_actor_scale3d(u.Vector(7.2,7.45,1.6))
    recast=actors["RecastNavMesh-Default"]
    R["nav_before"]=str(recast.get_editor_property("runtime_generation"))
    recast.set_editor_property("runtime_generation",u.RuntimeGenerationType.STATIC)
    R["nav_after"]=str(recast.get_editor_property("runtime_generation"))
    ref=u.load_class(None,DENOTE)
    assert ref,DENOTE
    if not actors.get("BP_Phase8C_ShopDoor"):
        a=OPS.spawn_actor_from_class(ref,u.Vector(0,-610,0),u.Rotator(0,0,0))
        a.set_actor_label("BP_Phase8C_ShopDoor")
    save(BASE)


try:
    exterior()
    sign_texts()
    main_map()
    R["pass"]=True
except Exception:
    R["fatal"]=traceback.format_exc()
Path(os.environ["MVP_RESULT"]).write_text(json.dumps(R,indent=2),encoding="utf8")

