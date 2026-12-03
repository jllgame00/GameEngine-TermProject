"""Fabricate the LP flip-bin island and the low listening console in their actual shop dimensions."""
from pathlib import Path
import bpy
import math
import json
import sys

base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
from joinery import Cabinet, make_materials, V, WOOD, SMOKED, BRASS, DARK, PRINT, rectangle_uv, edge_uv, tab_uv, SOURCE

def soft_rectangle(u,v,rad=1.4,steps=5):
    points=[]
    for cx,cy,first in ((u/2-rad,v/2-rad,0),(-u/2+rad,v/2-rad,90),(-u/2+rad,-v/2+rad,180),(u/2-rad,-v/2+rad,270)):
        for j in range(steps):
            a=math.radians(first+90*j/(steps-1));points.append((cx+rad*math.cos(a),cy+rad*math.sin(a)))
    return points

def flat_top(c,z,thickness,width,depth,r,mat=WOOD):
    c.prism([(x,y,z) for x,y in soft_rectangle(width,depth,r)],(0,0,thickness),mat,.32,0)

def handle(c,x,y,z,side=1,width=17):
    end=y+side*2.1
    for xx in (x-width*.5,x+width*.5):
        c.rod((xx,y,z),(xx,end,z),.53,BRASS,14)
        c.rod((xx,y+.06*side,z),(xx,y+.26*side,z),1.03,BRASS,16)
    c.rod((x-width*.5,end,z),(x+width*.5,end,z),.62,BRASS,20)

def frame_xz(c,x,y,z,w,h,dirn=-1,stile=3.2):
    # A recessed, distinctly grained field and a mitred return around a larger structural frame.
    c.board((x,y,z),(w-2.5,1.3,h-2.5),SMOKED,.27,0)
    near=y+dirn*1.1
    for xx in (x-w/2+stile/2,x+w/2-stile/2):
        c.board((xx,near,z),(stile,2.1,h),WOOD,.28,2)
    for zz in (z-h/2+stile/2,z+h/2-stile/2):
        c.board((x,near,zz),(w-2*stile,2.1,stile),WOOD,.27,0)
    for xx in (x-w/2+stile+.3,x+w/2-stile-.3):
        c.board((xx,near+.16*dirn,z),(.62,1.1,h-2*stile),SMOKED,.19,2)
    for zz in (z-h/2+stile+.3,z+h/2-stile-.3):
        c.board((x,near+.16*dirn,zz),(w-2*stile-1.2,1.1,.63),SMOKED,.18,0)

def pierced_end(c,y,thick):
    # The outer crown and capsule-shaped carry hole share a manifold wall; the opening goes all the way through.
    cap=[(-42,60),(42,60),(42,74),(41.3,76.5),(39.7,77.7),(33,78.8),
         (27,80.9),(19,85.1),(12,90.2),(6.6,94.0),(3,95.4),(0,95.7),
         (-3,95.4),(-6.6,94.0),(-12,90.2),(-19,85.1),(-27,80.9),(-33,78.8),
         (-39.7,77.7),(-41.3,76.5),(-42,74)]
    cx,cz=0,82.4
    def ray(dx,dz):
        near=1e9
        for i,(x1,z1) in enumerate(cap):
            x2,z2=cap[(i+1)%len(cap)];ex,ez=x2-x1,z2-z1
            determinant=dx*ez-dz*ex
            if abs(determinant)<1e-8:continue
            t=((x1-cx)*ez-(z1-cz)*ex)/determinant
            u=((x1-cx)*dz-(z1-cz)*dx)/determinant
            if t>0 and -.0001<=u<=1.0001:near=min(near,t)
        return (cx+near*dx,cz+near*dz)
    angles=set(round(math.atan2(z-cz,x-cx),7) for x,z in cap)
    for i in range(60):angles.add(round(i*math.tau/60-math.pi,7))
    angles=sorted(angles)
    inside=[];outside=[]
    for a in angles:
        dx,dz=math.cos(a),math.sin(a)
        outer=ray(dx,dz)
        r=2.1;straight=6.8
        distance=r/max(1e-8,abs(dz))
        if distance*abs(dx)>straight:
            absolute=abs(dx)
            distance=straight*absolute+math.sqrt(max(0,r*r-straight*straight*(1-absolute*absolute)))
        inside.append((cx+distance*dx,cz+distance*dz));outside.append(outer)
    n=len(angles);pts=[]
    for yy in (y,y+thick):
        pts.extend((x,yy,z) for x,z in outside)
        pts.extend((x,yy,z) for x,z in inside)
    # Outline CCW viewed along -Y. Face winding here uses the UE right-handed numeric basis before export.
    faces=[]
    for k in range(n):
        j=(k+1)%n
        faces += [[k,j,n+j,n+k],[2*n+n+k,2*n+n+j,2*n+j,2*n+k],
                  [k,2*n+k,2*n+j,j],[n+k,n+j,3*n+j,3*n+k]]
    c.mesh(pts,faces,WOOD,.21,0)

def island(c):
    c.group="01  Recessed plinth and floor shoes"
    c.board((0,0,3.85),(68,146,7.7),SMOKED,.35,1)
    c.board((0,0,9.2),(82,158,3.0),WOOD,.48,1)
    c.group="02  Open lower record cubbies"
    c.board((0,0,35.9),(2.2,154,51),SMOKED,.15,1)
    for y in (-76.8,-39,0,39,76.8):
        c.board((0,y,36.1),(80.0,2.15,50.8),WOOD,.27,2)
    c.board((0,0,61.6),(83.6,159.4,3.2),WOOD,.37,1)
    for side in (-1,1):
        c.board((side*40.4,0,12.2),(2.35,156.5,3.4),WOOD,.4,1)
        c.board((side*40.95,0,59.4),(1.3,155.6,1.45),SMOKED,.22,1)
    c.group="03  Floating end panels and rail shoulders"
    for sign in (-1,1):
        yy=sign*77.15
        c.board((0,yy,35.9),(79.6,2.85,51.3),WOOD,.36,0)
        for xx in (-37.8,37.8):
            c.board((xx,sign*79.22,36),(3.7,1.5,47),WOOD,.27,2)
        for zz in (14.1,57.6):
            c.board((0,sign*79.22,zz),(72.1,1.5,3.4),WOOD,.24,0)
        c.board((0,sign*78.97,35.8),(71.6,1.45,39.6),SMOKED,.36,0)
        pierced_end(c,sign*78.85-1.15,2.30)
        for xx in (-34,34):
            for zz in (17.1,55.1,70.4):
                c.rod((xx,sign*79.4,zz),(xx,sign*79.96,zz),.45,SMOKED,12)
    c.group="04  Raked bins and rounded browsing rails"
    for sy in (-39,0,39):
        profile=[(-40.5,61.6),(40.5,61.6),(40.5,72.9),(37.8,74.3),(23,77.7),
                 (12,83.6),(4.6,90.6),(1.7,91.8),(-1.7,91.8),(-4.6,90.6),
                 (-12,83.6),(-23,77.7),(-37.8,74.3),(-40.5,72.9)]
        c.poly_y(profile,sy-1,2,WOOD,.35,0)
    c.board((0,0,77.8),(2.4,155.5,29.4),SMOKED,.32,1)
    for side in (-1,1):
        # Sloped solid front moulding, flat top grip and a small shadow groove underneath.
        contour=[(side*x,z) for x,z in ((39.1,61.5),(41.5,61.5),(41.5,72.3),(41.9,73.1),
                     (41.9,74),(41.4,74.6),(39.3,74.4),(38.5,73.9),(38.5,72.1))]
        c.poly_y(contour,-77.8,155.6,WOOD,.23,1)
        c.board((side*40.5,0,64.3),(.6,155.8,1.0),SMOKED,.10,1)
    c.group="05  Physical catalogue jackets in eight flip bins"
    bays=(-58.4,-19.4,19.4,58.4)
    catalogue=json.loads((base.parents[2]/"Scripts/Unreal/phase4c_music_content.json").read_text(encoding="utf8"))
    records=[[int(i[2:])-1 for i, row in catalogue.items() if row[2]==genre] for genre in ("Jazz","Electronic","Folk","Classical")]
    assert sorted(number for genre in records for number in genre)==list(range(12))
    for side in (1,-1):
        for bay,yy in enumerate(bays):
            count=(10,12,9,11)[bay]+(1 if side==-1 and bay%2==0 else 0)
            for j in reversed(range(count)):
                x=32.3-1.84*j+c.rng.uniform(-.15,.15)
                tilt=math.radians(13.1-.60*j+c.rng.uniform(-.65,.65))
                zbase=63.22+c.rng.uniform(.02,.20)
                up=V((-side*math.sin(tilt),0,math.cos(tilt)))
                normal=V((side*math.cos(tilt),0,math.sin(tilt)))
                u=V((0,-side,0))
                row=(bay+(1 if side<0 else 0))%4
                rid=records[row][(j+(side<0))%len(records[row])]
                center=V((side*x,yy+c.rng.uniform(-.25,.25),zbase))+up*15.72
                c.paper(center,u,up,normal,31.5,31.45,.48 if j%3 else .63,rectangle_uv(rid),rid+j)
    c.group="06  Printed category dividers and brass index frames"
    for side in (-1,1):
        for i,yy in enumerate(bays):
            # Stiff card stops at the rear of each compartment and a small independently raised tab.
            back=V((side*6.6,yy,79.1));u=V((0,-side,0));normal=V((side,0,0))
            lab=(i+(1 if side<0 else 0))%4
            c.paper(back,u,(0,0,1),normal,32.0,31.6,.7,edge_uv(7),8,.55)
            c.paper((side*6.6,yy,96.7),u,(0,0,1),normal,12.3,6.55,.8,tab_uv(lab),7,.70)
            normal=V((side,0,0));label_z=68.7;front=side*41.65
            c.board((front,yy,label_z),(.34,10.7,3.5),BRASS,.10,1)
            c.paper((front+side*.19,yy,label_z),u,(0,0,1),normal,9.45,2.62,.1,tab_uv(lab),7,.15)
    c.group="07  Stocked lower shelves, jackets with individual spines"
    for side in (-1,1):
        for i,yy in enumerate(bays):
            total=(15,19,11,17)[(i+(side<0))%4]
            home=yy-15.9
            for j in range(total):
                gap=c.rng.uniform(.65,1.04); center_y=home+j*.94
                front=39.2-c.rng.uniform(0,1)
                c.paper((side*(front-15.65),center_y,27.5+c.rng.uniform(-.22,.16)),
                        (side,0,0),(0,0,1),(0,1,0),31.3,31.6,gap,rectangle_uv((i+j)%12),j*3+i,.12)
    c.hulls=[((0,0,38),(82,158,76)),((0,0,83.5),(60,155,15))]

def counter(c):
    c.group="01  Recessed base and continuous structural carcass"
    c.board((0,0,4.15),(446,68,8.3),SMOKED,.38,0)
    c.board((0,0,10.0),(454.0,76.4,3.4),WOOD,.38,0)
    for x in (-224.2,-128,-61,61,145,224.2):
        c.board((x,0,48.0),(3.1,75.2,72.2),WOOD,.32,2)
    c.board((0,0,82.5),(455.4,77.4,4.3),SMOKED,.38,0)
    c.board((0,4,47.8),(449,2.5,70.4),SMOKED,.2,0)
    c.group="02  Solid lipped walnut working top"
    flat_top(c,84.65,2.45,460.3,82.1,1.65,SMOKED)
    flat_top(c,86.88,3.12,465,86,2.20,WOOD)
    # The narrow bead runs below the slab edge, outside the continuous turntable support plane.
    for s in (-1,1):
        c.board((0,s*40.7,86.45),(453.6,.95,.82),WOOD,.31,0)
    c.group="03  Public-side fitted door, shallow drawers and cable recess"
    y=-37.75
    frame_xz(c,-180.0,y,46.0,85.8,67.1)
    handle(c,-147.8,-40.0,66.5,-1,10.3)
    c.board((-131.8,-37.5,46.0),(8.35,3.5,68.2),WOOD,.29,2)
    for zz,hh in ((25.2,25.7),(52.6,27.4),(73.0,11.4)):
        c.board((-94.8,y,zz),(63.2,2.7,hh),WOOD,.56,0)
        handle(c,-94.8,-39.0,zz+min(3.3,hh*.15),-1,14)
    # The dark central recess sits well behind the face frame, with a genuine equipment shelf.
    c.board((0,-15.6,49.4),(115.4,39.8,2.6),WOOD,.33,0)
    for x in (-58.3,58.3):
        c.board((x,-19.8,49.4),(2.8,38,67.5),SMOKED,.27,2)
    c.board((0,-35.3,79.0),(116,4,4.4),WOOD,.33,0)
    c.board((0,-36.9,34.0),(115.4,3.0,4.0),SMOKED,.27,0)
    c.board((0,-35.9,22.6),(113.4,1.8,19.2),DARK,.17,0)
    for i in range(28):
        x=-54+i*4.0
        c.board((x,-37.3,22.7),(2.85,2.4,18.2),WOOD,.40,2)
    c.group="04  Tambour and fielded door with individual staves"
    c.board((103,-36.9,46.1),(80.0,1.8,66.0),SMOKED,.30,2)
    for j in range(23):
        x=66.2+j*3.36
        c.board((x,-38.5,46.0),(2.58,2.3,65.4),WOOD,.63,2)
    for zz in (13.1,78.6):
        c.board((103.2,-39.0,zz),(81.5,3,2.4),WOOD,.25,0)
    c.board((142.5,-38.65,46.0),(2.75,2.7,64.2),WOOD,.48,2)
    for zz in (40.6,51.6):
        c.rod((140,-39.4,zz),(140,-41.5,zz),.51,BRASS)
    c.rod((140,-41.5,40.6),(140,-41.5,51.6),.55,BRASS)
    frame_xz(c,186.0,y,46.0,76.2,67.0)
    handle(c,156.3,-40.0,65.5,-1,10.4)
    c.group="05  Open rack, sleeved records and connector panel"
    # The upper rack remains open for the shop's existing sound equipment. The rear panel has vent gaps.
    c.board((0,0,65.1),(111.8,.9,27.2),DARK,.10,0)
    for i in range(10):
        c.board((0,-1.1,53.9+i*2.44),(102.4,1.1,1.23),SMOKED,.2,0)
    # A few accessible working copies establish a service counter and leave the rack opening legible.
    for j in range(5):
        rid=(0,4,8,3,10)[j]
        c.paper((-35.0+j*.32,-16.6,51.1+.61*j),(1,0,0),(0,-1,0),(0,0,1),
                 31.4,31.4,.58,rectangle_uv(rid),j+4,.10)
    for xx in (-53,53):
        for zz in (55.2,74.8):
            c.rod((xx,-2.06,zz),(xx,-2.43,zz),.42,BRASS,12)
    c.group="06  Side frames and rear staff cupboards"
    for side in (-1,1):
        xx=side*226.3
        c.board((xx,0,47.4),(2.8,75.8,70.5),WOOD,.44,1)
        for yy in (-34.3,34.3):
            c.board((side*227.4,yy,46.2),(1.2,4.3,64),WOOD,.33,2)
        for zz in (16.8,75.7):
            c.board((side*227.4,0,zz),(1.2,64.4,4.35),WOOD,.33,1)
        c.board((side*226.75,0,46.4),(.9,64.5,54.7),SMOKED,.20,1)
    for xx,w in ((-168,106),(-56,110),(56,110),(168,106)):
        frame_xz(c,xx,37.2,46,w,65.8,1,3.3)
        handle(c,xx+(-1 if xx>0 else 1)*w*.29,39.0,65,1,11.8)
    c.hulls=[((0,0,42.3),(454.4,77,84.6)),((0,0,87.3),(465,86,5.4))]

def build(kind,run):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats=make_materials()
    c=Cabinet(kind,mats);run(c)
    parts=c.final_groups()
    scene=bpy.context.scene;scene.unit_settings.system="METRIC";scene.unit_settings.length_unit="METERS"
    scene["unit"]="metres";scene["design_dimensions_cm"]=[84,160,100] if run==island else [465,86,90]
    scene["ue_pivot"]="centre at floor, no rotation offset"
    paths=SOURCE
    paths.mkdir(exist_ok=True)
    for img in bpy.data.images:
        if img.filepath:
            img.filepath="//Textures/"+Path(img.filepath).name
    bpy.context.preferences.filepaths.save_version=0
    for obj in parts:obj.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]
    bpy.ops.wm.save_as_mainfile(filepath=str(paths/(kind+".blend")),compress=True)
    # Export evaluated boards as one native mesh. The source retains its editable joinery groups and modifiers.
    for o in parts:
        bpy.context.view_layer.objects.active=o
        for mod in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    obj=bpy.context.object;obj.name=kind;obj.data.name=kind
    # A bevel can inherit a line at a touching UV seam. Locally unwrap that face before creating FBX tangents.
    mesh=obj.data;mesh.calc_loop_triangles();uv=mesh.uv_layers.active.data
    repairs=set()
    for tri in mesh.loop_triangles:
        a,b,d=[uv[n].uv for n in tri.loops]
        if abs((b-a).cross(d-a))<1.e-10 and tri.area>1.e-12:
            repairs.add(tri.polygon_index)
    for pidx in repairs:
        p=mesh.polygons[pidx];n=p.normal
        axis=n.cross(V((0,0,1)) if abs(n.z)<.84 else V((0,1,0))).normalized()
        up=n.cross(axis);mid=sum((uv[j].uv.copy() for j in p.loop_indices),V((0,0)))/len(p.loop_indices)
        for j in p.loop_indices:
            delta=mesh.vertices[mesh.loops[j].vertex_index].co-p.center
            uv[j].uv=(mid.x+delta.dot(axis)*.95,mid.y+delta.dot(up)*.95)
    for i,(center,size) in enumerate(c.hulls):
        x,y,z=center
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x*.01,-y*.01,z*.01))
        hull=bpy.context.object;hull.name="UCX_"+kind+"_"+str(i).zfill(2)
        hull.dimensions=V(size)*.01
        bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    bpy.ops.object.select_all(action="SELECT")
    poly=sum(max(0,len(p.vertices)-2) for p in obj.data.polygons)
    bpy.ops.export_scene.fbx(filepath=str(paths/(kind+".fbx")),use_selection=True,
        object_types={"MESH"},use_mesh_modifiers=True,mesh_smooth_type="FACE",use_tspace=False,
        use_custom_props=False,apply_unit_scale=True,axis_forward="-Y",axis_up="Z",path_mode="STRIP",
        add_leaf_bones=False,bake_anim=False)
    return {"asset":kind,"triangles_evaluated":poly,"reprojected_bevel_faces":len(repairs),"groups":[k for k in c.parts],"collision_boxes_center_size_cm":c.hulls}
reports=[build("SM_8C_LPFlipIsland",island),build("SM_8C_ListeningCounter",counter)]
(base/"source-meshes.json").write_text(json.dumps(reports,indent=2),encoding="utf8")
print("PHASE8C_JOINERY_DONE",[(r["asset"],r["triangles_evaluated"]) for r in reports])
