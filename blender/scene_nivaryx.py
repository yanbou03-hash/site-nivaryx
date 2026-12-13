# Scène 3D Nivaryx : N doré extrudé + anneau en orbite, socle sombre.
# Lancer : blender.exe -b -P scene_nivaryx.py
# Sorties : ../modeles/nivaryx.glb (three.js) et ../images/hero-3d.jpg (image de secours)
import bpy, math, os

ICI = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(ICI)
os.makedirs(os.path.join(SITE, "modeles"), exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def materiau(nom, couleur, metal, rugo):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*couleur, 1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rugo
    return m

or_poli = materiau("Or", (1.0, 0.77, 0.36), 1.0, 0.12)
or_brosse = materiau("OrBrosse", (0.95, 0.66, 0.28), 1.0, 0.32)
nuit = materiau("Socle", (0.012, 0.02, 0.05), 0.6, 0.28)

# Le N : police serif de Windows si présente (proche du logo), sinon police par défaut
bpy.ops.object.text_add(location=(0, 0, 0))
n = bpy.context.object
n.name = "N"
n.data.body = "N"
for f in ("C:/Windows/Fonts/timesbd.ttf", "C:/Windows/Fonts/georgiab.ttf"):
    if os.path.exists(f):
        n.data.font = bpy.data.fonts.load(f)
        break
n.data.align_x = "CENTER"
n.data.align_y = "CENTER"
n.data.size = 2.2
n.data.extrude = 0.16
n.data.bevel_depth = 0.025
n.data.bevel_resolution = 3
n.rotation_euler = (math.radians(90), 0, 0)
n.data.materials.append(or_poli)
bpy.ops.object.convert(target="MESH")
bpy.ops.object.shade_smooth()

# Anneau en orbite (comme le trait doré du logo)
bpy.ops.mesh.primitive_torus_add(major_radius=1.55, minor_radius=0.045, major_segments=160, minor_segments=16, location=(0, 0, 0.05))
anneau = bpy.context.object
anneau.name = "Anneau"
anneau.scale = (1.0, 0.42, 1.0)
anneau.rotation_euler = (math.radians(78), math.radians(-16), 0)
anneau.data.materials.append(or_brosse)
bpy.ops.object.shade_smooth()

# Socle
bpy.ops.mesh.primitive_cylinder_add(radius=1.25, depth=0.12, vertices=96, location=(0, 0, -1.05))
socle = bpy.context.object
socle.name = "Socle"
socle.data.materials.append(nuit)
bpy.ops.object.shade_smooth()

# Export glTF (sans caméra ni lumière : three.js éclaire la scène)
bpy.ops.export_scene.gltf(filepath=os.path.join(SITE, "modeles", "nivaryx.glb"), export_format="GLB",
                          use_selection=False, export_cameras=False, export_lights=False, export_apply=True)

# Rendu de l'image de secours
monde = bpy.data.worlds.new("Monde")
sc.world = monde
monde.use_nodes = True
monde.node_tree.nodes["Background"].inputs["Color"].default_value = (0.012, 0.025, 0.07, 1)
monde.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0

def lumiere(nom, typ, energie, pos, couleur=(1, 1, 1), taille=2.0):
    d = bpy.data.lights.new(nom, typ)
    d.energy = energie
    d.color = couleur
    if typ == "AREA":
        d.size = taille
    o = bpy.data.objects.new(nom, d)
    sc.collection.objects.link(o)
    o.location = pos
    c = o.constraints.new("TRACK_TO")
    c.target = n
    return o

lumiere("Cle", "AREA", 900, (3.5, -4.5, 3.0), (1.0, 0.92, 0.8), 3)
lumiere("Contre", "AREA", 700, (-3.5, 3.0, 2.5), (0.55, 0.65, 1.0), 3)
lumiere("Remplissage", "AREA", 250, (-4.0, -4.0, -0.5), (1.0, 0.85, 0.6), 4)

# Panneaux lumineux invisibles à la caméra : ils donnent les reflets francs de l'or
def panneau(nom, pos, rot, taille, force):
    bpy.ops.mesh.primitive_plane_add(size=1, location=pos, rotation=rot)
    o = bpy.context.object
    o.name = nom
    o.scale = taille
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = force
    em.inputs["Color"].default_value = (1.0, 0.95, 0.85, 1)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs[0])
    o.data.materials.append(m)
    o.visible_camera = False
    return o

panneau("BandeHaut", (0, -2.5, 4.0), (math.radians(-35), 0, 0), (7, 1.2, 1), 6)
panneau("BandeGauche", (-4.5, -3.0, 0.8), (0, math.radians(-60), math.radians(-30)), (1.0, 5, 1), 4)
panneau("BandeDroite", (4.5, -2.0, 0.5), (0, math.radians(60), math.radians(20)), (0.8, 5, 1), 5)
panneau("Face", (3.0, -14.0, 2.5), (math.radians(90), 0, math.radians(8)), (9, 2.2, 1), 3.0)
panneau("FaceBas", (-2.0, -14.0, -1.0), (math.radians(90), 0, math.radians(-6)), (9, 1.0, 1), 1.2)

cam_d = bpy.data.cameras.new("Camera")
cam_d.lens = 70
cam = bpy.data.objects.new("Camera", cam_d)
sc.collection.objects.link(cam)
cam.location = (2.2, -9.0, 1.6)
c = cam.constraints.new("TRACK_TO")
c.target = n
sc.camera = cam

sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 96
sc.cycles.use_denoising = True
sc.render.resolution_x = 1600
sc.render.resolution_y = 1000
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 85
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.filepath = os.path.join(SITE, "images", "hero-3d.jpg")
bpy.ops.render.render(write_still=True)
print("FINI")
