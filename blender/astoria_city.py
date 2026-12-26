import bpy, math, random
from mathutils import Vector

# Astoria / Caldria - architecture blockout, v0.1
# Architecture only: terrain and road network are intentionally deferred.
random.seed(18)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
    if c.name != "Collection":
        bpy.data.collections.remove(c)
root = bpy.context.scene.collection
def collection(name):
    c = bpy.data.collections.new(name); root.children.link(c); return c
COL = {n:collection(n) for n in ["01_Centro","02_Departamentos","03_Viviendas","04_Comercios","05_Instituciones","06_Rural","07_Referencia"]}
def mat(name, color, rough=0.82):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.roughness=rough; return m
M={
 "concrete":mat("Hormigon claro",(0.62,0.64,0.63)),
 "white":mat("Revoque marfil",(0.82,0.79,0.70)),
 "brick":mat("Ladrillo apagado",(0.48,0.30,0.23)),
 "roof":mat("Teja gris oscura",(0.16,0.19,0.21)),
 "glass":mat("Vidrio azul gris",(0.12,0.24,0.29),0.28),
 "dark":mat("Metal grafito",(0.09,0.11,0.12)),
 "green":mat("Verde apagado",(0.24,0.34,0.25)),
 "school":mat("Institucional crema",(0.72,0.67,0.54)),
}
def move_to(obj, coll):
    for c in list(obj.users_collection): c.objects.unlink(obj)
    coll.objects.link(obj)
def cube(name, loc, scale, material, coll, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material: o.data.materials.append(material)
    if bevel:
        mod=o.modifiers.new("Bordes suaves","BEVEL"); mod.width=bevel; mod.segments=2
        o.modifiers.new("Normales","WEIGHTED_NORMAL")
    move_to(o,coll); return o
def building(name,x,y,w,d,h,material,coll, floors=1, roof=True):
    cube(name+"_volumen",(x,y,h/2),(w,d,h),material,coll,0.12)
    # Front facade is toward -Y. Recessed-looking repeated window panels.
    n=max(1,int(w/3.2)); fh=h/max(1,floors)
    for f in range(floors):
        z=fh*(f+0.55)
        for i in range(n):
            wx=x-w/2+(i+0.5)*w/n
            cube(name+"_ventana",(wx,y-d/2-0.012,z),(min(1.35,w/n*0.48),0.035,min(1.25,fh*0.43)),M["glass"],coll,0.025)
    if roof:
        cube(name+"_azotea",(x,y,h+0.12),(w+0.12,d+0.12,0.24),M["roof"],coll,0.04)
    return
# Central skyline, deliberately low-to-mid-rise rather than futuristic.
for i,(x,y,w,d,h) in enumerate([(-34,12,13,12,48),(-16,20,11,12,38),(4,14,14,13,56),(25,18,12,12,43),(43,7,10,11,32),(-5,-12,12,10,29),(20,-10,10,10,25)]):
    building("Centro_Torre_%02d"%i,x,y,w,d,h,M["concrete"],COL["01_Centro"],max(5,int(h/3.4)))
# Apartment blocks around the center.
for i in range(16):
    x=-75+(i%4)*39; y=55+(i//4)*31
    building("Departamento_%02d"%i,x,y,18,13,random.choice([15,18,21,24]),random.choice([M["white"],M["concrete"],M["brick"]]),COL["02_Departamentos"],5)
# Residential grid: detached homes with pitched-roof approximation.
def house(name,x,y,w=9,d=8,h=5.5,material=None,coll=None):
    material=material or M["white"]; coll=coll or COL["03_Viviendas"]
    cube(name+"_cuerpo",(x,y,h/2),(w,d,h),material,coll,0.08)
    # two sloped roof planes as rotated cuboids
    a=cube(name+"_techo_A",(x,y-d*0.23,h+1.15),(w+0.8,d*0.62,0.35),M["roof"],coll,0.04); a.rotation_euler[0]=math.radians(28)
    b=cube(name+"_techo_B",(x,y+d*0.23,h+1.15),(w+0.8,d*0.62,0.35),M["roof"],coll,0.04); b.rotation_euler[0]=math.radians(-28)
    cube(name+"_puerta",(x,y-d/2-0.025,1.25),(1.1,0.06,2.5),M["dark"],coll,0.02)
    for dx in [-2.2,2.2]:
        cube(name+"_ventana",(x+dx,y-d/2-0.03,3.1),(1.35,0.06,1.25),M["glass"],coll,0.025)
for i in range(72):
    x=-150+(i%12)*25; y=-85+(i//12)*27
    house("Casa_%03d"%i,x,y,random.uniform(7.5,10),random.uniform(7,9),random.uniform(4.8,6.2),random.choice([M["white"],M["brick"],M["school"]]))
# Commercial strips.
for i in range(12):
    x=-110+i*20; y=-18 if i<6 else 42
    building("Comercio_%02d"%i,x,y,12,9,6.5, M["white"] if i%2 else M["brick"],COL["04_Comercios"],2,False)
    cube("Marquesina_%02d"%i,(x,y-4.7,3.1),(10,1.0,0.35),M["dark"],COL["04_Comercios"],0.05)
# Public facilities.
building("Escuela",85,-55,38,25,10,M["school"],COL["05_Instituciones"],2,False)
building("Hospital",132,-48,34,24,16,M["white"],COL["05_Instituciones"],4,False)
building("Estacion",75,95,42,18,9,M["concrete"],COL["05_Instituciones"],2,False)
building("Centro_Cultural",-112,100,28,22,12,M["school"],COL["05_Instituciones"],2,False)
building("Polideportivo",130,105,38,28,11,M["concrete"],COL["05_Instituciones"],1,False)
# Rural edge: farmhouses and simple sheds.
for i,(x,y) in enumerate([(-190,-145),(-145,150),(185,-130),(190,155),(-205,30)]):
    house("Casa_Rural_%02d"%i,x,y,12,10,6,M["school"],COL["06_Rural"])
    cube("Galpon_%02d"%i,(x+17,y+5,3.5),(18,12,7),M["brick"],COL["06_Rural"],0.08)
# Reference ground plane only, neutral blockout; no modeled terrain.
cube("Plano_Referencia",(0,0,-1),(460,360,1),M["green"],COL["07_Referencia"])
# Camera and lighting for a first inspectable render.
bpy.ops.object.camera_add(location=(390,-470,360))
cam=bpy.context.object; cam.name="Camara_Aerea"; target=Vector((0,0,0)); cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=52
move_to(cam,COL["07_Referencia"]); bpy.context.scene.camera=cam
bpy.ops.object.light_add(type='AREA', location=(0,-80,260)); light=bpy.context.object; light.name="Luz_Principal"; light.data.energy=18000; light.data.shape='DISK'; light.data.size=180; move_to(light,COL["07_Referencia"])
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE_NEXT' if bpy.app.version >= (4,2,0) else 'BLENDER_EEVEE'
scene.render.resolution_x=1600; scene.render.resolution_y=1100; scene.render.resolution_percentage=70
scene.world.color=(0.16,0.16,0.16)
scene.render.image_settings.file_format='PNG'
scene.render.filepath='/tmp/Astoria_Caldria_Arquitectura_v01.png'
bpy.ops.wm.save_as_mainfile(filepath="/tmp/Astoria_Caldria_Arquitectura_v01.blend")
bpy.ops.render.render(write_still=True)
