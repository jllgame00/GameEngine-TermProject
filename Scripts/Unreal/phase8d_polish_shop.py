"""Save the Phase 8D architectural finish pass in the isolated review project."""
import json
import os
from pathlib import Path
import traceback
import unreal as u

project=Path(u.Paths.project_dir()).resolve()
assert project==Path(os.environ["PHASE8C_PROJECT"]).resolve() and project.parent.name=="Phase8D"
root=project.parents[2]
source=root/"ArtSource/Environment/Phase8D/Export"
base="/Game/RecordShop/Art/Environment/Phase8D"
bar="/Game/RecordShop/Art/Environment/ListeningBar/Materials/"
arch="/Game/RecordShop/Art/Environment/Phase8CArchitecture/"
maps="/Game/RecordShop/Maps/Greybox/"
library=u.EditorAssetLibrary
assets=u.AssetToolsHelpers.get_asset_tools()
edit=u.MaterialEditingLibrary
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
report={"complete":True,"pass":False,"assets":{},"layouts":{},"lighting":{}}


def asset(name,folder,kind,factory):
    path=f"{base}/{folder}/{name}"
    return u.load_asset(path) if library.does_asset_exist(path) else assets.create_asset(name,f"{base}/{folder}",kind,factory)


def ingest(name,ext,folder,factory,options=None):
    path=f"{base}/{folder}/{name}"
    if library.does_asset_exist(path):
        return u.load_asset(path)
    task=u.AssetImportTask()
    task.filename=str(source/(name+ext))
    task.destination_path=f"{base}/{folder}"
    task.automated=True
    task.save=False
    task.factory=factory
    if options is not None:
        task.options=options
    assets.import_asset_tasks([task])
    imported=task.get_editor_property("imported_object_paths")
    assert len(imported)==1,(name,imported)
    return u.load_asset(imported[0])


def store(item):
    assert library.save_loaded_asset(item,False),item.get_path_name()
    return item


def texture(name,normal=False):
    tex=ingest(name,".png","Textures",u.TextureFactory())
    if normal:
        tex.set_editor_property("srgb",False)
        tex.set_editor_property("compression_settings",u.TextureCompressionSettings.TC_NORMALMAP)
    return store(tex)


def node(mat,kind,x=-420,y=0,**props):
    value=edit.create_material_expression(mat,getattr(u,"MaterialExpression"+kind),x,y)
    for key,item in props.items():
        value.set_editor_property(key,item)
    return value


def join(source,target,input,output=""):
    assert edit.connect_material_expressions(source,output,target,input),(
        source,target,input,output,list(edit.get_material_expression_input_names(target)))


def bind(value,prop,output=""):
    assert edit.connect_material_property(value,output,getattr(u.MaterialProperty,"MP_"+prop)),prop


def coords(mat,mode,scale):
    if mode=="uv":
        pos=node(mat,"TextureCoordinate",-960,-300,u_tiling=scale[0],v_tiling=scale[1])
        return pos
    world=node(mat,"WorldPosition",-1360,-300)
    if mode=="floor":
        p=node(mat,"ComponentMask",-1110,-300,r=True,g=True,b=False,a=False)
        join(world,p,"")
    else:
        mask=[node(mat,"ComponentMask",-1120,-400+i*145,**{pin:pin==channel for pin in "rgba"})
              for i,channel in enumerate("rgb")]
        for m in mask:
            join(world,m,"")
        horizontal=node(mat,"Add",-910,-420)
        join(mask[0],horizontal,"A")
        join(mask[1],horizontal,"B")
        p=node(mat,"AppendVector",-710,-300)
        join(horizontal,p,"A")
        join(mask[2],p,"B")
    divisor=node(mat,"Constant2Vector",-690,-145,r=scale[0],g=scale[1])
    div=node(mat,"Divide",-490,-300)
    join(p,div,"A")
    join(divisor,div,"B")
    return div


def sampled(mat, tex, uv, y, normal=False):
    value=node(mat,"TextureSample",-280,y,texture=tex)
    if normal:
        value.set_editor_property("sampler_type",u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    if uv:
        join(uv,value,"")
    return value


def surface(name, color, rough=.85, spec=.26, metal=0, glow=0, normal=None, uv=None, two_sided=False, board=False):
    mat=asset("M_8D_"+name,"Materials",u.Material,u.MaterialFactoryNew())
    edit.delete_all_material_expressions(mat)
    mat.set_editor_property("two_sided",two_sided)
    uv_node=coords(mat,*uv) if uv else None
    if isinstance(color,tuple):
        base_color=node(mat,"Constant3Vector",constant=u.LinearColor(*color,1))
        output=""
    else:
        base_color=sampled(mat,color,uv_node,0)
        output="RGB"
    if board:
        tint=node(mat,"VectorParameter",-220,380,parameter_name="BoardTint",default_value=u.LinearColor(1,1,1,1))
        mix=node(mat,"Multiply",20,0)
        join(base_color,mix,"A",output)
        join(tint,mix,"B","RGB")
        base_color,output=mix,""
    bind(base_color,"BASE_COLOR",output)
    bind(node(mat,"Constant",r=rough,y=160),"ROUGHNESS")
    bind(node(mat,"Constant",r=spec,y=280),"SPECULAR")
    if metal:
        bind(node(mat,"Constant",r=metal,y=400),"METALLIC")
    if normal:
        bind(sampled(mat,normal,uv_node,560,normal=True),"NORMAL","RGB")
    if glow:
        emission=node(mat,"Multiply",60,460)
        join(base_color,emission,"A",output)
        join(node(mat,"Constant",r=glow,y=520),emission,"B")
        bind(emission,"EMISSIVE_COLOR")
    errors=list(edit.recompile_material(mat))
    assert not errors,(name,errors)
    return store(mat)


def textured(name,tex,rough=.88,spec=.24,normal=False,uv=None,two_sided=False):
    return surface(name,texture("T_8D_"+tex),rough,spec,normal=texture("T_8D_"+tex+"_N",True) if normal else None,
                   uv=uv,two_sided=two_sided)


def model(name,slots):
    opt=u.FbxImportUI()
    opt.automated_import_should_detect_type=False
    opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
    opt.import_as_skeletal=False
    opt.import_materials=False
    opt.import_textures=False
    opts=opt.static_mesh_import_data
    opts.combine_meshes=True
    opts.auto_generate_collision=False
    opts.generate_lightmap_u_vs=True
    mesh=ingest("SM_8D_"+name,".fbx","Meshes",u.FbxFactory(),opt)
    applied=[]
    for i,slot in enumerate(mesh.get_editor_property("static_materials")):
        key=str(slot.get_editor_property("imported_material_slot_name"))
        mesh.set_material(i,slots[key])
        assert mesh.get_editor_property("static_materials")[i].get_editor_property("material_interface")==slots[key]
        applied.append(key)
    b=mesh.get_bounding_box()
    assert (b.max-b.min).length()>1,name
    report["assets"][name]={"min":b.min.to_tuple(),"max":b.max.to_tuple(),"slots":applied}
    return store(mesh)


def begin(name):
    assert levels.load_level(maps+name),name
    assert levels.set_current_level_by_name(name),name
    return {a.get_actor_label():a for a in actors.get_all_level_actors()}


def part(a):
    component=a.get_component_by_class(u.StaticMeshComponent)
    assert component,a.get_actor_label()
    return component


def set_material(actor,material,slot=0):
    part(actor).set_material(slot,material)


def changes(component,**values):
    observed={}
    for name,value in values.items():
        old=component.get_editor_property(name)
        component.set_editor_property(name,value)
        new=component.get_editor_property(name)
        observed[name]=[old,new] if isinstance(new,(int,float,bool)) else [str(old),str(new)]
    return observed


def spawn(table,label,cls,pos,yaw=0,pitch=0):
    loc=u.Vector(*pos)
    rot=u.Rotator(pitch=pitch,yaw=yaw,roll=0)
    actor=table.get(label)
    if actor:
        actor.set_actor_location_and_rotation(loc,rot,False,True)
        assert (actor.get_actor_location()-loc).length()<.01,label
    else:
        actor=actors.spawn_actor_from_class(cls,loc,rot)
        assert actor,label
        actor.set_actor_label(label)
        table[label]=actor
    actor.set_folder_path("Phase8D")
    return actor


def place(table,label,mesh,pos,yaw=0,scale=(1,1,1),pitch=0,material=None):
    actor=spawn(table,label,u.StaticMeshActor,pos,yaw,pitch)
    actor.set_actor_scale3d(u.Vector(*scale))
    p=part(actor)
    p.set_static_mesh(mesh)
    p.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    if hasattr(p,"set_can_ever_affect_navigation"):
        p.set_can_ever_affect_navigation(False)
    else:
        p.set_editor_property("can_ever_affect_navigation",False)
    assert not p.get_editor_property("can_ever_affect_navigation")
    if material:
        p.set_material(0,material)
    report["layouts"][label]={"asset":mesh.get_path_name(),"loc":pos,"yaw":yaw,"scale":scale,"collision":False}
    return actor


def direction(mesh,toward):
    b=mesh.get_bounding_box()
    return 0 if (b.min.y+b.max.y)*toward>0 else 180


def setup():
    u.SystemLibrary.execute_console_command(None,"Interchange.FeatureFlags.Import.FBX 0")
    grey=u.load_asset(bar+"M_Shop_Charcoal")
    p={name:surface(name,rgb,rough,spec,metal,glow,two_sided=sides) for name,rgb,rough,spec,metal,glow,sides in (
        ("Trim",(.142,.127,.092),.73,.24,0,0,False),("Stone",(.272,.226,.177),.87,.31,0,0,False),
        ("Iron",(.034,.042,.035),.69,.32,.24,0,False),("Brass",(.375,.205,.081),.53,.40,.62,0,False),
        ("Shade",(.60,.44,.24),.93,.15,0,.17,True),("Pot",(.165,.082,.053),.92,.21,0,0,False),
        ("Soil",(.043,.028,.018),.97,.10,0,0,False),("Leaf",(.087,.154,.049),.78,.25,0,0,True),
        ("LeafDark",(.043,.086,.029),.93,.20,0,0,True),("Paper",(.50,.42,.29),.94,.13,0,0,False),
        ("RedPress",(.25,.083,.053),.9,.20,0,0,False),("Sign",(.56,.444,.32),.79,.22,0,.16,False),
        ("GlazedDark",(.046,.070,.075),.29,.47,0,0,False),("GlazedWarm",(.33,.217,.116),.50,.31,0,.13,False),
    )}
    p.update(Canvas=textured("Canvas","Awning",two_sided=True),Rug=textured("Rug","Rug",.99,.13),
             Mat=textured("Mat","Mat",.99,.13),GreenPress=textured("GreenPress","ListeningPress"),
             Teal=textured("TealPlaster","TealPlaster",.93,.21,True,("wall",(107,107))),
             Render=textured("FacadeRender","FacadeRender",.92,.22,True,("wall",(180,180))),
             Brick=textured("FiredBrick","FiredBrick",.91,.22,True,("wall",(194,82))),
             Paving=textured("Paving","Paving",.95,.18,False,("floor",(256,185))),
             Cushion=textured("Cushion","Cushion",.97,.12,True,("uv",(1.8,1.8))))
    walnut=surface("WalnutSatin",u.load_asset(arch+"Textures/T_8C_FloorWood_Base"),.79,.19,
                   normal=u.load_asset(arch+"Textures/T_8C_FloorWood_Normal"),board=True)
    board={}
    for i,tint in enumerate((.74,.77,.80,.83,.85)):
        instance=asset("MI_8D_WalnutSatin_"+str(i),"Materials",u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
        instance.set_editor_property("parent",walnut)
        edit.update_material_instance(instance)
        edit.set_material_instance_vector_parameter_value(instance,"BoardTint",u.LinearColor(tint,tint,tint,1))
        edit.update_material_instance(instance)
        board[i]=store(instance)
    mesh={name:model(name,p) for name in ("WovenRug","DoorMat","ReadingLamp","EntryBell","UpperSash","CanvasAwning","EntryPlanter","ListeningPress")}
    cube=u.load_asset("/Engine/BasicShapes/Cube")
    assert grey and cube
    return p,board,mesh,cube,grey


def main_room(p,board,m,cube,grey):
    scene=begin("L_RecordShop_Greybox")
    for label in ("GB_Wall_Left","GB_Wall_Right","GB_Wall_Back"):
        set_material(scene[label],p["Teal"])
    board_actor=scene["Phase8C_WalnutBoardFloor"]
    floor=part(board_actor)
    for i in range(floor.get_num_materials()):
        variant=int(floor.get_editor_property("static_mesh").get_material(i).get_name()[-1])
        set_material(board_actor,board[variant],i)
    seat=scene["Phase8C_ReadingBench"]
    assert "Fabric" in part(seat).get_material(1).get_name() or part(seat).get_material(1)==p["Cushion"]
    set_material(seat,p["Cushion"],1)
    place(scene,"Phase8D_ReadingRug",m["WovenRug"],(360,-308,1.1))
    place(scene,"Phase8D_ReadingLamp",m["ReadingLamp"],(419,-187,0))
    place(scene,"Phase8D_ReadingPress",m["ListeningPress"],(365,-391,44.8),yaw=14,scale=(.84,.84,.84))
    place(scene,"Phase8D_ThresholdMat",m["DoorMat"],(0,-566,1.1))
    place(scene,"Phase8D_EntryBell",m["EntryBell"],(67,-598,250),yaw=0)
    place(scene,"Phase8D_IslandEndplate",cube,(-175,-191.25,68),scale=(.47,.014,.09),material=grey)
    title=spawn(scene,"Phase8D_IslandCatalogue",u.TextRenderActor,(-175,-192.1,68),yaw=-90)
    text=title.get_editor_property("text_render")
    text.set_text("USED RECORDS")
    text.set_world_size(5.2)
    text.set_horizontal_alignment(u.HorizTextAligment.EHTA_CENTER)
    text.set_vertical_alignment(u.VerticalTextAligment.EVRTA_TEXT_CENTER)
    text.set_text_render_color(u.Color(207,181,137,255))
    jacket=u.load_asset("/Game/RecordShop/Art/Environment/ShopDetails/SM_JacketFrame")
    crate=u.load_asset("/Game/RecordShop/Art/Environment/ShopDetails/SM_RecordStockCrate")
    place(scene,"Phase8D_StockOnBackLedge",crate,(-203,584,141.55),yaw=180,scale=(.53,.53,.53))
    for j,(rid,x,fac) in enumerate((("RS004",-111,.79),("RS008",115,.83),("RS003",157,.75)),1):
        stand=place(scene,f"Phase8D_LedgeAlbum{j}",jacket,(x,588,141.5+20.8*fac),yaw=180,scale=(fac,fac,fac))
        set_material(stand,u.load_asset(bar+f"M_Shelf_{rid}_Cover"),1)
    for i,(label,x,y,z,s) in enumerate((
        ("Phase8C_WallJacket_01",449,-325,153,.82),("Phase8C_WallJacket_02",449,-250,169,1.24),
        ("Phase8C_WallJacket_03",-100,599,212,1.18),("Phase8C_WallJacket_04",62,599,229,1.25),
        ("Phase8C_WallJacket_05",248,599,201,.82)),1):
        actor=scene[label]
        actor.set_actor_location(u.Vector(x,y,z),False,True)
        actor.set_actor_scale3d(u.Vector(s,s,s))
    for label,value in scene.items():
        if label.startswith("Shop_AreaLight"):
            rect=value.get_component_by_class(u.RectLightComponent)
            report["lighting"][label]=changes(rect,intensity=950.,source_width=155.,source_height=135.,
                                               specular_scale=.66,indirect_lighting_intensity=1.18)
    glow=spawn(scene,"Phase8D_ReadingLampGlow",u.PointLight,(414,-187,137))
    light=glow.get_component_by_class(u.PointLightComponent)
    light.set_mobility(u.ComponentMobility.MOVABLE)
    changes(light,intensity=24.,source_radius=17.,soft_source_radius=24.,attenuation_radius=166.,
            specular_scale=.12,cast_shadows=False)
    light.set_light_color(u.LinearColor(1.,.71,.41,1.))
    fill=spawn(scene,"Phase8D_ConversationBounce",u.RectLight,(193,345,176),yaw=-135,pitch=-17)
    light=fill.get_component_by_class(u.RectLightComponent)
    light.set_mobility(u.ComponentMobility.MOVABLE)
    changes(light,intensity=68.,source_width=165.,source_height=120.,attenuation_radius=232.,
            specular_scale=0.,cast_shadows=False)
    light.set_light_color(u.LinearColor(1.,.86,.68,1.))
    assert levels.save_current_level()


def facade(p,m,cube):
    scene=begin("L_RecordShop_Greybox_Exterior")
    for label,item in list(scene.items()):
        if label.startswith("EXT_Front") and label.endswith("_In"):
            set_material(item,p["Teal"])
        elif label in ("EXT_Upper_Facade","EXT_Neighbour_R","EXT_Opp_Bldg4","EXT_Opp_Bldg5"):
            set_material(item,p["Brick"])
        elif label in ("EXT_Neighbour_L","EXT_Opp_Bldg3","EXT_Opp_Bldg6"):
            set_material(item,p["Render"])
        elif label in ("EXT_Sidewalk_Near","EXT_Sidewalk_Far"):
            set_material(item,p["Paving"])
        elif label.startswith(("EXT_Awning","EXT_Planter","EXT_Upper_WinSill")):
            # Keep existing collision and object identities below the new visuals.
            part(item).set_visibility(False,True)
    for i,x in enumerate((-300,0,300)):
        set_material(scene[f"EXT_Upper_Win{i}"],p["GlazedWarm" if i==1 else "GlazedDark"])
        place(scene,f"Phase8D_UpperWindow{i}",m["UpperSash"],(x,-634,575),yaw=direction(m["UpperSash"],-1))
    for i,x in enumerate((-265,265)):
        place(scene,f"Phase8D_Awning{i}",m["CanvasAwning"],(x,-620,194),
              yaw=direction(m["CanvasAwning"],-1))
    for i,x,sz,yaw in ((0,-430,1.,20),(1,-110,.91,160)):
        place(scene,f"Phase8D_Planter{i}",m["EntryPlanter"],(x,-665,0),yaw,scale=(sz,sz,sz))
    for label,item in list(scene.items()):
        if label.startswith(("EXT_Opp_Bldg4_W_","EXT_Opp_Bldg5_W_")) and "_340" in label:
            loc=item.get_actor_location()
            set_material(item,p["GlazedWarm" if int(loc.x)%3==0 else "GlazedDark"])
            place(scene,"Phase8D_StreetSash_"+label.removeprefix("EXT_Opp_"),m["UpperSash"],(loc.x,-1997,loc.z),
                  yaw=direction(m["UpperSash"],1),scale=(.67,.65,.72))
    for b,x in ((4,-505),(5,395)):
        item=scene[f"EXT_Opp_Bldg{b}_Shop"]
        set_material(item,p["GlazedDark" if b==4 else "GlazedWarm"])
        for i,dx in enumerate((-377,-248,-124,0,124,248,377)):
            place(scene,f"Phase8D_StreetMeridian{b}_{i}",cube,(x+dx,-1997,140),
                  scale=(.10,.055,2.24),material=p["Trim"])
        for i,z in enumerate((40,201,251)):
            place(scene,f"Phase8D_StreetRail{b}_{i}",cube,(x,-1995,z),scale=(7.68,.069,.09),material=p["Trim"])
    set_material(scene["EXT_Sign_Lightbox"],p["Sign"])
    report["lighting"]["EXT_Sign_Wash"]=changes(scene["EXT_Sign_Wash"].get_component_by_class(u.LightComponent),
                                               intensity=4.8,source_radius=27.,soft_source_radius=12.,specular_scale=.32)
    assert levels.save_current_level()


def lighting():
    for label,sun,sky,bias,angle,bloom,shadows in (
        ("Morning",12.2,2.05,-.15,4.1,.38,1.055),("Rain",1.25,1.64,.03,7.,.40,1.045),
        ("Sunset",8.2,1.22,-.19,3.3,.39,1.055),("Closing",.25,.58,-.54,5.,.34,1.085)
    ):
        sc=begin(f"L_RecordShop_Light_{label}")
        prefix="LGT_"+label+"_"
        sun_comp=sc[prefix+"Sun"].get_component_by_class(u.DirectionalLightComponent)
        sky_comp=sc[prefix+"SkyLight"].get_editor_property("light_component")
        pp=sc[prefix+"Grade"]
        settings=pp.get_editor_property("settings")
        prior_angle=sun_comp.get_editor_property("light_source_angle")
        sun_comp.set_light_source_angle(angle)
        report["lighting"][label]={
            "sun":{**changes(sun_comp,intensity=sun,specular_scale=.66),"light_source_angle":[prior_angle,angle]},
            "sky":changes(sky_comp,intensity=sky),
            "exposure":changes(settings,override_auto_exposure_bias=True,auto_exposure_bias=bias,override_bloom_intensity=True,
                               bloom_intensity=bloom,override_color_gamma_shadows=True,
                               color_gamma_shadows=u.Vector4(shadows,shadows,shadows,1),
                               override_color_gain_highlights=True,color_gain_highlights=u.Vector4(.94,.94,.94,1))
        }
        pp.set_editor_property("settings",settings)
        if label=="Closing":
            local=sc[prefix+"TurntableLight"].get_component_by_class(u.SpotLightComponent)
            report["lighting"][label]["turntable"]=changes(local,intensity=750.,source_radius=25.,soft_source_radius=20.,
                                                             specular_scale=.45)
        for key,actor in sc.items():
            if key.startswith(prefix+"StreetLamp"):
                changes(actor.get_component_by_class(u.LightComponent),source_radius=19.,soft_source_radius=29.,specular_scale=.47)
        assert levels.save_current_level()


try:
    palette,floor,models,cube,grey=setup()
    main_room(palette,floor,models,cube,grey)
    facade(palette,models,cube)
    lighting()
    report["pass"]=True
except Exception:
    report["fatal"]=traceback.format_exc()
finally:
    Path(os.environ["MVP_RESULT"]).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
