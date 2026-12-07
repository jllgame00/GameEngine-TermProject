"""Build supplementary shop fittings in metre units using Blender."""
from math import cos, sin, tau, pi
from mathutils import Vector
from pathlib import Path
import random
import bpy

out = Path(__file__).with_name("Export")
out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system = "METRIC"
colors = {"Trim":(.18,.15,.10),"Stone":(.32,.26,.19),"Iron":(.04,.048,.043),"Canvas":(.21,.052,.044),
          "Brass":(.40,.22,.10),"Shade":(.62,.46,.26),"Rug":(.21,.12,.09),"Mat":(.06,.05,.037),
          "Pot":(.22,.09,.048),"Soil":(.027,.020,.014),"Leaf":(.089,.154,.050),"LeafDark":(.048,.095,.026),
          "Paper":(.57,.46,.32),"GreenPress":(.059,.16,.129),"RedPress":(.27,.086,.058)}
materials={}
for name, rgb in colors.items():
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=(*rgb,1)
    materials[name]=mat


def paint(obj, key):
    obj.data.materials.append(materials[key])
    return obj


def make(verts, faces, key):
    data=bpy.data.meshes.new(key)
    data.from_pydata(verts,[],faces)
    data.update()
    obj=bpy.data.objects.new(key,data)
    bpy.context.collection.objects.link(obj)
    return paint(obj,key)


def box(pos,size,key,bevel=.004):
    bpy.ops.mesh.primitive_cube_add(size=1,location=pos)
    obj=bpy.context.object
    obj.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bevel:
        mod=obj.modifiers.new("Eased edge","BEVEL")
        mod.width,mod.segments=bevel,3
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return paint(obj,key)


def turned(profile,key,n=48,pleats=0):
    p=[(r*(1+pleats*cos(16*j*tau/n))*cos(j*tau/n),r*(1+pleats*cos(16*j*tau/n))*sin(j*tau/n),z)
       for r,z in profile for j in range(n)]
    faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)
           for i in range(len(profile)-1) for j in range(n)]
    obj=make(p,faces,key)
    for face in obj.data.polygons: face.use_smooth=True
    return obj


def rod(start,end,r,key):
    a,b=Vector(start),Vector(end)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=(b-a).length,location=(a+b)*.5)
    obj=bpy.context.object
    obj.rotation_euler=(b-a).to_track_quat("Z","Y").to_euler()
    return paint(obj,key)


def save(name,parts):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts: obj.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]
    bpy.ops.object.join()
    bpy.context.object.name=name
    bpy.context.scene.cursor.location=(0,0,0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    bpy.ops.export_scene.fbx(filepath=str(out/(name+".fbx")),use_selection=True,
                            object_types={"MESH"},add_leaf_bones=False,mesh_smooth_type="FACE")


def flat(width,length,key):
    corners=((-1,-1),(1,-1),(1,1),(-1,1))
    p=[(x*width/2,y*length/2,z) for z in (.003,.018) for x,y in corners]
    obj=make(p,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],key)
    uv=obj.data.uv_layers.new(name="Woven surface")
    for loop in obj.data.loops:
        x,y,_=p[loop.vertex_index]
        uv.data[loop.index].uv=(x/width+.5,y/length+.5)
    return obj


save("SM_8D_WovenRug",[flat(1.28,2.34,"Rug")])
save("SM_8D_DoorMat",[flat(1.33,.57,"Mat")])
save("SM_8D_ReadingLamp",[
    turned([(.0001,.006),(.155,.006),(.165,.015),(.159,.030),(.132,.051),(.0001,.051)],"Iron"),
    rod((0,0,.046),(0,0,1.40),.012,"Brass"),
    turned([(.211,1.24),(.215,1.25),(.134,1.55),(.125,1.55),(.202,1.25),(.211,1.24)],"Shade",64,.034),
    turned([(.0001,1.251),(.207,1.251),(.207,1.261),(.0001,1.261)],"Brass"),
])
save("SM_8D_EntryBell",[
    box((.082,0,.072),(.021,.102,.064),"Iron"),
    rod((.08,0,.08),(0,0,.086),.009,"Brass"),
    turned([(.066,-.024),(.070,-.022),(.061,-.009),(.052,.014),(.041,.061),(.022,.074),(.007,.076),
            (.007,.068),(.034,.059),(.043,.011),(.058,-.015),(.059,-.024),(.066,-.024)],"Brass"),
    rod((0,0,.052),(0,0,-.038),.008,"Iron")
])
sash=[box((x,.075,0),(.078,.15,2.21),"Trim",.009) for x in (-.717,.717)]
sash += [box((0,.075,z),(1.42,.15,.078),"Trim",.009) for z in (-1.066,1.066)]
sash += [box((0,.145,.14),(1.39,.042,.069),"Trim"),box((0,.142,0),(.046,.044,2.06),"Trim"),
         box((0,.099,-1.104),(1.63,.25,.071),"Stone",.012),
         box((0,.101,1.143),(1.59,.21,.086),"Stone",.012)]
save("SM_8D_UpperSash",sash)

n=49
points=[(-1.5+3*i/(n-1),y,1-y*.38+.019*sin(pi*y/.82)) for y in (0,.205,.41,.615,.82) for i in range(n)]
points += [(-1.5+3*i/(n-1),.82,.538+.032*cos((-1.5+3*i/(n-1))*tau/.50)) for i in range(n)]
canvas=make(points,[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(5) for i in range(n-1)],"Canvas")
uv=canvas.data.uv_layers.new(name="Sewn panels")
for loop in canvas.data.loops:
    x,y,z=points[loop.vertex_index]
    uv.data[loop.index].uv=((x+1.5)/3,y+max(0,.68-z))
canvas.modifiers.new("Canvas thickness","SOLIDIFY").thickness=.010
bars=[rod((x,0,.66),(x,.79,.69),.010,"Iron") for x in (-1.42,0,1.42)]
save("SM_8D_CanvasAwning",[canvas,*bars,rod((-1.49,.821,.685),(1.49,.821,.685),.009,"Brass")])

pot=turned([(.0001,.012),(.206,.012),(.224,.028),(.275,.394),(.287,.408),(.286,.453),
            (.266,.46),(.248,.432),(.195,.057),(.0001,.057)],"Pot",64)
soil=turned([(.0001,.410),(.248,.410),(.248,.420),(.0001,.420)],"Soil")
rng=random.Random(316)
leaves=[[],[]]
for i in range(144):
    a=i*2.39996+rng.uniform(-.35,.35)
    z=rng.uniform(.46,1.05)
    spread=(.105+.18*max(0,1-abs(z-.72)/.35))*rng.uniform(.5,1)
    base=Vector((spread*cos(a),spread*sin(a),z))
    side=Vector((-sin(a),cos(a),.04))
    axis=Vector((cos(a),sin(a),rng.uniform(.05,1.0))).normalized()
    width,length=rng.uniform(.021,.050),rng.uniform(.085,.15)
    for j in range(5):
        t=j/4
        w=max(.001,sin(pi*t)*width)
        mid=base+axis*(length*t)
        leaves[i%2].extend([mid-side*w-Vector((0,0,.26*w)),mid,mid+side*w-Vector((0,0,.26*w))])
leaf_parts=[make(v,[(o+j*3+k,o+j*3+k+1,o+j*3+k+4,o+j*3+k+3)
                    for o in range(0,len(v),15) for j in range(4) for k in range(2)],key)
            for v,key in zip(leaves,("Leaf","LeafDark"))]
stems=[rod((0,0,.416),(.16*cos(i),.16*sin(i),.76+.030*i),.008,"LeafDark") for i in range(7)]
save("SM_8D_EntryPlanter",[pot,soil,*leaf_parts,*stems])

press=[]
for z,angle,w,l,key in ((.006,-.10,.232,.305,"RedPress"),(.028,.13,.218,.296,"GreenPress")):
    for obj in (box((0,0,z),(w,l,.014),"Paper"),box((0,0,z+.009),(w+.005,l+.005,.006),key,.001),
                box((0,.071,z+.012),(w*.80,.025,.0017),"Paper",.0003)):
        obj.rotation_euler.z=angle
        press.append(obj)
save("SM_8D_ListeningPress",press)
bpy.ops.wm.save_as_mainfile(filepath=str(out/"RecordShop_FinalDetails.blend"))
