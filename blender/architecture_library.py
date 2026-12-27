"""Astoria / Caldria — biblioteca paramétrica de arquitectura v0.1
Ejecutar desde Blender: blender --background --python architecture_library.py
Genera prototipos independientes; no define todavía calles, terreno ni distribución urbana.
"""
import bpy
from math import radians

ROOT_NAME = "ASTORIA_ARQUITECTURA_PROTOTIPOS"

def get_collection(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c

ROOT = get_collection(ROOT_NAME)

def material(name, color, roughness=0.82, metallic=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1.0)
    m.roughness = roughness
    m.metallic = metallic
    return m

MAT = {
    "plaster": material("Astoria | Revoque calido", (0.72, 0.69, 0.61)),
    "white": material("Astoria | Revoque marfil", (0.84, 0.82, 0.75)),
    "brick": material("Astoria | Ladrillo apagado", (0.43, 0.27, 0.21)),
    "concrete": material("Astoria | Hormigon", (0.53, 0.56, 0.55)),
    "roof": material("Astoria | Cubierta grafito", (0.14, 0.17, 0.18)),
    "glass": material("Astoria | Vidrio azul gris", (0.12, 0.24, 0.29), 0.24),
    "metal": material("Astoria | Metal oscuro", (0.09, 0.11, 0.12), 0.42, 0.35),
    "wood": material("Astoria | Madera", (0.34, 0.22, 0.14)),
    "institution": material("Astoria | Institucional", (0.70, 0.66, 0.55)),
}

def link_object(obj, collection):
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    collection.objects.link(obj)
    return obj

def cube(name, loc, size, mat, collection, bevel=0.025):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        o.data.materials.append(mat)
    if bevel:
        mod = o.modifiers.new("Bisel constructivo", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        o.modifiers.new("Normales ponderadas", "WEIGHTED_NORMAL")
    return link_object(o, collection)

def make_asset_collection(name):
    return get_collection(ROOT_NAME + "/" + name)

def facade_windows(prefix, x, y_front, z0, width, floor_height, floors, count, coll,
                   window_w=1.15, window_h=1.35, balcony=False):
    spacing = width / count
    for floor in range(floors):
        z = z0 + floor * floor_height + floor_height * 0.56
        for i in range(count):
            wx = x - width/2 + spacing * (i + 0.5)
            cube(prefix + "_ventana", (wx, y_front - 0.035, z),
                 (min(window_w, spacing*0.58), 0.07, min(window_h, floor_height*0.55)),
                 MAT["glass"], coll, 0.035)
            if balcony and floor > 0 and i % 2 == 0:
                cube(prefix + "_balcon_losa", (wx, y_front - 0.62, z - 0.55),
                     (min(2.0, spacing*0.85), 1.15, 0.13), MAT["concrete"], coll, 0.025)
                cube(prefix + "_balcon_baranda", (wx, y_front - 1.17, z - 0.18),
                     (min(1.9, spacing*0.82), 0.055, 0.68), MAT["metal"], coll, 0.015)

def apartment(name, origin, width=16, depth=12, floors=4, floor_h=3.0, balconies=True):
    coll = make_asset_collection("02_Departamentos")
    x, y, z = origin
    h = floors * floor_h
    cube(name + "_cuerpo", (x,y,z+h/2), (width,depth,h), MAT["plaster"], coll, 0.08)
    facade_windows(name, x, y-depth/2, z, width, floor_h, floors, max(3,int(width/3.1)), coll,
                   balcony=balconies)
    cube(name + "_coronamiento", (x,y,z+h+0.16), (width+0.25,depth+0.25,0.32), MAT["concrete"], coll)
    cube(name + "_acceso", (x,y-depth/2-0.06,z+1.25), (1.6,0.12,2.5), MAT["wood"], coll)
    return coll

def house(name, origin, width=9, depth=8, wall_h=5.2, floors=1, roof=True):
    coll = make_asset_collection("03_Viviendas")
    x,y,z = origin
    cube(name + "_cuerpo", (x,y,z+wall_h/2), (width,depth,wall_h), MAT["white"], coll, 0.06)
    front = y-depth/2
    cube(name + "_puerta", (x,front-0.05,z+1.15), (1.15,0.10,2.3), MAT["wood"], coll, 0.025)
    for dx in (-width*0.25,width*0.25):
        cube(name + "_ventana", (x+dx,front-0.055,z+3.05), (1.45,0.11,1.25), MAT["glass"], coll, 0.035)
        cube(name + "_dintel", (x+dx,front-0.12,z+3.72), (1.65,0.20,0.12), MAT["concrete"], coll)
    if roof:
        # Cubierta a dos aguas, modelada con dos planos inclinados y cumbrera.
        a = cube(name+"_cubierta_A",(x,y-depth*0.24,z+wall_h+0.85),(width+0.45,depth*0.58,0.22),MAT["roof"],coll)
        a.rotation_euler[0] = radians(27)
        b = cube(name+"_cubierta_B",(x,y+depth*0.24,z+wall_h+0.85),(width+0.45,depth*0.58,0.22),MAT["roof"],coll)
        b.rotation_euler[0] = radians(-27)
        cube(name+"_cumbrera",(x,y,z+wall_h+1.55),(width+0.5,0.22,0.22),MAT["roof"],coll)
    return coll

def mixed_use(name, origin, width=12, depth=10, upper_floors=2):
    coll = make_asset_collection("04_Comercios")
    x,y,z = origin
    total_h = 4.0 + upper_floors*2.9
    cube(name+"_volumen",(x,y,z+total_h/2),(width,depth,total_h),MAT["brick"],coll,0.06)
    front = y-depth/2
    cube(name+"_vidriera",(x,front-0.055,z+2.0),(width*0.72,0.11,2.8),MAT["glass"],coll,0.02)
    cube(name+"_marquesina",(x,front-0.72,z+3.65),(width+0.5,1.35,0.22),MAT["metal"],coll)
    facade_windows(name,x,front,z+4.0,width,2.9,upper_floors,max(2,int(width/3)),coll,window_h=1.25)
    return coll

def public_building(name, origin, width=30, depth=22, height=9, kind="institution"):
    coll = make_asset_collection("05_Instituciones")
    x,y,z = origin
    base_mat = MAT["institution"] if kind == "institution" else MAT["concrete"]
    cube(name+"_volumen",(x,y,z+height/2),(width,depth,height),base_mat,coll,0.1)
    front = y-depth/2
    # Acceso central legible y paños regulares: el uso final se diferencia por escala y rótulo.
    cube(name+"_acceso",(x,front-0.07,z+2.0),(3.0,0.14,4.0),MAT["glass"],coll,0.035)
    n = max(3,int(width/4))
    for i in range(n):
        wx=x-width/2+(i+0.5)*width/n
        if abs(wx-x) > 2.0:
            cube(name+"_ventana",(wx,front-0.06,z+height*0.58),(1.5,0.12,2.0),MAT["glass"],coll,0.03)
    cube(name+"_aleron",(x,y,z+height+0.18),(width+0.7,depth+0.7,0.36),MAT["roof"],coll)
    return coll

# Prototipos separados, en posiciones de exposición y con escala real en metros.
house("Casa_01",(0,0,0))
house("Casa_02",(16,0,0),10,9,5.5)
apartment("Departamento_04",(38,0,0),18,13,4,3.0,True)
apartment("Departamento_07",(62,0,0),14,12,5,2.85,False)
mixed_use("Comercio_esquina",(90,0,0),13,11,2)
public_building("Escuela_prototipo",(120,0,0),32,24,10,"institution")
public_building("Hospital_prototipo",(160,0,0),36,26,14,"concrete")

# Colección raíz seleccionada y guardado opcional por el usuario.
bpy.context.view_layer.objects.active = None
print("Astoria: biblioteca de 7 prototipos arquitectónicos creada.")
