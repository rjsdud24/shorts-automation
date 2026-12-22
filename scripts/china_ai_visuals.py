import bpy, math, pathlib, random
from mathutils import Vector
OUT=pathlib.Path("china-ai-scenes")
OUT.mkdir(exist_ok=True)
random.seed(42)

def mat(name, rgb, metal=0.0, rough=.35, emission=0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*rgb,1)
    p.inputs["Metallic"].default_value=metal
    p.inputs["Roughness"].default_value=rough
    if emission:
        k="Emission Color" if "Emission Color" in p.inputs else "Emission"
        p.inputs[k].default_value=(*rgb,1)
        if "Emission Strength" in p.inputs: p.inputs["Emission Strength"].default_value=emission
    return m

def box(name, loc, dims, material, bevel=.025):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    ob=bpy.context.object; ob.name=name; ob.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    ob.data.materials.append(material)
    if bevel:
        mod=ob.modifiers.new("Machined edges","BEVEL");mod.width=bevel;mod.segments=3
        ob.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return ob

def look(ob, target):
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()

def light(name, loc, power, color, size, target=(0,0,0)):
    bpy.ops.object.light_add(type="AREA",location=loc)
    ob=bpy.context.object;ob.name=name;ob.data.energy=power;ob.data.color=color;ob.data.shape="DISK";ob.data.size=size;look(ob,target)

def base(name, camera, target, lens=47):
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    global metal,black,green,gold,blue,red,white,board
    metal=mat("Brushed metal",(.36,.42,.47),.83,.23)
    black=mat("Graphite",(.032,.046,.052),.55,.28)
    green=mat("Emerald substrate",(.025,.15,.10),.45,.34)
    gold=mat("Copper contacts",(.72,.38,.09),.78,.28)
    blue=mat("Ice light",(.02,.37,.9),.22,.25,3)
    red=mat("Amber light",(.8,.045,.015),.2,.3,2)
    white=mat("Ceramic",(.62,.72,.78),.3,.29)
    board=mat("Circuit board",(.015,.055,.06),.2,.45)
    sc=bpy.context.scene;sc.render.engine="CYCLES";sc.cycles.samples=12;sc.cycles.use_denoising=True
    sc.render.resolution_x=720;sc.render.resolution_y=1280;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format="PNG";sc.render.filepath=str(OUT/(name+".png"))
    sc.world.color=(.13,.13,.13)
    box("Ground",(0,0,-.22),(200,200,.4),black,0)
    bpy.ops.object.camera_add(location=camera);cam=bpy.context.object;look(cam,target);cam.data.lens=lens;sc.camera=cam
    light("Softbox",(-4,-4,8),1800,(.72,.84,1),6,target)
    light("Warm rim",(5,3,5),1300,(1,.43,.23),4,target)
    light("Cool rim",(-4,5,4),1100,(.13,.5,1),3,target)
    try: sc.view_settings.view_transform="AgX"
    except Exception: pass
    return sc

def chip(x,y,z,scale=1):
    def b(n,dx,dy,dz,w,h,t,m,bev=.03):
        return box(n,(x+dx*scale,y+dy*scale,z+dz*scale),(w*scale,h*scale,t*scale),m,bev*scale)
    b("PCB",0,0,0,3.7,3.7,.16,green)
    b("Metal package",0,0,.22,2.65,2.65,.32,metal)
    b("Silicon die",0,0,.43,1.64,1.64,.13,black)
    for k in range(4):
        for j in range(5):
            a=-1.15+j*.57
            if k<2:b("Contact",a,(-1 if k==0 else 1)*1.57,.105,.31,.14,.05,gold,.008)
            else:b("Contact",(-1 if k==2 else 1)*1.57,a,.105,.14,.31,.05,gold,.008)
    for j in range(6):
        b("Fine substrate trace",-1.72+j*.09,0,.09,.021,3.35,.012,gold,.003)
    return

def circuit():
    box("Motherboard",(0,0,.02),(12,12,.12),board)
    for i in range(16):
        x=-5+i*.67
        box("Copper bus",(x,0,.09),(.022,11,.012),gold,.002)
    for i in range(10):
        y=-5+i*1.1
        box("Copper bus",(0,y,.095),(11,.022,.012),gold,.002)
    for i in range(24):
        x=random.uniform(-4.8,4.8);y=random.uniform(-4.8,4.8)
        if abs(x)<2.2 and abs(y)<2.2:continue
        box("SMD",(x,y,.19),(.32,.48,.18),metal,.02)

def render(sc):
    bpy.ops.render.render(write_still=True)

sc=base("chip",(6,-7,8),(0,0,.6),52);circuit();chip(0,0,.25,1.15);render(sc)
sc=base("route",(7,-9,11),(0,0,.8),48)
circuit();chip(-2.6,0,.23,.72);chip(2.6,0,.23,.72)
for i in range(7):box("Transmission link",(-1.45+i*.48,0,.20),(.31,.18,.15),blue if i<3 else red,.035)
for y in [-1.25,1.25]:box("Barrier support",(0,y,.8),(.22,.24,1.5),metal)
box("Barrier",(0,0,1.0),(.35,2.8,.28),red)
render(sc)
sc=base("servers",(7,-9,6.5),(0,1,2.0),40)
for side in [-1,1]:
    for k in range(5):
        x=side*2.15;y=-2+k*1.5
        box("Rack chassis",(x,y,1.65),(1.4,1.17,3.3),black)
        for j in range(12):
            z=.25+j*.245
            box("Rack unit",(x,y-.60,z),(1.24,.09,.18),metal,.01)
            box("Status LED",(x+.48,y-.66,z),(.09,.018,.055),blue if (j+k)%4 else red,.008)
        box("Rack trim",(x,y,3.35),(1.43,1.2,.1),metal)
light("Aisle", (0,3,6),1900,(.25,.65,1),5,(0,0,1))
render(sc)
sc=base("compute",(7,-9,9),(0,0,1),46);circuit()
for x in [-2.7,0,2.7]:
    for y in [-1.5,1.5]:chip(x,y,.24,.63)
render(sc)
sc=base("hbm",(5.7,-7,7.2),(0,0,1.1),53)
circuit();box("Interposer",(0,0,.24),(4.5,3.6,.20),green);box("Logic die",(-.95,0,.53),(1.8,2.1,.32),metal)
for x in [.8,2.05]:
    for j in range(8):
        box("Stacked DRAM layer",(x,0,.45+j*.175),(1.10,2.05,.13),metal if j%2==0 else black,.016)
        for a in [-.87,.87]:box("Copper layer edge",(x,a,.45+j*.175),(1.12,.035,.045),gold,.006)
    box("HBM top cap",(x,0,1.9),(1.1,2.06,.09),white,.018)
render(sc)
sc=base("final",(7,-8,8.5),(0,0,.6),48);circuit();chip(-1.9,0,.25,.88);chip(1.9,0,.25,.88)
for i in range(4):box("Comparison circuit",(0,-1.2+i*.8,.13),(.1,.5,.1),blue,.02)
render(sc)
