"""Import original Phase 8C shell geometry and textures into an isolated Unreal project."""
import json
import os
from pathlib import Path
import traceback

import unreal as u

ROOT = Path(u.Paths.project_dir()).resolve()
assert ROOT == Path(os.environ["PHASE8C_PROJECT"]).resolve()
assert ROOT.parent.name == "Phase8C"
EXPORT = Path(__file__).resolve().parent / "Export"
BASE = "/Game/RecordShop/Art/Environment/Phase8CArchitecture"
EXISTING = "/Game/RecordShop/Art/Environment/ListeningBar/Materials/"
LIB = u.EditorAssetLibrary
TOOLS = u.AssetToolsHelpers.get_asset_tools()
EDIT = u.MaterialEditingLibrary
result = {"saved":[],"mesh_slots":{},"size_cm":{}}


def store(asset):
    assert LIB.save_loaded_asset(asset,False),asset.get_path_name()
    path=asset.get_path_name()
    if path not in result["saved"]:
        result["saved"].append(path)
    return asset


def load(name, sub):
    return u.load_asset(f"{BASE}/{sub}/{name}") if LIB.does_asset_exist(f"{BASE}/{sub}/{name}") else None


def ingest(name, ext, sub, factory, settings=None):
    asset=load(name,sub)
    if asset:
        return asset
    task=u.AssetImportTask()
    task.set_editor_property("filename",str(EXPORT/(name+ext)))
    task.set_editor_property("destination_path",BASE+"/"+sub)
    task.set_editor_property("automated",True)
    task.set_editor_property("save",False)
    task.set_editor_property("factory",factory)
    if settings:
        task.set_editor_property("options",settings)
    TOOLS.import_asset_tasks([task])
    paths=list(task.get_editor_property("imported_object_paths"))
    assert len(paths)==1,paths
    return u.load_asset(paths[0])


def texture(name, compression=None, srgb=True):
    tex=ingest(name,".png","Textures",u.TextureFactory())
    tex.set_editor_property("srgb",srgb)
    if compression:
        tex.set_editor_property("compression_settings",compression)
    return store(tex)


def texture_node(material,tex,x,y):
    node=EDIT.create_material_expression(material,u.MaterialExpressionTextureSample,x,y)
    node.set_editor_property("texture",tex)
    return node


def param(material, name, rgb, x, y):
    expression = EDIT.create_material_expression(material,u.MaterialExpressionVectorParameter,x,y)
    expression.set_editor_property("parameter_name",name)
    expression.set_editor_property("default_value",u.LinearColor(*rgb,1.0))
    return expression


def floor_material(base_map, rough_map, normal_map):
    parent=load("M_Phase8C_WalnutFloor","Materials")
    if not parent:
        parent=TOOLS.create_asset("M_Phase8C_WalnutFloor",BASE+"/Materials",u.Material,u.MaterialFactoryNew())
        color=texture_node(parent,base_map,-740,0)
        tint=param(parent,"BoardTint",(1,1,1),-700,215)
        color_mix=EDIT.create_material_expression(parent,u.MaterialExpressionMultiply,-360,0)
        assert EDIT.connect_material_expressions(color,"RGB",color_mix,"A")
        assert EDIT.connect_material_expressions(tint,"RGB",color_mix,"B")
        assert EDIT.connect_material_property(color_mix,"",u.MaterialProperty.MP_BASE_COLOR)
        rough=texture_node(parent,rough_map,-740,420)
        rough.set_editor_property("sampler_type",u.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
        assert EDIT.connect_material_property(rough,"R",u.MaterialProperty.MP_ROUGHNESS)
        normal=texture_node(parent,normal_map,-740,660)
        normal.set_editor_property("sampler_type",u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        assert EDIT.connect_material_property(normal,"RGB",u.MaterialProperty.MP_NORMAL)
        assert not list(EDIT.recompile_material(parent)),parent
    store(parent)
    tints=[(.88,.92,.97),(.96,.98,1), (1.03,1.02,1.01),(1.07,1.00,.97),(1.17,1.025,.965)]
    variants={}
    for i,tint in enumerate(tints):
        name=f"MI_Phase8C_WalnutFloor_{i}"
        asset=load(name,"Materials") or TOOLS.create_asset(name,BASE+"/Materials",u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
        asset.set_editor_property("parent",parent)
        EDIT.update_material_instance(asset)
        EDIT.set_material_instance_vector_parameter_value(asset,"BoardTint",u.LinearColor(*tint,1.0))
        EDIT.update_material_instance(asset)
        assert asset.get_editor_property("parent")==parent
        variants[f"FloorWalnut_{i}"]=store(asset)
    return variants


def lamp_diffuser():
    material=load("M_Phase8C_OpalDiffuser","Materials")
    if not material:
        material=TOOLS.create_asset("M_Phase8C_OpalDiffuser",BASE+"/Materials",u.Material,u.MaterialFactoryNew())
        base=param(material,"Opal",(.62,.57,.48),-480,0)
        emit=param(material,"OpalRadiance",(1.65,1.13,.68),-480,240)
        assert EDIT.connect_material_property(base,"RGB",u.MaterialProperty.MP_BASE_COLOR)
        assert EDIT.connect_material_property(emit,"RGB",u.MaterialProperty.MP_EMISSIVE_COLOR)
        assert not list(EDIT.recompile_material(material))
    return store(material)


def surface(name,rgb,roughness=.86,metal=0,two_sided=False):
    mat=load(name,"Materials")
    if not mat:
        mat=TOOLS.create_asset(name,BASE+"/Materials",u.Material,u.MaterialFactoryNew())
        dye=param(mat,"Dye",rgb,-520,0)
        rough=EDIT.create_material_expression(mat,u.MaterialExpressionConstant,-500,210)
        rough.set_editor_property("r",roughness)
        assert EDIT.connect_material_property(dye,"RGB",u.MaterialProperty.MP_BASE_COLOR)
        assert EDIT.connect_material_property(rough,"",u.MaterialProperty.MP_ROUGHNESS)
        if metal:
            shine=EDIT.create_material_expression(mat,u.MaterialExpressionConstant,-520,375)
            shine.set_editor_property("r",metal)
            assert EDIT.connect_material_property(shine,"",u.MaterialProperty.MP_METALLIC)
        mat.set_editor_property("two_sided",two_sided)
        assert not list(EDIT.recompile_material(mat))
    return store(mat)


def mesh_settings():
    spec=u.FbxImportUI()
    spec.set_editor_property("automated_import_should_detect_type",False)
    spec.set_editor_property("mesh_type_to_import",u.FBXImportType.FBXIT_STATIC_MESH)
    spec.set_editor_property("import_mesh",True)
    spec.set_editor_property("import_materials",False)
    spec.set_editor_property("import_textures",False)
    config=spec.get_editor_property("static_mesh_import_data")
    config.set_editor_property("combine_meshes",True)
    config.set_editor_property("auto_generate_collision",False)
    config.set_editor_property("generate_lightmap_u_vs",True)
    return spec


def import_mesh(name, table):
    mesh=ingest(name,".fbx","Meshes",u.FbxFactory(),mesh_settings())
    mats=mesh.get_editor_property("static_materials")
    slots=[]
    for index,item in enumerate(mats):
        slot=str(item.get_editor_property("imported_material_slot_name"))
        assert slot in table,(slot,table.keys())
        mesh.set_material(index,table[slot])
        assert mesh.get_editor_property("static_materials")[index].get_editor_property("material_interface")==table[slot],slot
        slots.append(slot)
    result["mesh_slots"][name]=slots
    bounds=mesh.get_bounding_box()
    size=bounds.max-bounds.min
    result["size_cm"][name]=[round(v,2) for v in (size.x,size.y,size.z)]
    store(mesh)


try:
    colors=texture("T_8C_FloorWood_Base")
    normals=texture("T_8C_FloorWood_Normal",u.TextureCompressionSettings.TC_NORMALMAP,False)
    rough=texture("T_8C_FloorWood_Rough",u.TextureCompressionSettings.TC_GRAYSCALE,False)
    floor=floor_material(colors,rough,normals)
    existing={"ShopWalnut":u.load_asset(EXISTING+"M_Shop_Walnut"),"CeilingPlaster":u.load_asset(EXISTING+"M_Shop_Plaster"),
              "LampBrass":u.load_asset(EXISTING+"M_Shop_Brass"),"LampCharcoal":u.load_asset(EXISTING+"M_Shop_Charcoal"),
              "LampOpal":lamp_diffuser()}
    existing["NookFabric"]=surface("M_Phase8C_NookFabric",(.065,.115,.09))
    existing["NookPiping"]=surface("M_Phase8C_NookPiping",(.11,.16,.105))
    finish={"SpeakerGrille":((.019,.016,.014),.79,0,False),"SpeakerCone":((.043,.034,.027),.69,0,False),
            "AmpAluminum":((.17,.158,.141),.34,.73,False),"AmpDial":((.6,.31,.069),.55,.15,False),
            "Terracotta":((.30,.10,.041),.74,0,False),"PotSoil":((.03,.023,.016),.94,0,False),
            "FoliageLight":((.09,.178,.043),.72,0,True),"FoliageShade":((.044,.108,.034),.75,0,True)}
    for name,(rgb,roughness,metal,two_sided) in finish.items():
        existing[name]=surface("M_Phase8C_"+name,rgb,roughness,metal,two_sided)
    assert all(existing.values())
    import_mesh("SM_Phase8C_StaggeredWalnutFloor",floor)
    import_mesh("SM_Phase8C_CeilingJoinery",existing)
    import_mesh("SM_Phase8C_SpunEnamelPendant",existing)
    import_mesh("SM_Phase8C_ReadingBench",existing)
    import_mesh("SM_Phase8C_SideTable",existing)
    import_mesh("SM_Phase8C_MonitorSpeaker",existing)
    import_mesh("SM_Phase8C_AnalogAmplifier",existing)
    import_mesh("SM_Phase8C_BroadleafPot",existing)
    dx,dy,_=result["size_cm"]["SM_Phase8C_StaggeredWalnutFloor"]
    assert 897<dx<901 and 1213<dy<1217,(dx,dy)
    result["pass"]=True
except Exception:
    result["pass"]=False
    result["fatal"]=traceback.format_exc()
finally:
    result["complete"]=True
    Path(os.environ["MVP_RESULT"]).write_text(json.dumps(result,indent=2),encoding="utf-8")

