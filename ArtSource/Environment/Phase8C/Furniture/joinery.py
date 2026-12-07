"""Closed cabinet boards, catalogue stock and coordinate-aware UVs; input units are centimetres."""
from collections import defaultdict
from pathlib import Path
import math
import random

import bpy
from mathutils import Vector

BASE = Path(__file__).resolve().parent
SOURCE = BASE / "Sources"
MATERIALS = ["Walnut", "SmokedWalnut", "Bronze", "Graphite", "Catalogue"]
WOOD, SMOKED, BRASS, DARK, PRINT = range(5)
V = Vector

def rgb(hexcode):
    c = [int(hexcode[i:i+2], 16)/255 for i in (0,2,4)]
    return tuple((v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4) for v in c)+(1,)

def make_materials():
    mats=[]
    def image_node(tree,filename,color):
        image=bpy.data.images.load(str(SOURCE/"Textures"/(filename+".png")),check_existing=True)
        if not color:image.colorspace_settings.name="Non-Color"
        node=tree.nodes.new("ShaderNodeTexImage");node.image=image
        return node
    for index,name in enumerate(MATERIALS):
        mat = bpy.data.materials.new("M_8C_"+name)
        mat.diffuse_color = [rgb("835838"),rgb("68412A"),rgb("AD8950"),rgb("464641"),rgb("CCB58D")][index]
        mat.use_nodes=True
        tree=mat.node_tree; shader=tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value=mat.diffuse_color
        shader.inputs["Roughness"].default_value=[.43,.52,.38,.6,.79][index]
        if index in (WOOD,SMOKED):
            base=image_node(tree,"T_8C_Walnut",True)
            if index==SMOKED:
                dim=tree.nodes.new("ShaderNodeMixRGB");dim.blend_type="MULTIPLY"
                dim.inputs[0].default_value=1;dim.inputs[2].default_value=(.64,.59,.56,1)
                tree.links.new(base.outputs["Color"],dim.inputs[1]);base=dim
            tree.links.new(base.outputs["Color"],shader.inputs["Base Color"])
            rough=image_node(tree,"T_8C_Walnut_R",False)
            tree.links.new(rough.outputs["Color"],shader.inputs["Roughness"])
            normal=image_node(tree,"T_8C_Walnut_N",False)
            normals=tree.nodes.new("ShaderNodeNormalMap");normals.inputs["Strength"].default_value=.55
            tree.links.new(normal.outputs["Color"],normals.inputs["Color"]);tree.links.new(normals.outputs["Normal"],shader.inputs["Normal"])
        elif index==BRASS:
            shader.inputs["Metallic"].default_value=.77
        elif index==PRINT:
            art=image_node(tree,"T_8C_CataloguePrint",True)
            tree.links.new(art.outputs["Color"],shader.inputs["Base Color"])
        mats.append(mat)
    return mats

def normal_of(points):
    n=V((0,0,0))
    for i,v in enumerate(points):
        n += v.cross(points[(i+1)%len(points)])
    return n.normalized()

def rectangle_uv(id_number):
    i=id_number%12
    return (i%4*512+7,i//4*512+7,i%4*512+505,i//4*512+505)

def edge_uv(i):
    i%=16;x=i%4*512;y=1536+244+i//4*65
    return (x+2,y+2,x+510,y+60)

def tab_uv(i):
    x=i%4*512; return (x+12,1536+12,x+500,1536+200)

def atlas(u,v,rect):
    x0,y0,x1,y1=rect
    return ((x0+(x1-x0)*u)/2048,1-(y1-(y1-y0)*v)/2048)

class Assembly:
    def __init__(self):
        self.xyz=[];self.faces=[];self.uv=[];self.material=[];self.smooth=[];self.bevel={}

class Cabinet:
    def __init__(self,name,mats):
        self.name=name;self.mats=mats;self.parts=defaultdict(Assembly);self.group="Cabinet";self.rng=random.Random(827)
        self.hulls=[]
    def mesh(self,points,faces,mat=WOOD,bevel=.18,grain=None,face_map=None,mark=None,smooth_from=None):
        # The authoring frame uses UE axes. Blender is right-handed, so flip Y and winding together.
        a=self.parts[self.group];pts=[V(p) for p in points];start=len(a.xyz);a.xyz.extend([(p.x*.01,-p.y*.01,p.z*.01) for p in pts])
        low=[min(p[k] for p in pts) for k in range(3)]
        high=[max(p[k] for p in pts) for k in range(3)]
        dims=[high[k]-low[k] for k in range(3)]
        choose=grain if grain is not None else max(range(3),key=lambda k:dims[k])
        jitter=self.rng.random()*.30; yoffset=self.rng.random()*.36
        for i,face in enumerate(faces):
            pts_face=[pts[j] for j in face]
            n=normal_of(pts_face)
            main=max(range(3),key=lambda k:abs(n[k]))
            flat=[k for k in range(3) if k!=main]
            along=choose if choose in flat else max(flat,key=lambda k:dims[k])
            across=next(k for k in flat if k!=along)
            ywidth=min(.87,max(.025,dims[across]*.014))
            xwidth=min(.96-jitter,max(.055,dims[along]*.0084))
            crop=face_map[i] if face_map and i in face_map else None
            if crop:
                mi,uvfn=crop
            else:
                mi=mat
                def uvfn(p):
                    u=(p[along]-low[along])/max(.001,dims[along]);v=(p[across]-low[across])/max(.001,dims[across])
                    return (jitter+xwidth*u,yoffset*(1-ywidth)+ywidth*v)
            winding=list(reversed(face))
            a.faces.append([j+start for j in winding]);a.material.append(mi);a.smooth.append(smooth_from is not None and i>=smooth_from)
            a.uv.append([uvfn(pts[j]) for j in winding])
            if bevel:
                for e,j in enumerate(face):
                    key=tuple(sorted((j+start,face[(e+1)%len(face)]+start)))
                    if mark is None or tuple(sorted((j,face[(e+1)%len(face)]))) in mark:
                        a.bevel[key]=min(1,bevel/.85)
    def prism(self,outline,thickness,mat=WOOD,bevel=.22,grain=None,map_front=None,map_all=None):
        base=[V(p) for p in outline];delta=V(thickness)
        if normal_of(base).dot(delta)<0:base.reverse()
        n=len(base);points=base+[p+delta for p in base]
        faces=[list(reversed(range(n))),list(range(n,2*n))]
        faces.extend([[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)])
        mapping={i:map_all for i in range(len(faces))} if map_all else {}
        if map_front:mapping[1]=map_front
        self.mesh(points,faces,mat,bevel,grain,mapping)
    def board(self,c,d,mat=WOOD,b=.23,g=None):
        x,y,z=c;w,t,h=(dim/2 for dim in d)
        self.prism([(x-w,y-t,z-h),(x+w,y-t,z-h),(x+w,y+t,z-h),(x-w,y+t,z-h)],(0,0,2*h),mat,b,g)
    def poly_y(self,profile,y,e,mat=WOOD,b=.19,g=None):
        self.prism([(x,y,z) for x,z in profile],(0,e,0),mat,b,g)
    def poly_x(self,profile,x,e,mat=WOOD,b=.19,g=None):
        self.prism([(x,y,z) for y,z in profile],(e,0,0),mat,b,g)
    def rod(self,a,b,r,mat,steps=16,edge=.04):
        origin=V(a);delta=V(b)-origin;axis=delta.normalized()
        h=axis.cross(V((0,0,1)) if abs(axis.z)<.8 else V((0,1,0))).normalized()
        up=axis.cross(h)
        # A turned metal pull needs a soft rim only. The longitudinal sides share normals.
        fillet=min(edge,r*.23,delta.length*.20)
        rings=((0,r-fillet),(fillet,r),(delta.length-fillet,r),(delta.length,r-fillet))
        pts=[origin+axis*t+radius*(h*math.cos(i*math.tau/steps)+up*math.sin(i*math.tau/steps)) for t,radius in rings for i in range(steps)]
        faces=[list(reversed(range(steps))),list(range(3*steps,4*steps))]
        for k in range(3):
            for i in range(steps):
                j=(i+1)%steps;faces.append([k*steps+i,k*steps+j,(k+1)*steps+j,(k+1)*steps+i])
        self.mesh(pts,faces,mat,0,smooth_from=2)
    def paper(self,center,u_axis,up_axis,out_axis,width,height,depth,face_rect,strip=0,r=.16):
        # Full square art on a separate face and print along paper edges, with a small die-cut corner radius.
        O=V(center);U=V(u_axis);W=V(up_axis);N=V(out_axis)
        w=width/2;h=height/2;r=min(r,w*.75,h*.75)
        boundary=[]
        for cu,cv,first in ((w-r,h-r,0),(-w+r,h-r,90),(-w+r,-h+r,180),(w-r,-h+r,270)):
            for j in range(4):
                rad=math.radians(first+90*j/3)
                boundary.append(O+U*(cu+r*math.cos(rad))+W*(cv+r*math.sin(rad))-N*depth*.5)
        def front(p):return atlas(.5+(p-O).dot(U)/width,.5+(p-O).dot(W)/height,face_rect)
        if normal_of(boundary).dot(N)<0:boundary.reverse()
        size=len(boundary);pts=boundary+[p+N*depth for p in boundary]
        faces=[list(reversed(range(size))),list(range(size,2*size))]
        rect=edge_uv(strip)
        back_rect=(rect[0]+405,rect[1]+12,rect[0]+465,rect[1]+45)
        def back(p):return atlas(.5+(p-O).dot(U)/width,.5+(p-O).dot(W)/height,back_rect)
        mappings={0:(PRINT,back),1:(PRINT,front)}
        for i,pt in enumerate(boundary):
            j=(i+1)%size;edge=boundary[j]-pt
            faces.append([i,j,j+size,i+size])
            def side(p,start=pt,direction=edge):
                u=(p-start).dot(direction)/direction.length_squared
                v=(p-O).dot(N)/depth+.5
                return atlas(max(0,min(1,u)),max(0,min(1,v)),rect)
            mappings[2+i]=(PRINT,side)
        self.mesh(pts,faces,PRINT,0,face_map=mappings)
    def final_groups(self):
        output=[]
        for name,a in self.parts.items():
            if not a.faces:continue
            mesh=bpy.data.meshes.new(name);mesh.from_pydata(a.xyz,[],a.faces);mesh.update()
            for m in self.mats:mesh.materials.append(m)
            layer=mesh.uv_layers.new(name="Surface")
            for p,uv,slot,smooth in zip(mesh.polygons,a.uv,a.material,a.smooth):
                p.material_index=slot
                p.use_smooth=smooth
                for j,xy in zip(p.loop_indices,uv):layer.data[j].uv=xy
            edges=mesh.attributes.new("bevel_weight_edge","FLOAT","EDGE")
            # No groove along coplanar strips or smooth profile subdivisions.
            adjacent=defaultdict(list)
            for p in mesh.polygons:
                for key in p.edge_keys:adjacent[tuple(sorted(key))].append(p.normal.copy())
            for e in mesh.edges:
                key=tuple(sorted(e.vertices));normals=adjacent[key]
                if len(normals)==2 and normals[0].dot(normals[1])<.95:
                    edges.data[e.index].value=a.bevel.get(key,0)
            obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
            if a.bevel:
                mod=obj.modifiers.new("Mill and sand the edges","BEVEL")
                mod.limit_method="WEIGHT";mod.width=.0085;mod.segments=3;mod.harden_normals=True;mod.loop_slide=False
            output.append(obj)
        return output
