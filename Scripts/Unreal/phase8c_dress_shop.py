"""Dress the production floorplan while keeping the existing interaction and camera anchors."""
import json
import os
from pathlib import Path
import traceback

import unreal as u

project=Path(u.Paths.project_dir()).resolve()
assert project==Path(os.environ["PHASE8C_PROJECT"]).resolve() and project.parent.name=="Phase8C"
SCENE="/Game/RecordShop/Maps/Greybox/L_RecordShop_Greybox"
SHELL="/Game/RecordShop/Art/Environment/Phase8CArchitecture/Meshes/"
DETAIL="/Game/RecordShop/Art/Environment/ShopDetails/"
FURNITURE="/Game/RecordShop/Art/Environment/Furniture/Phase8C/Meshes/"
COVER="/Game/RecordShop/Art/Environment/ListeningBar/Materials/"
SHELF="/Game/RecordShop/Interaction/Actors/BP_RecordShelf.BP_RecordShelf_C"
LEVELS=u.get_editor_subsystem(u.LevelEditorSubsystem)
EDITOR=u.get_editor_subsystem(u.UnrealEditorSubsystem)
OPS=u.get_editor_subsystem(u.EditorActorSubsystem)
NO=u.CollisionEnabled.NO_COLLISION
R={"complete":True,"pass":False,"actors":{},"mesh_changes":[],"hidden":[]}

def find_component(actor):
    comp=actor.get_component_by_class(u.StaticMeshComponent)
    assert comp is not None,actor.get_actor_label()
    return comp


def hide(actors,label,preserve_collision=False):
    actor=actors[label]
    comp=find_component(actor)
    comp.set_visibility(False,True)
    if not preserve_collision:
        comp.set_collision_enabled(NO)
        if hasattr(comp,"set_can_ever_affect_navigation"):
            comp.set_can_ever_affect_navigation(False)
    R["hidden"].append({"name":label,"collision_preserved":preserve_collision})


def add_furniture_bounds(actors,label,position,yaw,dimensions):
    name=label+"_Collision"
    center=u.Vector(position[0],position[1],position[2]+dimensions[2]/2)
    angle=u.Rotator(roll=0,pitch=0,yaw=yaw)
    actor=actors.get(name)
    if not actor:
        actor=OPS.spawn_actor_from_class(u.StaticMeshActor,center,angle)
        actor.set_actor_label(name)
    else:
        actor.set_actor_location_and_rotation(center,angle,False,True)
    actor.set_folder_path(u.Name("Phase8C/Collision"))
    actor.set_actor_scale3d(u.Vector(*(d/100 for d in dimensions)))
    part=find_component(actor)
    part.set_static_mesh(u.load_asset("/Engine/BasicShapes/Cube.Cube"))
    part.set_collision_profile_name("BlockAll")
    part.set_visibility(False,True)
    R["actors"][name]={"invisible_collision_box_cm":dimensions,"position":position,"yaw":yaw}


def place(actors,label,path,position,yaw=0,scale=(1,1,1),solid=False,cover=None):
    mesh=u.load_asset(path)
    assert mesh,path
    actor=actors.get(label)
    if not actor:
        actor=OPS.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*position),u.Rotator(roll=0,pitch=0,yaw=yaw))
        assert actor,label
        actor.set_actor_label(label)
    else:
        actor.set_actor_location_and_rotation(u.Vector(*position),u.Rotator(roll=0,pitch=0,yaw=yaw),False,True)
    actor.set_folder_path(u.Name("Phase8C/Interior"))
    actor.set_actor_scale3d(u.Vector(*scale))
    component=find_component(actor)
    assert component.set_static_mesh(mesh) or component.get_editor_property("static_mesh")==mesh,label
    if solid and path.startswith(FURNITURE):
        component.set_collision_profile_name("BlockAll")
    else:
        component.set_collision_enabled(NO)
        if hasattr(component,"set_can_ever_affect_navigation"):
            component.set_can_ever_affect_navigation(False)
        if solid:
            footprint={"Phase8C_ReadingBench":(184,54,88),"Phase8C_ReadingSideTable":(42,42,44)}
            add_furniture_bounds(actors,label,position,yaw,footprint[label])
    if cover:
        artwork=u.load_asset(COVER+f"M_Shelf_{cover}_Cover")
        assert artwork,cover
        slots=mesh.get_editor_property("static_materials")
        idx=next(i for i,x in enumerate(slots) if str(x.get_editor_property("imported_material_slot_name"))=="CoverArtwork")
        component.set_material(idx,artwork)
    R["actors"][label]={"asset":path,"position":position,"yaw":yaw,"physical_collision":solid,"cover":cover}
    return actor


def add_catalogue_interaction(actors,center):
    cls=u.load_class(None,SHELF)
    assert cls
    name="BP_RecordShelf_CentralIsland"
    actor=actors.get(name)
    if not actor:
        actor=OPS.spawn_actor_from_class(cls,u.Vector(center[0],center[1],64),u.Rotator(0,0,0))
        assert actor
        actor.set_actor_label(name)
    box=actor.get_component_by_class(u.BoxComponent)
    assert box
    box.set_relative_location(u.Vector(0,0,0),False,True)
    box.set_box_extent(u.Vector(46,80,42),True)
    # Match the established custom Interactable trace channel without blocking the player.
    source=actors["BP_RecordShelf_01"].get_component_by_class(u.BoxComponent)
    assert source
    collision=source.get_collision_profile_name()
    box.set_collision_profile_name(collision)
    box.set_collision_enabled(source.get_collision_enabled())
    box.set_collision_object_type(source.get_collision_object_type())
    for channel in (u.CollisionChannel.ECC_PAWN,u.CollisionChannel.ECC_CAMERA,u.CollisionChannel.ECC_VISIBILITY):
        box.set_collision_response_to_channel(channel,source.get_collision_response_to_channel(channel))
    if hasattr(box,"set_can_ever_affect_navigation"):
        box.set_can_ever_affect_navigation(False)
    R["island_interaction"]={"actor":name,"profile":str(collision),"source":source.get_path_name()}


def dress():
    assert LEVELS.load_level(SCENE)
    world=EDITOR.get_editor_world()
    assert LEVELS.set_current_level_by_name(world.get_name())
    actors={a.get_actor_label():a for a in OPS.get_all_level_actors()}
    keep={label:a.get_actor_transform().export_text() for label,a in actors.items()
          if isinstance(a,(u.CameraActor,u.PlayerStart,u.TargetPoint)) or label.startswith(("BP_Turntable","BP_RecordShelf_"))}
    for label in ("GB_Floor","GB_BarCounter","Shop_CounterTop"):
        hide(actors,label,True)
    for label in [label for label in actors if label.startswith(("Shop_CounterSlat_","Shop_PendantStem","Shop_PendantShade","Shop_LightRail","Shop_AmpKnob","Shop_GB_Speaker_","Shop_BinSleeve","Shop_AlbumFrame","Shop_AlbumSleeve","Shop_WallRecord","Shop_WallLabel"))
                  or label in ("GB_CafeCounter","GB_CoffeeMachine","GB_Speaker_L","GB_Speaker_R","Shop_Amplifier","Shop_RecordBin")]:
        hide(actors,label,False)

    place(actors,"Phase8C_WalnutBoardFloor",SHELL+"SM_Phase8C_StaggeredWalnutFloor",(0,0,0))
    place(actors,"Phase8C_CeilingJoinery",SHELL+"SM_Phase8C_CeilingJoinery",(0,0,329))
    for x in (-210,210):
        for y in (-250,270):
            place(actors,f"Phase8C_EnamelPendant_{x}_{y}",SHELL+"SM_Phase8C_SpunEnamelPendant",(x,y,274))
    place(actors,"Phase8C_ListeningCounter",FURNITURE+"SM_8C_ListeningCounter",(100,400,0))
    place(actors,"Phase8C_LeftMonitor",SHELL+"SM_Phase8C_MonitorSpeaker",(-42,424,90),yaw=180,scale=(.89,.86,.93))
    place(actors,"Phase8C_RightMonitor",SHELL+"SM_Phase8C_MonitorSpeaker",(270,413,90),yaw=175,scale=(1.06,1,1.13))
    place(actors,"Phase8C_AnalogAmplifier",SHELL+"SM_Phase8C_AnalogAmplifier",(195,411,90),yaw=180)
    place(actors,"Phase8C_RecordCareTray",DETAIL+"SM_RecordCareTray",(-83,412,90),yaw=9)
    place(actors,"Phase8C_ReadingBench",SHELL+"SM_Phase8C_ReadingBench",(421,-300,0),yaw=90,solid=True)
    place(actors,"Phase8C_ReadingSideTable",SHELL+"SM_Phase8C_SideTable",(359,-392,0),solid=True)
    place(actors,"Phase8C_ReadingPottedPlant",SHELL+"SM_Phase8C_BroadleafPot",(359,-392,44.8),yaw=27,scale=(.80,.80,.80))
    place(actors,"Phase8C_StockingCrate",DETAIL+"SM_RecordStockCrate",(383,-102,0),yaw=164)
    stool=actors.get("GB_CustomerSeat_01")
    if stool:
        hide(actors,"GB_CustomerSeat_01",True)
    for label in [name for name in actors if name.startswith("Shop_Stool")]:
        hide(actors,label,True)
    place(actors,"Phase8C_BentwoodStool",DETAIL+"SM_ListeningStool",(-40,290,0),yaw=7)
    place(actors,"Phase8C_BentwoodStool_Right",DETAIL+"SM_ListeningStool",(230,290,0),yaw=-9)
    for i,(rid,pos,yaw) in enumerate((
        ("RS002",(449,-318,158),90),("RS006",(449,-254,158),90),
        ("RS009",(-80,599,204),180),("RS012",(62,599,218),180),("RS010",(186,599,204),180))):
        size=1.27 if i==3 else 1.10 if i>1 else 1
        place(actors,f"Phase8C_WallJacket_{i+1:02d}",DETAIL+"SM_JacketFrame",pos,yaw,scale=(size,size,size),cover=rid)
    center=(-175,-110,0)
    place(actors,"Phase8C_RecordFlipIsland",FURNITURE+"SM_8C_LPFlipIsland",center,solid=True)
    add_catalogue_interaction(actors,center)
    assert all(actors[label].get_actor_transform().export_text()==transform for label,transform in keep.items())
    assert LEVELS.save_current_level(),SCENE
    R["protected_anchors"]=sorted(keep)
    R["map"]=SCENE


try:
    dress()
    R["pass"]=True
except Exception:
    R["fatal"]=traceback.format_exc()
Path(os.environ["MVP_RESULT"]).write_text(json.dumps(R,indent=2),encoding="utf8")

