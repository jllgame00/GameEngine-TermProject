"""Build native static-mesh packages without opening or saving a level."""
from pathlib import Path
import hashlib,json,os,traceback
import unreal as ue

work=Path(__file__).resolve().parents[1];project=(work/'Project').resolve();assert Path(ue.Paths.project_dir()).resolve()==project
dst='/Game/RecordShop/Art/Environment/ShopDetails'; art='/Game/RecordShop/Art/Environment/ListeningBar/Materials/'
out=Path(os.environ['DETAIL_OUT']); report={'pass':False,'complete':False,'meshes':{},'textures':{},'files':{}}; ml=ue.MaterialEditingLibrary; al=ue.EditorAssetLibrary; at=ue.AssetToolsHelpers.get_asset_tools()


def log():out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')


def task(source,folder,options=None):
    action=ue.AssetImportTask();action.filename=str(source);action.destination_path=folder;action.destination_name=source.stem;action.replace_existing=False;action.automated=True;action.save=True
    if options:
        action.factory=ue.FbxFactory();action.options=options
    at.import_asset_tasks([action]);assets=action.get_objects();result=[a for a in assets if a.get_name()==source.stem]
    assert len(result)==1,(source,action.imported_object_paths);return result[0]


def color_sample(mat,tex,x,y,kind=None):
    exp=ml.create_material_expression(mat,ue.MaterialExpressionTextureSample,x,y);exp.texture=tex
    if kind:exp.sampler_type=kind
    return exp


def connect(expr,pin,property_):assert ml.connect_material_property(expr,pin,property_),property_


def build():
    verify=os.environ.get('DETAIL_VERIFY')=='1';ue.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX False')
    al.make_directory(dst);al.make_directory(dst+'/Materials');tex={}
    for path in sorted((work/'Textures').glob('*.png')):
        asset=al.load_asset(dst+'/Materials/'+path.stem) if al.does_asset_exist(dst+'/Materials/'+path.stem) else task(path,dst+'/Materials')
        assert isinstance(asset,ue.Texture2D),path
        setting=ue.TextureCompressionSettings.TC_NORMALMAP if path.stem.endswith('_Normal') else ue.TextureCompressionSettings.TC_MASKS if path.stem.endswith('_ORM') else ue.TextureCompressionSettings.TC_DEFAULT
        srgb=setting==ue.TextureCompressionSettings.TC_DEFAULT
        if not verify:
            asset.set_editor_property('compression_settings',setting);asset.set_editor_property('srgb',srgb)
            if path.stem.endswith('_Normal'):asset.set_editor_property('flip_green_channel',True)
            assert al.save_loaded_asset(asset,False)
        assert asset.get_editor_property('compression_settings')==setting and asset.get_editor_property('srgb')==srgb
        tex[path.stem]=asset;report['textures'][path.stem]={'size':[asset.blueprint_get_size_x(),asset.blueprint_get_size_y()],'srgb':srgb,'compression':str(setting)}
    materials={}
    for slot,name in [('DetailSurfaces','M_DetailSurfaces'),('StockSleeves','M_StockSleeves')]:
        mat=al.load_asset(dst+'/Materials/'+name) if al.does_asset_exist(dst+'/Materials/'+name) else at.create_asset(name,dst+'/Materials',ue.Material,ue.MaterialFactoryNew())
        if not verify:
            ml.delete_all_material_expressions(mat);prop=ue.MaterialProperty
            c=color_sample(mat,tex['T_DetailSurfaces_Base' if slot=='DetailSurfaces' else 'T_StockSleeves'],-450,-140)
            connect(c,'RGB',prop.MP_BASE_COLOR)
            if slot=='DetailSurfaces':
                orm=color_sample(mat,tex['T_DetailSurfaces_ORM'],-450,100,ue.MaterialSamplerType.SAMPLERTYPE_MASKS);connect(orm,'R',prop.MP_AMBIENT_OCCLUSION);connect(orm,'G',prop.MP_ROUGHNESS);connect(orm,'B',prop.MP_METALLIC)
                normal=color_sample(mat,tex['T_DetailSurfaces_Normal'],-450,370,ue.MaterialSamplerType.SAMPLERTYPE_NORMAL);connect(normal,'RGB',prop.MP_NORMAL)
            else:
                v=ml.create_material_expression(mat,ue.MaterialExpressionConstant,-450,110);v.set_editor_property('r',.82);connect(v,'',prop.MP_ROUGHNESS)
            assert not list(ml.recompile_material(mat));assert al.save_loaded_asset(mat,False)
        assert ml.get_material_property_input_node(mat,ue.MaterialProperty.MP_BASE_COLOR).texture==tex['T_DetailSurfaces_Base' if slot=='DetailSurfaces' else 'T_StockSleeves']
        materials[slot]=mat
    materials['CoverArtwork']=al.load_asset(art+'M_Shelf_RS005_Cover');assert isinstance(materials['CoverArtwork'],ue.Material)
    for i in range(1,13):
        cover=al.load_asset(art+f'M_Shelf_RS{i:03d}_Cover');assert ml.get_material_property_input_node(cover,ue.MaterialProperty.MP_BASE_COLOR).texture.get_name()==f'T_RS{i:03d}_Cover'
    sm=ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem);assert sm,'Run the normal editor with -ExecutePythonScript.';source=json.loads((work/'model-source.json').read_text(encoding='utf8'))
    for name,model in source.items():
        if al.does_asset_exist(dst+'/'+name):mesh=al.load_asset(dst+'/'+name)
        else:
            assert not verify,name
            opts=ue.FbxImportUI();opts.automated_import_should_detect_type=False;opts.mesh_type_to_import=ue.FBXImportType.FBXIT_STATIC_MESH;opts.import_as_skeletal=False;opts.import_mesh=True;opts.import_materials=False;opts.import_textures=False;opts.import_animations=False
            info=opts.static_mesh_import_data;info.combine_meshes=True;info.auto_generate_collision=False;info.generate_lightmap_u_vs=True;info.normal_import_method=ue.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS;info.convert_scene=True;info.convert_scene_unit=True
            mesh=task(work/'FBX'/(name+'.fbx'),dst,opts)
        assert isinstance(mesh,ue.StaticMesh),name
        if not verify:
            for i,entry in enumerate(mesh.get_editor_property('static_materials')):
                key=str(entry.get_editor_property('material_slot_name'));assert key in materials,(name,key);mesh.set_material(i,materials[key])
            mesh.set_editor_property('allow_cpu_access',False)
            if name in ('SM_ListeningStool','SM_RecordStockCrate') and sm.get_simple_collision_count(mesh)+sm.get_convex_collision_count(mesh)==0:
                shape=ue.ScriptCollisionShapeType.BOX if name=='SM_RecordStockCrate' else ue.ScriptCollisionShapeType.NDOP26
                assert sm.add_simple_collisions(mesh,shape)>=0
            assert al.save_loaded_asset(mesh,False)
        slots=[str(x.get_editor_property('material_slot_name')) for x in mesh.get_editor_property('static_materials')];assert set(slots)==set(model['slots']),(slots,model['slots'])
        for i,slot in enumerate(slots):assert mesh.get_material(i)==materials[slot],(name,i,slot)
        lo=mesh.get_bounding_box().min;hi=mesh.get_bounding_box().max
        lod=ue.GeometryScriptMeshReadLOD();lod.lod_type=ue.GeometryScriptLODType.RENDER_DATA
        dynamic=ue.DynamicMesh();_,outcome=ue.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(mesh,dynamic,ue.GeometryScriptCopyMeshFromAssetOptions(),lod)
        assert outcome==ue.GeometryScriptOutcomePins.SUCCESS,outcome
        progress={'path':mesh.get_path_name(),'bounds_cm':[[lo.x,lo.y,lo.z],[hi.x,hi.y,hi.z]],'slots':{slot:{'index':i,'default':materials[slot].get_path_name()} for i,slot in enumerate(slots)},'sections':[], 'lods':sm.get_lod_count(mesh), 'source_uv_channels':sm.get_num_uv_channels(mesh,0),'uv_channels':ue.GeometryScript_MeshQueries.get_num_uv_sets(dynamic),'lightmap_coordinate_index':mesh.get_editor_property('light_map_coordinate_index'),'simple_collision':sm.get_simple_collision_count(mesh),'convex_collision':sm.get_convex_collision_count(mesh),'saved_allow_cpu_access':mesh.get_editor_property('allow_cpu_access')}
        assert progress['saved_allow_cpu_access'] is False
        mesh.set_editor_property('allow_cpu_access',True)
        for i in range(mesh.get_num_sections(0)):
            verts,ids,normals,uv,tangents=ue.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,i);entry={'slot':slots[i],'triangles':len(ids)//3,'vertices':len(verts),'zero_tangents':sum(t.tangent_x.length()<.99 for t in tangents)}
            if slots[i]=='CoverArtwork':
                entry['face_positions_cm']=[[round(v.x,4),round(v.y,4),round(v.z,4)] for v in verts];entry['uv0']=[[v.x,v.y] for v in uv];entry['normal']=[round(v,4) for v in normals[0].to_tuple()]
            assert entry['vertices'] and entry['triangles'] and not entry['zero_tangents'],(name,entry);progress['sections'].append(entry)
        mesh.set_editor_property('allow_cpu_access',False)
        progress['triangles']=sum(r['triangles'] for r in progress['sections']);assert abs(progress['triangles']-model['triangles'])<=18,(name,progress['triangles'],model['triangles']);assert progress['uv_channels']>=2,progress
        if name!='SM_JacketFrame':assert abs(lo.z)<.01,(name,lo)
        assert progress['simple_collision']+progress['convex_collision']==(1 if name in ('SM_RecordStockCrate','SM_ListeningStool') else 0),progress
        report['meshes'][name]=progress;log()
    packages=project/'Content/RecordShop/Art/Environment/ShopDetails'
    for file in sorted(packages.rglob('*.uasset')):report['files'][file.relative_to(project).as_posix()]=hashlib.sha256(file.read_bytes()).hexdigest()
    assert len(report['files'])==10,report['files'];report.update(complete=True,**{'pass':True})


try:build()
except BaseException:report['fatal']=traceback.format_exc();report['complete']=True
log()
