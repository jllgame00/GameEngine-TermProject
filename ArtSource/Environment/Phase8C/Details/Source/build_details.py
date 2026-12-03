"""Original shop details. Modelling coordinates in centimetres, Z up, jackets face -Y."""
import bpy,bmesh,math,json,random
from math import sin,cos,pi
from mathutils import Vector,Matrix,Euler
from pathlib import Path

work=Path(__file__).resolve().parents[1]; root=next(parent for parent in work.parents if (parent/"RecordShop.uproject").is_file())
tiles=['walnut','oak','endgrain','brass','iron','ivory','linen','bristle','amber','steel','kraft','darkwood','stocklabel','rubber','teal','carelabel']
ident=Matrix.Identity(4);zaxis=Vector((0,0,1));rng=random.Random(1907)
bpy.ops.wm.read_factory_settings(use_empty=True)


def transform(center=(0,0,0),r=(0,0,0)):
    return Matrix.Translation(Vector(center)) @ Euler(tuple(math.radians(a) for a in r)).to_matrix().to_4x4()


def atlas(tile,x,y):
    if tile=='CoverArtwork':return (x,y)
    if isinstance(tile,int):index=tile;pad=8/512
    else:index=tiles.index(tile);pad=8/256
    return ((index%4+pad+(1-2*pad)*x)/4,1-(index//4+1-pad-(1-2*pad)*y)/4)


def material(name,filename):
    m=bpy.data.materials.new(name);m.use_nodes=True;tree=m.node_tree; bs=tree.nodes.get('Principled BSDF')
    def texture(path,linear=False):
        im=bpy.data.images.load(str(path),check_existing=True); t=tree.nodes.new('ShaderNodeTexImage');t.image=im
        if linear:im.colorspace_settings.name='Non-Color'
        return t
    t=texture(filename);tree.links.new(t.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.81
    if name=='DetailSurfaces':
        packed=texture(work/'Textures/T_DetailSurfaces_ORM.png',True);sep=tree.nodes.new('ShaderNodeSeparateColor');tree.links.new(packed.outputs['Color'],sep.inputs['Color'])
        tree.links.new(sep.outputs['Green'],bs.inputs['Roughness']);tree.links.new(sep.outputs['Blue'],bs.inputs['Metallic'])
    return m


mats={'DetailSurfaces':material('DetailSurfaces',work/'Textures/T_DetailSurfaces_Base.png'),
      'CoverArtwork':material('CoverArtwork',root/'ArtSource/Records/Covers/T_RS005_Cover.png'),
      'StockSleeves':material('StockSleeves',work/'Textures/T_StockSleeves.png')}


class Model:
    def __init__(self,name):
        self.name=name;self.p=[];self.f=[];self.uv=[];self.sh=[];self.mi=[];self.slots=[];self.groups=0
    def part(self,coords,faces,tile,mat=ident,uv=None,smooth=False,axis=None):
        pts=[Vector(p) for p in coords];base=len(self.p);self.p.extend(mat@p for p in pts)
        key='CoverArtwork' if tile=='CoverArtwork' else 'StockSleeves' if isinstance(tile,int) else 'DetailSurfaces'
        if key not in self.slots:self.slots.append(key)
        slot=self.slots.index(key);ranges=[(min(p[k] for p in pts),max(p[k] for p in pts)) for k in range(3)]
        spans=[max(1e-4,b-a) for a,b in ranges];self.groups+=1
        ou=rng.uniform(.02,.17);ov=rng.uniform(.02,.16);du=rng.uniform(.68,.81);dv=rng.uniform(.72,.82)
        for i,face in enumerate(faces):
            face=list(face);self.f.append([base+j for j in face]);self.sh.append(smooth if isinstance(smooth,bool) else smooth[i]);self.mi.append(slot)
            if uv is None:
                a,b,c=(pts[j] for j in face[:3]);normal=(b-a).cross(c-a);exclude=max(range(3),key=lambda h:abs(normal[h]));axes=[h for h in range(3) if h!=exclude];axes.sort(key=lambda h:spans[h],reverse=True)
                if axis in axes:axes.remove(axis);axes.insert(0,axis)
                x,y=axes;face_uv=[(ou+du*(pts[j][x]-ranges[x][0])/spans[x],ov+dv*(pts[j][y]-ranges[y][0])/spans[y]) for j in face]
            else:face_uv=uv[i]
            self.uv.append([atlas(tile,x,y) for x,y in face_uv])
    def block(self,center,size,tile,bevel=.16,placement=ident,rot=(0,0,0)):
        bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
        for v in bm.verts:
            for k in range(3):v.co[k]*=size[k]
        if bevel:
            bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(bevel,min(size)*.32),segments=2,affect='EDGES')
        bm.verts.index_update();v=list(bm.verts);f=list(bm.faces);self.part([a.co.copy() for a in v],[[a.index for a in face.verts] for face in f],tile,placement@transform(center,rot));bm.free()
    def lathe(self,profile,tile,placement=ident,n=32,vertical=False,project=False):
        pts=[];faces=[];uv=[];sm=[];last=[];prev=0.;lo=min(a for a,r in profile);hi=max(a for a,r in profile);max_radius=max(r for _,r in profile)
        for z,r in profile:
            if r<.00001:
                ring=[len(pts)];pts.append((0,0,z))
            else:
                ring=[]
                for i in range(n):
                    q=2*pi*i/n;ring.append(len(pts));pts.append((r*cos(q),r*sin(q),z))
            if last:
                for i in range(n):
                    j=(i+1)%n;u1=i/n;u2=(i+1)/n
                    data=[(last[0] if len(last)==1 else last[i],u1,prev),(last[0] if len(last)==1 else last[j],u2,prev),(ring[0] if len(ring)==1 else ring[j],u2,z),(ring[0] if len(ring)==1 else ring[i],u1,z)];pairs=[]
                    for idx,x,y in data:
                        if any(a==idx for a,_,_ in pairs):continue
                        pairs.append((idx,x,y))
                    if len(pairs)<3:continue
                    faces.append([a for a,_,_ in pairs]);sm.append(len(last)>1 and len(ring)>1)
                    if abs(z-prev)<1e-6:
                        uv.append([(.5+.46*pts[a][0]/max_radius,.5+.46*pts[a][1]/max_radius) for a,_,_ in pairs])
                    else:
                        uv.append([(max(.001,min(.999,(y-lo)/max(.001,hi-lo))),x) if vertical else (x,max(.001,min(.999,(y-lo)/max(.001,hi-lo)))) for _,x,y in pairs])
            prev=z;last=ring
        self.part(pts,faces,tile,placement,None if project else uv,sm)
    def spindle(self,start,end,profile,tile,n=22):
        a,b=Vector(start),Vector(end);d=b-a; self.lathe([(f*d.length,r) for f,r in profile],tile,Matrix.Translation(a)@zaxis.rotation_difference(d.normalized()).to_matrix().to_4x4(),n,True)
    def tube(self,path,rad,tile,n=9):
        path=[Vector(p) for p in path];pts=[];faces=[];uv=[];last_u=None;closed=(path[0]-path[-1]).length<1e-5
        if closed:path=path[:-1]
        for i,p in enumerate(path):
            prev=(i-1)%len(path) if closed else max(i-1,0);nxt=(i+1)%len(path) if closed else min(i+1,len(path)-1)
            norm=(path[nxt]-path[prev]).normalized();u=norm.cross(zaxis) if last_u is None else last_u-norm*last_u.dot(norm)
            if u.length<.005:u=norm.cross(Vector((1,0,0)))
            u.normalize();v=norm.cross(u);last_u=u;r=rad[i] if isinstance(rad,list) else rad
            for j in range(n):pts.append(p+r*(u*cos(2*pi*j/n)+v*sin(2*pi*j/n)))
        spans=len(path) if closed else len(path)-1
        for i in range(spans):
            nxt=(i+1)%len(path)
            for j in range(n):
                h=(j+1)%n;faces.append((i*n+j,i*n+h,nxt*n+h,nxt*n+j));uv.append([(i/spans,j/n),(i/spans,(j+1)/n),((i+1)/spans,(j+1)/n),((i+1)/spans,j/n)])
        smooth=[True]*len(faces)
        if not closed:
            faces.extend([list(reversed(range(n))),list(range((len(path)-1)*n,len(path)*n))]);cap=[(.5+.45*cos(2*pi*j/n),.5+.45*sin(2*pi*j/n)) for j in range(n)];uv.extend((list(reversed(cap)),cap));smooth.extend([False,False])
        self.part(pts,faces,tile,uv=uv,smooth=smooth)
    def face(self,points,tile,placement=ident):self.part(points,[(0,1,2,3)],tile,placement,[[(0,0),(1,0),(1,1),(0,1)]])
    def finish(self,ground=False):
        if ground:
            low=min(v.z for v in self.p)
            for v in self.p:v.z-=low
        me=bpy.data.meshes.new(self.name);me.from_pydata([v*.01 for v in self.p],[],self.f);me.update();obj=bpy.data.objects.new(self.name,me);bpy.context.scene.collection.objects.link(obj)
        for key in self.slots:me.materials.append(mats[key])
        layer=me.uv_layers.new(name='DetailUV')
        for p,uv,s,midx in zip(me.polygons,self.uv,self.sh,self.mi):
            p.use_smooth=s;p.material_index=midx
            for idx,tex in zip(p.loop_indices,uv):layer.data[idx].uv=tex
        assert not me.validate(clean_customdata=False),self.name
        me.calc_loop_triangles();lo=[min(p[k] for p in self.p) for k in range(3)];hi=[max(p[k] for p in self.p) for k in range(3)]
        summary[self.name]={'bounds_blender_cm':[lo,hi],'triangles':len(me.loop_triangles),'parts':self.groups,'slots':self.slots};return obj


def frame():
    m=Model('SM_JacketFrame')
    m.block((0,-.34,0),(40.4,.66,40.4),'darkwood',.09)
    def rail(profile,tile):
        corners=[(-1,-1),(1,-1),(1,1),(-1,1)]
        for i,a in enumerate(corners):
            b=corners[(i+1)%4];pts=[];faces=[];uv=[]
            for h,y in profile:pts.extend(((a[0]*h,y,a[1]*h),(b[0]*h,y,b[1]*h)))
            for j in range(len(profile)):
                k=(j+1)%len(profile);faces.append((2*j,2*j+1,2*k+1,2*k));uv.append([(.02,j/len(profile)),(.97,j/len(profile)),(.97,(j+1)/len(profile)),(.02,(j+1)/len(profile))])
            m.part(pts,faces,tile,uv=uv)
    rail([(20.8,0),(20.8,-1.75),(20.63,-2.12),(20.38,-2.32),(20.1,-2.36),(19.98,-2.28),(19.8,-2.12),(19.62,-2.05),(19.43,-2.10),(19.31,-1.96),(19.30,-1.52),(19.30,0)],'walnut')
    rail([(19.65,-2.06),(19.63,-2.115),(19.59,-2.125),(19.56,-2.08)],'brass')
    rail([(19.35,-1.84),(15.78,-1.84),(15.65,-1.68),(15.65,-1.55),(19.35,-1.56)],'ivory')
    m.face([(-15.74,-1.625,-15.74),(15.74,-1.625,-15.74),(15.74,-1.625,15.74),(-15.74,-1.625,15.74)],'CoverArtwork')
    return m.finish()


def rectloop(a,b,r,n=6):
    return [(sx*(a-r)+r*cos(pi/2*(k+j/n)),sy*(b-r)+r*sin(pi/2*(k+j/n))) for k,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for j in range(n+1)]


def handle_board(m,x):
    out=rectloop(18.75,3.86,.8);inner=rectloop(5.5,1.27,1.15);rows=[(out,-.83),(out,.83),(inner,.83),(inner,-.83)];pts=[];faces=[]
    for loop,dx in rows:pts.extend((x+dx,y,22.0+z) for y,z in loop)
    n=len(out)
    for k in range(4):
        for i in range(n):j=(i+1)%n;l=(k+1)%4;faces.append((k*n+i,k*n+j,l*n+j,l*n+i))
    m.part(pts,faces,'oak',axis=1)


def crate():
    m=Model('SM_RecordStockCrate')
    for x in (-12,0,12):m.block((x,0,.8),(11.7,37.2,1.6),'oak',.18)
    for x in (-18.5,18.5):
        for y in (-17.7,17.7):m.block((x,y,12.65),(2.1,2.1,24.8),'darkwood',.2)
        for z in (3.55,9.0,14.4):m.block((x,0,z),(1.55,37.5,4.6),'oak',.23)
        handle_board(m,x)
    for y,rows in ((-18.55,(3.7,9.35)),(18.55,(3.7,9.35,15.0,20.7))):
        for j,z in enumerate(rows):
            m.block((0,y,z),(38.8,1.6,5.15),'oak',.19)
            for x in (-18.2,18.2):
                for dz in (-1.29,1.29):
                    m.block((x,y+(-.81 if y<0 else .81),z+dz),(1.8,.12,1.07),'endgrain',.045)
    # Jackets rest independently in the crate; taller dividers bracket the two batches.
    for i in range(12):
        x=.48*sin(1.7*i);y=-13.5+i*2.18;angle=-1.5-7.5*i/11+2.2*sin(1.05*i)
        t=transform((x,y,1.78),(angle,0,1.7*sin(1.91*i)))
        h=31.6+.21*sin(i);w=31.55+.17*cos(i)
        m.block((0,0,h/2),(w,.34,h),'kraft' if i%3 else 'ivory',.08,t)
        m.face([(-w/2+.045,-.18,.04),(w/2-.045,-.18,.04),(w/2-.045,-.18,h-.04),(-w/2+.045,-.18,h-.04)],i,t)
        if i in (3,8):
            t=transform((-.25,y+1.25,1.73),(angle-1.2,0,0));m.block((0,0,16.1),(31.85,.22,32.2),'kraft',.08,t);m.block(((-1 if i==3 else 1)*9.8,0,32.3),(6.55,.24,1.58),'teal' if i==3 else 'ivory',.10,t)
    # Paper inventory slip in a folded black-brass frame on the low front rail.
    m.block((-6.45,-19.49,9.33),(8.05,.28,4.27),'iron',.23)
    m.face([(-10.20,-19.66,7.48),(-2.70,-19.66,7.48),(-2.70,-19.66,11.18),(-10.2,-19.66,11.18)],'stocklabel')
    for x in (-10.55,-2.35):m.spindle((x,-19.50,9.32),(x,-19.75,9.32),[(0,0),(0,.28),(.72,.28),(1,.20),(1,0)],'brass',12)
    return m.finish(True)


def stool():
    m=Model('SM_ListeningStool')
    m.lathe([(60.0,0),(60.0,15.0),(60.15,18),(60.55,19.55),(61.1,20.25),(62.0,20.45),(63.4,20.35),(64.02,19.94),(64.36,19.25),(64.46,17.85),(64.12,15.1),(63.76,11.8),(63.59,8.1),(63.57,0)],'walnut',n=64,project=True)
    m.lathe([(59.58,13.9),(59.58,15.7),(59.81,16.12),(60.47,16.2),(60.65,15.8),(60.65,13.9),(59.58,13.9)],'darkwood',n=56)
    for k in range(4):
        a=pi/4+k*pi/2;bottom=Vector((20.2*cos(a),20.2*sin(a),0));top=Vector((12.2*cos(a),12.2*sin(a),60.9))
        m.spindle(bottom,top,[(0,0),(0,1.11),(.025,1.22),(.18,1.45),(.32,1.54),(.36,1.64),(.58,1.49),(.68,1.28),(.75,1.51),(.91,1.84),(.936,1.93),(.953,1.66),(.97,1.67),(1,1.57),(1,0)],'oak',26)
        m.spindle(bottom,top,[(0,0),(0,1.19),(.007,1.26),(.039,1.29),(.044,1.24),(.044,0)],'brass',25)
        q1=(10.1*cos(a),10.1*sin(a),60.0);q2=(10.1*cos(a+pi/2),10.1*sin(a+pi/2),60.0)
        m.spindle(q1,q2,[(0,0),(0,1.45),(1,1.45),(1,0)],'darkwood',12)
    r=17.3;path=[(r*cos(2*pi*i/72),r*sin(2*pi*i/72),22.15) for i in range(73)];m.tube(path,1.02,'darkwood',12)
    return m.finish(True)


def tray():
    m=Model('SM_RecordCareTray');outline=rectloop(16.75,8.35,1.45,8);profiles=[(1,0),(.995,.39),(.998,1.18),(1,1.84),(.99,2.02),(.968,2.02),(.951,1.78),(.936,.82)];pts=[];faces=[]
    for s,z in profiles:pts.extend((x*s,y*s,z) for x,y in outline)
    n=len(outline)
    for k in range(len(profiles)-1):
        for i in range(n):j=(i+1)%n;faces.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i))
    faces.extend((list(reversed(range(n))),list(range(n*(len(profiles)-1),n*len(profiles)))));m.part(pts,faces,'walnut',axis=0)
    # Folded cotton cloth has draped, stitched edges and a small lifted return corner.
    for layer in range(3):
        nx,ny=18,12;pts=[];faces=[];uv=[]
        for j in range(ny+1):
            for i in range(nx+1):
                a=i/nx;b=j/ny;x=-5.2+(a-.5)*(13.4-layer*.13)+.23*sin(8.2*b+layer*.7);y=.5+(b-.5)*(9.1-layer*.12)+.19*sin(6.4*a+layer*.6)
                z=1.00+layer*.29+.18*sin(2.4*pi*b+.7*a)**2+.15*sin(2.25*pi*a+1.5*b)**2+.60*a**6*(1-b)**4*(layer==2)
                pts.append((x,y,z))
        for j in range(ny):
            for i in range(nx):
                p=j*(nx+1)+i;faces.append((p,p+1,p+nx+2,p+nx+1));uv.append([(i/nx,j/ny),((i+1)/nx,j/ny),((i+1)/nx,(j+1)/ny),(i/nx,(j+1)/ny)])
        m.part(pts,faces,'linen',uv=uv,smooth=True)
        for start,ids in ((0,list(range(nx+1))), (nx,[j*(nx+1)+nx for j in range(ny+1)])):
            m.tube([pts[i] for i in ids],.063,'linen',6)
    # Amber cleaner with a rolled bottle shoulder, cap ridges and paper front label.
    bottle=transform((11.15,3.25,.83));m.lathe([(0,0),(0,1.72),(.17,1.99),(.41,2.15),(5.60,2.15),(6.22,2.08),(6.67,1.86),(7.11,1.35),(7.56,.95),(7.96,.93),(8.03,0)],'amber',bottle,n=40)
    m.lathe([(7.50,0),(7.50,1.01),(7.67,1.15),(9.32,1.15),(9.51,1.05),(9.51,0)],'rubber',bottle,n=36)
    for j in range(20):
        q=2*pi*j/20;r=1.154;m.spindle((11.15+r*cos(q),3.25+r*sin(q),8.66),(11.15+r*cos(q),3.25+r*sin(q),10.05),[(0,0),(.04,.065),(.96,.065),(1,0)],'iron',5)
    pts=[];faces=[];uv=[]
    for j in range(2):
        for i in range(17):q=-pi/2+2.35*(i/16-.5);pts.append((2.168*cos(q),2.168*sin(q),1.53+j*3.74))
    for i in range(16):faces.append((i,i+1,i+18,i+17));uv.append([(i/16,0),((i+1)/16,0),((i+1)/16,1),(i/16,1)])
    m.part(pts,faces,'carelabel',bottle,uv)
    # Carbon brush resting across folded cloth, with a rounded timber back and a dense profiled nap.
    t=transform((-2.45,-2.88,1.86),(0,-3.0,9));m.block((0,0,1.28),(13.80,3.0,1.35),'darkwood',.52,t)
    m.block((0,0,.40),(13.15,2.59,.53),'steel',.22,t);m.block((0,0,.05),(12.75,2.22,.54),'bristle',.17,t)
    for i in range(37):
        x=-6.18+i*.342;p0=t@Vector((x,-1.09+.04*cos(i),.20));p1=t@Vector((x+.05,-1.13,.0-.27-.08*(sin(i*2.7)**2)));m.spindle(p0,p1,[(0,0),(0,.095),(1,.06),(1,0)],'bristle',6)
    # Thin stylus brush lying next to the tray's forward lip.
    a=(-9.6,-5.74,1.49);b=(3.8,-5.24,1.49);m.spindle(a,b,[(0,0),(.01,.30),(.06,.42),(.74,.34),(1,.24),(1,0)],'oak',14)
    m.spindle(b,(5.45,-5.18,1.49),[(0,0),(0,.28),(.25,.31),(.95,.28),(1,0)],'brass',14);m.spindle((5.43,-5.18,1.49),(6.56,-5.16,1.49),[(0,0),(0,.24),(.65,.33),(1,.04),(1,0)],'bristle',14)
    return m.finish(True)


summary={};objects=[frame(),crate(),tray(),stool()]
for obj in objects:
    bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
    bpy.ops.export_scene.fbx(filepath=str(work/'FBX'/(obj.name+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=False,path_mode='STRIP')
for image in bpy.data.images:
    if image.filepath:image.pack()
bpy.ops.wm.save_as_mainfile(filepath=str(work/'Source/RecordShopDetails.blend'))
(work/'model-source.json').write_text(json.dumps(summary,indent=2),encoding='utf8');print('GEOMETRY',summary)
