# Scène réaliste Nivaryx (Cycles) : N en or sur socle de marbre noir, salon sombre
# avec mur cannelé bleu nuit, plancher de pierre poli, bande lumineuse dorée.
# Lancer : blender.exe -b -P scene_realiste.py -- image   (images/hero-3d.jpg)
#          blender.exe -b -P scene_realiste.py -- video   (videos/hero-3d.mp4, boucle de 4 s)
import bpy, math, os, sys

MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "image"
ICI = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(ICI)
NB_IMAGES = 96  # 4 s à 24 i/s

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------- outils matériaux ----------
def nouveau(nom):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes["Principled BSDF"]

def bruit(nt, echelle, detail=6.0):
    t = nt.nodes.new("ShaderNodeTexNoise")
    t.inputs["Scale"].default_value = echelle
    t.inputs["Detail"].default_value = detail
    return t

def plage(nt, entree, a, b, lo, hi):
    r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["From Min"].default_value = a
    r.inputs["From Max"].default_value = b
    r.inputs["To Min"].default_value = lo
    r.inputs["To Max"].default_value = hi
    nt.links.new(entree, r.inputs["Value"])
    return r.outputs["Result"]

def relief(nt, p, echelle, force):
    t = bruit(nt, echelle, 8)
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = force
    b.inputs["Distance"].default_value = 0.02
    nt.links.new(t.outputs["Fac"], b.inputs["Height"])
    nt.links.new(b.outputs["Normal"], p.inputs["Normal"])

def or_metal(nom, couleur, r_min, r_max, aniso=0.0):
    m, nt, p = nouveau(nom)
    p.inputs["Base Color"].default_value = (*couleur, 1)
    p.inputs["Metallic"].default_value = 1.0
    t = bruit(nt, 3, 2)
    nt.links.new(plage(nt, t.outputs["Fac"], 0.35, 0.65, r_min, r_max), p.inputs["Roughness"])
    if aniso:
        p.inputs["Anisotropic"].default_value = aniso
    relief(nt, p, 400, 0.015)  # micro-rayures
    return m

def marbre_noir():
    m, nt, p = nouveau("MarbreNoir")
    w = nt.nodes.new("ShaderNodeTexWave")
    w.bands_direction = "DIAGONAL"
    w.inputs["Scale"].default_value = 0.7
    w.inputs["Distortion"].default_value = 16.0
    w.inputs["Detail"].default_value = 15.0
    w.inputs["Detail Roughness"].default_value = 0.62
    w.inputs["Detail Scale"].default_value = 1.4
    cr = nt.nodes.new("ShaderNodeValToRGB")
    e = cr.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.50, 0.46, 0.38, 1)
    e[1].position, e[1].color = 0.022, (0.008, 0.009, 0.012, 1)
    nt.links.new(w.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    t = bruit(nt, 6, 5)
    nt.links.new(plage(nt, t.outputs["Fac"], 0.3, 0.7, 0.04, 0.12), p.inputs["Roughness"])
    p.inputs["Coat Weight"].default_value = 0.6
    p.inputs["Coat Roughness"].default_value = 0.03
    return m

def pierre_sol():
    m, nt, p = nouveau("PierreSol")
    t = bruit(nt, 3, 10)
    cr = nt.nodes.new("ShaderNodeValToRGB")
    e = cr.color_ramp.elements
    e[0].color = (0.006, 0.007, 0.010, 1)
    e[1].color = (0.022, 0.023, 0.028, 1)
    nt.links.new(t.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    t2 = bruit(nt, 9, 6)
    nt.links.new(plage(nt, t2.outputs["Fac"], 0.35, 0.65, 0.12, 0.35), p.inputs["Roughness"])
    relief(nt, p, 60, 0.05)
    return m

def mat_simple(nom, couleur, rugo, metal=0.0):
    m, nt, p = nouveau(nom)
    p.inputs["Base Color"].default_value = (*couleur, 1)
    p.inputs["Roughness"].default_value = rugo
    p.inputs["Metallic"].default_value = metal
    return m

def emission(nom, couleur, force):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*couleur, 1)
    em.inputs["Strength"].default_value = force
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs[0])
    return m

OR = (1.0, 0.766, 0.336)  # or réel (valeurs physiques)
or_poli = or_metal("OrPoli", OR, 0.07, 0.13)
or_brosse = or_metal("OrBrosse", (0.98, 0.72, 0.30), 0.22, 0.34, aniso=0.7)
marbre = marbre_noir()
sol_mat = pierre_sol()
mur_mat = mat_simple("MurNuit", (0.006, 0.014, 0.040), 0.6)
laiton = or_metal("Laiton", (0.90, 0.68, 0.32), 0.25, 0.4)

def ajouter_mat(o, m):
    o.data.materials.append(m)

def biseau(o, largeur, seg=3):
    b = o.modifiers.new("Biseau", "BEVEL")
    b.width = largeur
    b.segments = seg
    b.limit_method = "ANGLE"

def pilote(o, chemin, index, expr):
    fc = o.driver_add(chemin, index)
    fc.driver.type = "SCRIPTED"
    fc.driver.expression = expr

T = f"(frame/{NB_IMAGES}*2*pi)"  # tour complet sur la boucle

# ---------- décor ----------
SOL_Z = -1.6
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, SOL_Z))
ajouter_mat(bpy.context.object, sol_mat)

# Mur cannelé (lattes verticales arrondies) au fond
MUR_Y = 4.0
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, MUR_Y + 0.12, 3), rotation=(math.radians(90), 0, 0))
fond = bpy.context.object
fond.scale = (30, 12, 1)
ajouter_mat(fond, mur_mat)
for i in range(-34, 35):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.11, depth=12, vertices=24, location=(i * 0.24, MUR_Y, SOL_Z + 6))
    l = bpy.context.object
    l.scale = (1, 0.5, 1)
    ajouter_mat(l, mur_mat)
    bpy.ops.object.shade_smooth()

# Bande lumineuse dorée cachée sous une corniche, qui lèche les cannelures
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, MUR_Y - 0.35, SOL_Z + 4.6))
corniche = bpy.context.object
corniche.scale = (30, 0.5, 0.12)
ajouter_mat(corniche, mur_mat)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, MUR_Y - 0.3, SOL_Z + 4.52), rotation=(math.radians(180), 0, 0))
led = bpy.context.object
led.scale = (30, 0.08, 1)
ajouter_mat(led, emission("BandeLED", (1.0, 0.72, 0.38), 60))

# Plinthe lumineuse au sol (lumière rasante sur le mur)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, MUR_Y - 0.25, SOL_Z + 0.02))
plinthe = bpy.context.object
plinthe.scale = (30, 0.06, 1)
ajouter_mat(plinthe, emission("Plinthe", (1.0, 0.78, 0.5), 18))

# ---------- socle : marbre noir + filet de laiton ----------
bpy.ops.mesh.primitive_cylinder_add(radius=1.35, depth=0.55, vertices=128, location=(0, 0, SOL_Z + 0.275))
socle = bpy.context.object
ajouter_mat(socle, marbre)
biseau(socle, 0.02)
bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_torus_add(major_radius=1.352, minor_radius=0.012, major_segments=192, minor_segments=12,
                                 location=(0, 0, SOL_Z + 0.50))
ajouter_mat(bpy.context.object, laiton)
bpy.ops.object.shade_smooth()
HAUT_SOCLE = SOL_Z + 0.55

# ---------- le N ----------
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
n.data.size = 2.9
n.data.extrude = 0.18
n.data.bevel_depth = 0.03
n.data.bevel_resolution = 5
n.data.resolution_u = 24
n.rotation_euler = (math.radians(90), 0, 0)
n.data.materials.append(or_poli)
bpy.ops.object.convert(target="MESH")
bpy.ops.object.shade_smooth()
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
zmin = min(v.co.z for v in n.data.vertices)
zmax = max(v.co.z for v in n.data.vertices)
# Le N lévite à 0,22 au-dessus du socle, ses pieds centrés sur l'origine en x/y
for v in n.data.vertices:
    v.co.z -= zmin
n.location = (0, 0, HAUT_SOCLE + 0.22)
CENTRE_Z = HAUT_SOCLE + 0.22 + (zmax - zmin) / 2
pilote(n, "rotation_euler", 2, f"0.20*sin{T}")          # léger balancement
pilote(n, "location", 2, f"{HAUT_SOCLE + 0.22}+0.03*sin(2*{T})")  # flottement

# ---------- anneau en orbite + petite sphère qui le parcourt ----------
pivot = bpy.data.objects.new("Pivot", None)
sc.collection.objects.link(pivot)
pivot.location = (0, 0, CENTRE_Z)
pivot.rotation_euler = (math.radians(-12), math.radians(14), 0)
bpy.ops.mesh.primitive_torus_add(major_radius=1.75, minor_radius=0.035, major_segments=256, minor_segments=20)
anneau = bpy.context.object
ajouter_mat(anneau, or_brosse)
bpy.ops.object.shade_smooth()
anneau.parent = pivot
tour = bpy.data.objects.new("Tour", None)
sc.collection.objects.link(tour)
tour.parent = pivot
pilote(tour, "rotation_euler", 2, f"-{T}")
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.085, segments=48, ring_count=24, location=(1.75, 0, 0))
perle = bpy.context.object
ajouter_mat(perle, or_poli)
bpy.ops.object.shade_smooth()
perle.parent = tour

# ---------- éclairage ----------
monde = bpy.data.worlds.new("Monde")
sc.world = monde
monde.use_nodes = True
monde.node_tree.nodes["Background"].inputs["Color"].default_value = (0.006, 0.010, 0.022, 1)
monde.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0

cible = bpy.data.objects.new("Cible", None)
sc.collection.objects.link(cible)
cible.location = (0, 0, CENTRE_Z - 0.2)

def lumiere(nom, energie, pos, couleur, taille, forme="RECTANGLE", taille_y=None):
    d = bpy.data.lights.new(nom, "AREA")
    d.energy = energie
    d.color = couleur
    d.shape = forme
    d.size = taille
    if taille_y:
        d.size_y = taille_y
    o = bpy.data.objects.new(nom, d)
    sc.collection.objects.link(o)
    o.location = pos
    c = o.constraints.new("TRACK_TO")
    c.target = cible
    return o

lumiere("BoiteCle", 1400, (-4.0, -5.5, 4.5), (1.0, 0.94, 0.86), 3.0, "RECTANGLE", 4.0)
lumiere("ContreChaud", 900, (3.6, 2.6, 2.6), (1.0, 0.78, 0.52), 0.6, "RECTANGLE", 4.0)
lumiere("ContreFroid", 600, (-3.8, 2.4, 2.0), (0.55, 0.68, 1.0), 0.6, "RECTANGLE", 4.0)
lumiere("Douche", 500, (0, -0.5, 6.0), (1.0, 0.9, 0.78), 1.2, "DISK")

# Panneaux de reflet invisibles à la caméra (donnent les lignes brillantes sur l'or)
def panneau(nom, pos, rot, echelle, force):
    bpy.ops.mesh.primitive_plane_add(size=1, location=pos, rotation=rot)
    o = bpy.context.object
    o.scale = echelle
    ajouter_mat(o, emission(nom, (1.0, 0.95, 0.86), force))
    o.visible_camera = False
    o.visible_shadow = False
    return o

panneau("RefletFace", (2.5, -13, 2.4), (math.radians(90), 0, math.radians(8)), (10, 3.0, 1), 4.0)
balayage = panneau("Balayage", (0, -7, 1.2), (math.radians(90), 0, 0), (0.6, 7, 1), 7)
pilote(balayage, "location", 0, f"6*sin{T}")  # reflet qui glisse sur le N

# ---------- caméra ----------
cam_d = bpy.data.cameras.new("Camera")
cam_d.lens = 60
cam_d.dof.use_dof = True
cam_d.dof.focus_object = cible
cam_d.dof.aperture_fstop = 3.5
cam = bpy.data.objects.new("Camera", cam_d)
sc.collection.objects.link(cam)
cam.location = (1.7, -11.0, 0.75)
c = cam.constraints.new("TRACK_TO")
c.target = cible
sc.camera = cam

# ---------- rendu ----------
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8
sc.cycles.glossy_bounces = 6
sc.cycles.caustics_reflective = False
sc.cycles.caustics_refractive = False
sc.cycles.blur_glossy = 0.5
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.use_persistent_data = True

if MODE == "image":
    sc.frame_set(int(NB_IMAGES * 0.1))
    sc.cycles.samples = int(os.environ.get("ECHANTILLONS", "320"))
    sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 88
    sc.render.filepath = os.path.join(SITE, "images", "hero-3d.jpg")
    bpy.ops.render.render(write_still=True)
else:
    os.makedirs(os.path.join(SITE, "videos", "images"), exist_ok=True)
    sc.cycles.samples = int(os.environ.get("ECHANTILLONS", "32"))
    sc.cycles.seed = 7  # bruit fixe d'une image à l'autre (moins de scintillement)
    sc.render.resolution_x, sc.render.resolution_y = 960, 600
    sc.frame_start, sc.frame_end = 1, NB_IMAGES
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 92
    sc.render.filepath = os.path.join(SITE, "videos", "images", "f####")
    sc.render.use_overwrite = False  # reprise possible si interrompu
    bpy.ops.render.render(animation=True)
print("FINI")
