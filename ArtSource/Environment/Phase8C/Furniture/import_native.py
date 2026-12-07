"""Import the two furniture assets and their local finishes into the private project."""
import json
import os
import sys
import traceback
from pathlib import Path

import unreal as ue

base=Path(__file__).resolve().parent
assert Path(ue.Paths.project_dir()).resolve()==base/"Project"
source=base/"Sources"
dest="/Game/RecordShop/Art/Environment/Furniture/Phase8C"
materials=["Walnut","SmokedWalnut","Bronze","Graphite","Catalogue"]
pieces=["SM_8C_LPFlipIsland","SM_8C_ListeningCounter"]
tools=ue.AssetToolsHelpers.get_asset_tools()
assets=ue.EditorAssetLibrary
lib=ue.MaterialEditingLibrary
result={"complete":False,"pass":False,"dest":dest,"assets":[],"meshes":{}}

def import_one(path,folder,opts=None):
    t=ue.AssetImportTask()
    t.set_editor_property("filename",str(path))
    t.set_editor_property("destination_path",folder)
    t.set_editor_property("destination_name",path.stem)
    t.set_editor_property("automated",True)
    t.set_editor_property("replace_existing",True)
    t.set_editor_property("save",False)
    if opts:
        t.set_editor_property("options",opts)
        t.set_editor_property("factory",ue.FbxFactory())
    tools.import_asset_tasks([t])
    obj=ue.load_asset(folder+"/"+path.stem)
    assert obj,(path,list(t.get_editor_property("imported_object_paths")))
    return obj
def save(obj):
    assert assets.save_loaded_asset(obj,False),obj.get_name()
    result["assets"].append(obj.get_path_name().split(".")[0])
def linear(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def tint(hexcode):
    return ue.LinearColor(*(linear(int(hexcode[i:i+2],16)/255) for i in (0,2,4)),1.0)

def material(key,textures):
    name="M_8C_"+key;folder=dest+"/Materials"
    obj=ue.load_asset(folder+"/"+name) if assets.does_asset_exist(folder+"/"+name) else tools.create_asset(name,folder,ue.Material,ue.MaterialFactoryNew())
    assert obj
    lib.delete_all_material_expressions(obj)
    def expr(cls,x,y):return lib.create_material_expression(obj,cls,x,y)
    def sample(texkey,kind,x,y):
        val=expr(ue.MaterialExpressionTextureSample,x,y)
        val.set_editor_property("texture",textures[texkey]);val.set_editor_property("sampler_type",kind)
        return val
    def connect(start,op,prop):assert lib.connect_material_property(start,op,prop),(key,prop)
    def scalar(val,prop,y):
        src=expr(ue.MaterialExpressionConstant,-300,y);src.set_editor_property("r",val);connect(src,"",prop)
    P=ue.MaterialProperty
    if key in ("Walnut","SmokedWalnut"):
        wood=sample("T_8C_Walnut",ue.MaterialSamplerType.SAMPLERTYPE_COLOR,-800,-20)
        if key=="SmokedWalnut":
            t=expr(ue.MaterialExpressionConstant3Vector,-800,135);t.set_editor_property("constant",ue.LinearColor(.64,.59,.56,1))
            mix=expr(ue.MaterialExpressionMultiply,-475,5);assert lib.connect_material_expressions(wood,"RGB",mix,"A")
            assert lib.connect_material_expressions(t,"",mix,"B");connect(mix,"",P.MP_BASE_COLOR)
        else:connect(wood,"RGB",P.MP_BASE_COLOR)
        n=sample("T_8C_Walnut_N",ue.MaterialSamplerType.SAMPLERTYPE_NORMAL,-500,260);connect(n,"RGB",P.MP_NORMAL)
        rough=sample("T_8C_Walnut_R",ue.MaterialSamplerType.SAMPLERTYPE_MASKS,-520,490);connect(rough,"R",P.MP_ROUGHNESS)
    elif key=="Catalogue":
        ink=sample("T_8C_CataloguePrint",ue.MaterialSamplerType.SAMPLERTYPE_COLOR,-480,0);connect(ink,"RGB",P.MP_BASE_COLOR)
        scalar(.78,P.MP_ROUGHNESS,260)
    else:
        matte=expr(ue.MaterialExpressionConstant3Vector,-320,0);matte.set_editor_property("constant",tint("A48451" if key=="Bronze" else "484944"))
        connect(matte,"",P.MP_BASE_COLOR)
        scalar(.78 if key=="Bronze" else .10,P.MP_METALLIC,140)
        scalar(.37 if key=="Bronze" else .60,P.MP_ROUGHNESS,250)
    errors=list(lib.recompile_material(obj));assert not errors,(key,errors)
    save(obj)
    return obj

def main():
    for folder in (dest,dest+"/Materials",dest+"/Textures",dest+"/Meshes"):
        assets.make_directory(folder)
    reuse=os.environ.get("RS8C_MESHES_ONLY")=="1"
    textures={}
    for path in sorted((source/"Textures").glob("*.png")):
        if reuse:
            assetpath=dest+"/Textures/"+path.stem
            textures[path.stem]=ue.load_asset(assetpath);assert textures[path.stem]
            result["assets"].append(assetpath)
            continue
        tex=import_one(path,dest+"/Textures")
        assert isinstance(tex,ue.Texture2D)
        if path.stem.endswith("_N"):
            tex.set_editor_property("compression_settings",ue.TextureCompressionSettings.TC_NORMALMAP)
            tex.set_editor_property("srgb",False)
            tex.set_editor_property("flip_green_channel",True)
        elif path.stem.endswith("_R"):
            tex.set_editor_property("compression_settings",ue.TextureCompressionSettings.TC_MASKS)
            tex.set_editor_property("srgb",False)
        else:
            tex.set_editor_property("compression_settings",ue.TextureCompressionSettings.TC_DEFAULT)
            tex.set_editor_property("srgb",True)
        save(tex);textures[path.stem]=tex
    mats={}
    for key in materials:
        nm="M_8C_"+key
        if reuse:
            assetpath=dest+"/Materials/"+nm
            mats[nm]=ue.load_asset(assetpath);assert mats[nm]
            result["assets"].append(assetpath)
        else:mats[nm]=material(key,textures)
    world=ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
    ue.SystemLibrary.execute_console_command(world,"Interchange.FeatureFlags.Import.FBX 0")
    sub=ue.get_default_object(ue.StaticMeshEditorSubsystem)
    for name in pieces:
        ui=ue.FbxImportUI()
        ui.set_editor_property("automated_import_should_detect_type",False)
        ui.set_editor_property("mesh_type_to_import",ue.FBXImportType.FBXIT_STATIC_MESH)
        for key,value in dict(import_mesh=True,import_textures=False,import_materials=False,import_animations=False,import_as_skeletal=False).items():ui.set_editor_property(key,value)
        opts=ui.get_editor_property("static_mesh_import_data")
        for key,value in dict(combine_meshes=False,auto_generate_collision=False,one_convex_hull_per_ucx=True,generate_lightmap_u_vs=True,convert_scene=True,force_front_x_axis=False,convert_scene_unit=True).items():opts.set_editor_property(key,value)
        obj=import_one(source/(name+".fbx"),dest+"/Meshes",ui)
        assert isinstance(obj,ue.StaticMesh),name
        slots=[]
        for i,slot in enumerate(obj.get_editor_property("static_materials")):
            key=str(slot.get_editor_property("material_slot_name"))
            assert key in mats,(name,key,list(mats))
            obj.set_material(i,mats[key]);slots.append(key)
        save(obj)
        bounds=obj.get_bounding_box()
        result["meshes"][name]={"min_cm":list(bounds.min.to_tuple()),"max_cm":list(bounds.max.to_tuple()),"simple_collision":sub.get_simple_collision_count(obj),"convex_collision":sub.get_convex_collision_count(obj),"draw_sections":obj.get_num_sections(0),"uv_channels":sub.get_num_uv_channels(obj,0),"vertices":sub.get_number_verts(obj,0),"materials":slots}
    result["pass"]=True
try:main()
except Exception:
    result["fatal"]=traceback.format_exc()
    ue.log_error(result["fatal"])
finally:
    result["complete"]=True
    (base/"native-import.json").write_text(json.dumps(result,indent=2),encoding="utf8")
assert result["pass"],result.get("fatal")
