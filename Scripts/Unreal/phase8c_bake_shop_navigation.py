"""Build the authored shop navigation in the editor and persist only a proven path."""
import json, os, time, traceback
from pathlib import Path
import unreal as u

out=Path(os.environ["MVP_RESULT"])
map_name="/Game/RecordShop/Maps/Greybox/L_RecordShop_Greybox"
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ops=u.get_editor_subsystem(u.EditorActorSubsystem)
assert level.load_level(map_name)
world=editor.get_editor_world()
assert "/Saved/Phase8C/" in u.Paths.project_dir().replace("\\","/")
assert level.set_current_level_by_name(world.get_name())
recast=next(a for a in ops.get_all_level_actors() if a.get_actor_label()=="RecastNavMesh-Default")
recast.set_editor_property("runtime_generation",u.RuntimeGenerationType.STATIC)
system=u.NavigationSystemV1
system_object=system.get_navigation_system(world)
report={"complete":False,"pass":False,"nav":str(system_object),"recast":recast.get_path_name(),
        "generation":str(recast.get_editor_property("runtime_generation")),"observations":[]}
out.write_text(json.dumps(report,indent=2),encoding="utf8")
u.EditorPythonScripting.set_keep_python_script_alive(True)
started=time.monotonic()
checked=0
build_sent=False

def route(fr,to):
    path=system.find_path_to_location_synchronously(world,u.Vector(*fr),u.Vector(*to),None,None)
    if not path:return {"exists":False}
    return {"exists":path.is_valid(),"partial":path.is_partial(),
            "points":[[p.x,p.y,p.z] for p in path.get_editor_property("path_points")]}

def finish():
    report["complete"]=True
    out.write_text(json.dumps(report,indent=2),encoding="utf8")
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)

def tick(_):
    global checked,build_sent
    now=time.monotonic()
    if now-started<5 or now-checked<2: return
    if not build_sent:
        # The load_level invocation holds AsyncLoadLock until the editor ticks.
        u.SystemLibrary.execute_console_command(world,"RebuildNavigation")
        build_sent=True
        checked=now
        return
    checked=now
    try:
        inward=route((-625,-742,20),(80,220,90))
        outward=route((80,220,90),(625,-742,20))
        report["observations"].append({"elapsed":round(now-started,2),"entry":inward,"exit":outward})
        if all(x.get("exists") and not x.get("partial",True) for x in (inward,outward)):
            assert level.save_current_level(),map_name
            report["pass"]=True
            finish()
        elif now-started>32:
            report["fatal"]="Editor did not provide a complete path through the shopfront after navigation build."
            finish()
    except Exception:
        report["fatal"]=traceback.format_exc()
        finish()

handle=u.register_slate_post_tick_callback(tick)

