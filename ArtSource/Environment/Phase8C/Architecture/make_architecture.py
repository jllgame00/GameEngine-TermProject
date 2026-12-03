"""Original shop interior geometry. Run with Blender --background --python this file."""
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector

EXPORT = Path(__file__).resolve().parent / "Export"
EXPORT.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system = "METRIC"

def material(name, color):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    return mat

wood = [material(f"FloorWalnut_{i}", (.23, .135, .085)) for i in range(5)]
walnut = material("ShopWalnut", (.14, .073, .039))
plaster = material("CeilingPlaster", (.55, .48, .40))
bronze = material("LampBrass", (.30, .19, .075))
dark = material("LampCharcoal", (.034, .027, .021))
opal = material("LampOpal", (.82, .73, .57))


def bevel(obj, width, segments):
    mod = obj.modifiers.new("Rounded milled edges", "BEVEL")
    mod.width, mod.segments = width, segments
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def box(name, at, size, mat, radius=.005):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if radius:
        bevel(obj,radius,2)
    return obj


def combine(objects, name):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    obj = objects[0]
    obj.name = name
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
    return obj


def plank_rows():
    rng = random.Random(191803)
    planks = []
    columns, width = 56, 9 / 56
    for j in range(columns):
        x = -4.5 + (j + .5) * width
        start = -6.16
        first = True
        while start < 6.0:
            length = min(6.0 - start, rng.uniform(.41,1.68) if first else rng.uniform(1.08,2.47))
            if 6.0 - start - length < .29: length = 6.0-start
            first = False
            center_y = start + length / 2
            board = box("Staggered solid board", (x, center_y, .001), (width-.0018, length-.0019, .012), rng.choice(wood), .0017)
            shift_u,shift_v=rng.random(),rng.random()
            uv = board.data.uv_layers.active.data
            for face in board.data.polygons:
                for idx in face.loop_indices:
                    vert = board.data.vertices[board.data.loops[idx].vertex_index].co
                    # U follows the long axis and every board samples a different part of the veneer.
                    uv[idx].uv = (vert.y/2.05 + shift_u, vert.x/.43 + shift_v)
            planks.append(board)
            start += length
    assert len(planks) > 370
    result = combine(planks,"SM_Phase8C_StaggeredWalnutFloor")
    assert len(result.data.uv_layers) == 1
    return result


def ceiling_trim():
    parts=[]
    # Matte plaster panels sit inside stepped timber coffers. Sawn beam and bead have distinct profiles.
    for y in (-2.5, .15, 2.7):
        parts.append(box("Cross beam", (0,y,-.040), (9.0,.205,.153), walnut,.013))
        parts.append(box("Beaded trim left", (0,y-.105,-.072), (9.0,.029,.048), walnut, .008))
        parts.append(box("Beaded trim right", (0,y+.105,-.072), (9.0,.029,.048), walnut,.008))
    for x in (-4.34,4.34):
        parts.append(box("Perimeter crown", (x,0,-.051),(.24,12.15,.113),walnut,.017))
        parts.append(box("Crown plaster fascia", (x,0,.005),(.30,12.15,.038),plaster,.009))
    for y in (-6.01,5.91):
        parts.append(box("End crown", (0,y,-.054),(8.65,.19,.101),walnut,.013))
    return combine(parts,"SM_Phase8C_CeilingJoinery")


def lathe(name, profile, mat, segments=56):
    verts=[(r*math.cos(2*math.pi*i/segments),r*math.sin(2*math.pi*i/segments),z)
           for r,z in profile for i in range(segments)]
    edges=[]
    for j in range(len(profile)-1):
        for i in range(segments):
            a=j*segments+i
            b=j*segments+(i+1)%segments
            edges.append((a,b,b+segments,a+segments))
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],edges)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(mat)
    for p in mesh.polygons:p.use_smooth=True
    return obj


def pendant():
    # Origin is the center of the lit opening. The double-walled, rolled shade leaves a readable rim.
    outer=lathe("Pressed enamel shade",[(.238,-.015),(.250,-.014),(.257,-.008),(.257,.002),(.251,.012),
          (.237,.016),(.226,.027),(.208,.053),(.187,.085),(.159,.123),(.133,.153),(.106,.172),
          (.080,.188),(.066,.202),(.062,.220),(.054,.224),(.050,.211),(.054,.190),(.067,.177),
          (.095,.161),(.124,.142),(.153,.111),(.178,.074),(.201,.038),(.218,.014),(.232,-.012)],dark)
    trim=lathe("Spun brass rim",[(.235,-.018),(.252,-.018),(.259,-.011),(.258,-.002),(.252,.004),(.239,.003)],bronze)
    diffuser=lathe("Frosted diffuser",[(.0001,-.010),(.132,-.009),(.20,-.004),(.23,.002),(.234,.007),(.225,.021)],opal)
    collar=lathe("Turned cap",[(.056,.202),(.067,.206),(.070,.223),(.066,.239),(.047,.240),(.029,.250),(.025,.268)],bronze)
    cord=lathe("Cloth cable and ceiling rose",[(.009,.257),(.009,.457),(.047,.463),(.059,.471),(.059,.490),(.0001,.490)],dark,32)
    return combine([outer,trim,diffuser,collar,cord],"SM_Phase8C_SpunEnamelPendant")

def padded(part):
    for face in part.data.polygons: face.use_smooth=True
    mod=part.modifiers.new("Weighted seam normals","WEIGHTED_NORMAL")
    mod.keep_sharp=True
    bpy.context.view_layer.objects.active=part
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return part


def tube(name, points, radius, mat):
    curve=bpy.data.curves.new(name,"CURVE")
    curve.dimensions="3D"
    curve.bevel_depth=radius
    curve.bevel_resolution=5
    curve.resolution_u=16
    curve.use_fill_caps=True
    s=curve.splines.new("BEZIER")
    s.bezier_points.add(len(points)-1)
    for p,c in zip(s.bezier_points,points):
        p.co=c
        p.handle_left_type=p.handle_right_type="AUTO"
    obj=bpy.data.objects.new(name,curve)
    bpy.context.collection.objects.link(obj)
    curve.materials.append(mat)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.convert(target="MESH")
    return bpy.context.object


def bench():
    fabric=material("NookFabric",(.13,.21,.16))
    piping=material("NookPiping",(.27,.34,.24))
    blocks=[]
    blocks.append(box("Solid angled seat frame",(0,0,.345),(1.80,.512,.106),walnut,.021))
    for x in (-.423,.423):
        blocks.append(padded(box("Separate piped seat cushion",(x,-.014,.439),(.825,.478,.127),fabric,.048)))
        back=padded(box("Rounded two-piece backrest",(x,.198,.697),(.825,.112,.416),fabric,.05))
        back.rotation_euler.x = -.14
        blocks.append(back)
        inset=padded(box("Backrest seam",(x,.146,.691),(.744,.015,.325),piping,.007))
        inset.rotation_euler.x = -.14
        blocks.append(inset)
    blocks.append(box("Exposed back rail",(0,.262,.727),(1.82,.075,.066),walnut,.021))
    for sign in (-1,1):
        x=sign*.895
        blocks.append(tube("Bentwood arm",
                           ((x,.228,.355),(x,.22,.585),(x,.13,.663),(x,-.08,.642),(x,-.233,.574)),.033,walnut))
        blocks.append(tube("Round arm support",((x,-.232,.33),(x,-.23,.574)),.025,walnut))
        for y in (-.191,.193):
            foot=lathe("Tapered solid walnut leg",[(.019,0),(.026,.021),(.029,.237),(.053,.328),(.054,.355)],walnut,24)
            foot.location=(sign*.789,y,0)
            foot.rotation_euler.y=sign*.13
            blocks.append(foot)
            shoe=lathe("Brass floor cap",[(.021,0),(.024,.009),(.025,.029),(.021,.030)],bronze,28)
            shoe.location=(sign*.789,y,0)
            shoe.rotation_euler.y=sign*.13
            blocks.append(shoe)
    return combine(blocks,"SM_Phase8C_ReadingBench")


def side_table():
    tray=lathe("Shaped walnut beveled top",[(.0001,.404),(.207,.404),(.229,.416),(.232,.429),(.225,.444),(.214,.447),(.0001,.447)],walnut)
    parts=[tray]
    for i in range(3):
        a=i*math.tau/3
        foot=lathe("Splayed turned leg",[(.012,0),(.015,.017),(.022,.197),(.030,.402)],walnut,24)
        foot.location=(math.cos(a)*.195,math.sin(a)*.195,0)
        foot.rotation_euler.x=.13*math.sin(a)
        foot.rotation_euler.y=-.13*math.cos(a)
        parts.append(foot)
    return combine(parts,"SM_Phase8C_SideTable")


def speaker():
    grille=material("SpeakerGrille",(.019,.018,.017))
    cone=material("SpeakerCone",(.046,.043,.038))
    parts=[box("Rounded speaker cabinet",(0,0,.225),(.28,.254,.45),walnut,.012),
           box("Inset acoustic baffle",(0,-.129,.224),(.249,.015,.425),dark,.006)]
    for z,r in ((.123,.099),(.321,.053)):
        basket=lathe("Powder coated driver and rolled gasket",
                     [(r*.91,-.001),(r,-.001),(r*1.05,.003),(r*1.04,.011),(r*.97,.014),(r*.86,.010)],
                     dark,60)
        fabric=lathe("Concentric driver cone",
                      [(.0001,-.002),(r*.20,-.002),(r*.23,-.009),(r*.47,-.019),(r*.82,.006),(r*.92,.009)],
                      cone,60)
        dome=lathe("Rounded cloth dustcap",
                   [(.0001,.006),(r*.08,.005),(r*.15,.002),(r*.205,-.006),(r*.217,-.008)],
                   grille,48)
        for obj in (basket,fabric,dome):
            obj.location=(0,-.137,z)
            obj.rotation_euler.x=math.pi/2
            parts.append(obj)
    strip=box("Recessed brass maker plate",(0,-.142,.041),(.064,.004,.012),bronze,.0018)
    parts.append(strip)
    return combine(parts,"SM_Phase8C_MonitorSpeaker")


def amplifier():
    steel=material("AmpAluminum",(.14,.14,.132))
    indicator=material("AmpDial",(.35,.16,.055))
    parts=[box("Ventilated chassis",(0,0,.057),(.435,.264,.097),dark,.008),
           box("Solid machined front panel",(0,-.136,.056),(.407,.011,.087),steel,.004)]
    for x in (-.218,.218):
        parts.append(box("Walnut cheeks",(x,0,.058),(.024,.284,.107),walnut,.006))
    for i in range(10):
        x=-.119+.026*i
        parts.append(box("Machined upper vent",(x,.034,.107),(.011,.137,.004),dark,.002))
    for x,r in ((-.146,.017),(-.09,.017),(-.034,.017),(.143,.027)):
        knob=lathe("Turned control knob",
                  [(r,-.001),(r,.009),(r*.94,.02),(r*.79,.024),(.0001,.024)],dark,40)
        knob.location=(x,-.145,.049)
        knob.rotation_euler.x=math.pi/2
        parts.append(knob)
    parts.append(box("Tuner window",(.072,-.144,.064),(.086,.004,.031),dark,.004))
    parts.append(box("Tuner band",(.063,-.147,.064),(.059,.002,.005),indicator,.001))
    return combine(parts,"SM_Phase8C_AnalogAmplifier")



def plant():
    clay=material("Terracotta",(.27,.116,.061))
    soil=material("PotSoil",(.037,.028,.021))
    leaves=[material("FoliageLight",(.13,.212,.07)),material("FoliageShade",(.075,.156,.067))]
    parts=[lathe("Tapered clay pot",
                 [(.0001,.006),(.073,.006),(.089,.030),(.107,.114),(.114,.116),(.116,.137),(.103,.142),
                  (.095,.13),(.079,.033),(.0001,.032)],clay)]
    parts.append(lathe("Dark soil",[(.0001,.112),(.097,.112),(.098,.121),(.0001,.122)],soil))
    rng=random.Random(156)
    for i in range(14):
        a=i*2.4
        z=.155+rng.uniform(.075,.218)
        spread=rng.uniform(.054,.15)
        origin=Vector((math.cos(a)*spread,math.sin(a)*spread,z))
        underside=Vector((math.cos(a)*.022,math.sin(a)*.022,.118))
        parts.append(tube("Plant stem",(underside,(origin+underside)/2+Vector((0,0,.022)),origin),.0022,leaves[1]))
        direction=Vector((math.cos(a),math.sin(a),rng.uniform(-.16,.26))).normalized()
        side=Vector((-math.sin(a),math.cos(a),.02))
        vertices=[]
        for j,w in enumerate((0,.018,.024,.015,0)):
            mid=origin+direction*(j*.026)+Vector((0,0,math.sin(math.pi*j/4)*.013))
            vertices.extend([mid+side*w-Vector((0,0,.13*w)),mid,mid-side*w-Vector((0,0,.13*w))])
        faces=[(j*3+k,j*3+k+1,j*3+k+4,j*3+k+3) for j in range(4) for k in range(2)]
        data=bpy.data.meshes.new("Curled leaf")
        data.from_pydata(vertices,[],faces)
        data.update()
        obj=bpy.data.objects.new("Broadleaf",data)
        bpy.context.collection.objects.link(obj)
        data.materials.append(leaves[i%2])
        parts.append(obj)
    return combine(parts,"SM_Phase8C_BroadleafPot")


parts=[plank_rows(),ceiling_trim(),pendant(),bench(),side_table(),speaker(),amplifier(),plant()]
for obj in parts:
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.ops.export_scene.fbx(filepath=str(EXPORT/(obj.name+".fbx")),use_selection=True,object_types={"MESH"},
                             add_leaf_bones=False,mesh_smooth_type="FACE")
bpy.ops.wm.save_as_mainfile(filepath=str(EXPORT/"RecordShop_Architecture.blend"))
print([(o.name,len(o.data.polygons),len(o.data.materials)) for o in parts])

