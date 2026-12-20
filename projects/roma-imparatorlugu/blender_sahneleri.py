import bpy, math, sys
from mathutils import Vector

args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ["720p"]
quality = args[0]
W, H = (1280, 720) if quality == "720p" else (854, 480)
FPS, SEG, COUNT = 12, 8, 10
TOTAL = FPS * SEG * COUNT
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
# Ubuntu depolarindaki Blender surumleri arasinda uyumluluk sagla.
engines = {item.identifier for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
    scene.eevee.taa_render_samples = 16
scene.render.resolution_x, scene.render.resolution_y = W, H
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.frame_start, scene.frame_end = 1, TOTAL
scene.world.color = (0.012, 0.02, 0.04)
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "AgX - Medium High Contrast"

def material(name, color, metallic=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.metallic = metallic
    m.roughness = .55
    return m

marble = material("Açık traverten", (.72,.62,.46))
white = material("Mermer", (.86,.81,.7))
red = material("Roma kırmızısı", (.42,.035,.025))
gold = material("Altın", (.8,.48,.12), .55)
dark = material("Gece", (.018,.03,.05))
green = material("Zeytin", (.12,.2,.1))
blue = material("Tiber", (.025,.13,.2), .25)

def cube(name, loc, scale, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    bevel=o.modifiers.new("Kenar yumuşatma","BEVEL"); bevel.width=.08; bevel.segments=2
    return o

def cylinder(name, loc, radius, depth, mat, vertices=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o=bpy.context.object; o.name=name; o.data.materials.append(mat); return o

def column(x,y,z):
    cylinder("Sütun kaidesi",(x,y,z+.15),.55,.3,white)
    cylinder("Mermer sütun",(x,y,z+1.8),.32,3.3,white,24)
    cylinder("Sütun başlığı",(x,y,z+3.5),.58,.3,gold)

def label(body, loc):
    c=bpy.data.curves.new("Sahne başlığı","FONT"); c.body=body; c.size=.9; c.extrude=.015
    o=bpy.data.objects.new(body,c); scene.collection.objects.link(o)
    o.location=loc; o.rotation_euler=(math.radians(90),0,0); o.data.materials.append(gold)

titles=["EFSANEDEN ROMA'YA","KRALLIK DÖNEMİ","CUMHURİYET","AKDENİZ'İN HÂKİMİ","CAESAR VE İÇ SAVAŞ","AUGUSTUS","SARAY VE GÜNDELİK HAYAT","KRİZ VE DÖNÜŞÜM","DOĞU ROMA","ROMA'NIN MİRASI"]
centers=[]
for i,title in enumerate(titles):
    x=i*25
    centers.append(x)
    cube("Sahne zemini",(x,0,-.6),(19,20,1),dark)
    cube("Taş meydan",(x,0,0),(16,13,.2),marble)
    for xx in (x-7,x+7): column(xx,5,.1)
    label(title,(x-7,-7,6))
    if i in (0,1):
        cube("Tiber nehri",(x-6,2,.05),(2.4,17,.12),blue)
        for j in range(5):
            hx=x-2+(j%2)*4; hy=-4+(j//2)*3
            cube("Antik kulübe",(hx,hy,.9),(2.5,2,1.7),marble)
            bpy.ops.mesh.primitive_cone_add(vertices=4,radius1=1.8,radius2=0,depth=1.3,location=(hx,hy,2.4))
            bpy.context.object.data.materials.append(red)
        if i==0:
            cylinder("Efsane anıtı",(x+5,0,.7),1.1,1.3,gold)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=1,location=(x+5,0,2))
            bpy.context.object.scale=(1.4,.5,.65); bpy.context.object.data.materials.append(marble)
    elif i in (2,3,4):
        cube("Senato binası",(x,3,1.8),(9,3,3.6),white)
        for j in range(6): column(x-4+j*1.6,1,.2)
        cube("Tapınak alınlığı",(x,1,3.9),(10,2,.5),red)
        if i==3:
            for j in range(7): cube("Lejyon kalkanı",(x-6+j*2,-5,1),(1.1,.25,1.5),red)
    elif i in (5,6,7):
        cylinder("Amfitiyatro dış halkası",(x,1,.55),6.5,1.1,marble,64)
        cylinder("Amfitiyatro arena",(x,1,1.15),4.9,.12,dark,64)
        for r in (5.7,6.2):
            bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=.18,major_segments=64,minor_segments=8,location=(x,1,1.2))
            bpy.context.object.data.materials.append(gold)
        if i==6:
            cube("İmparatorluk sarayı",(x-6,4,2),(4,4,4),white)
            for j in range(4): column(x-7+j*1.4,1,.2)
        if i==7:
            for j in range(6):
                bpy.ops.mesh.primitive_cone_add(vertices=5,radius1=1.3,radius2=.1,depth=2.8,location=(x-6+j*2,-5,1.4))
                bpy.context.object.data.materials.append(red)
    else:
        for j in range(5):
            cube("Şehir suru",(x-7+j*3,3,2),(2.4,1,4),white)
            cube("Surların kulesi",(x-7+j*3,3,4.4),(1.5,1.5,1),gold)
        if i==8:
            cylinder("Konstantinopolis kubbe",(x,0,3),3.8,2.2,white,48)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=3,location=(x,0,4))
            bpy.context.object.scale=(1,1,.5); bpy.context.object.data.materials.append(red)
        else:
            for j in range(4): cube("Roma kalıntısı",(x-5+j*3,-3,1),(1.2,1,2),marble)

bpy.ops.object.empty_add(location=(0,0,2.5)); target=bpy.context.object
bpy.ops.object.camera_add(location=(0,-22,10)); cam=bpy.context.object; scene.camera=cam
track=cam.constraints.new(type="TRACK_TO"); track.target=target
track.track_axis="TRACK_NEGATIVE_Z"; track.up_axis="UP_Z"
for i,x in enumerate(centers):
    f1=i*FPS*SEG+1; f2=(i+1)*FPS*SEG
    target.location=(x,0,2.5); target.keyframe_insert(data_path="location",frame=f1)
    cam.location=(x,-22,10); cam.keyframe_insert(data_path="location",frame=f1)
    target.location=(x+1,0,2.5); target.keyframe_insert(data_path="location",frame=f2)
    cam.location=(x+1,-20,9); cam.keyframe_insert(data_path="location",frame=f2)

bpy.ops.object.light_add(type="AREA",location=(0,-8,16))
light=bpy.context.object; light.data.energy=4200; light.data.shape="DISK"; light.data.size=18
light.rotation_euler=(math.radians(25),0,0)
bpy.ops.object.light_add(type="AREA",location=(100,5,12))
fill=bpy.context.object; fill.data.energy=3000; fill.data.size=20
scene.render.image_settings.file_format="FFMPEG"
scene.render.ffmpeg.format="MPEG4"; scene.render.ffmpeg.codec="H264"
scene.render.ffmpeg.constant_rate_factor="MEDIUM"; scene.render.ffmpeg.ffmpeg_preset="GOOD"
scene.render.filepath="//visual.mp4"
scene.frame_set(1)
bpy.ops.render.render(animation=True)
