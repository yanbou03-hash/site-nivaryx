# Assemble videos/images/f0001.jpg… en videos/hero-3d.mp4 (H.264, sans son), avec le monteur de Blender.
# Lancer : blender.exe -b -P assembler_video.py
import bpy, os

ICI = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(ICI)
DOSSIER = os.path.join(SITE, "videos", "images")
images = sorted(f for f in os.listdir(DOSSIER) if f.startswith("f") and f.endswith(".jpg"))
assert images, "aucune image"

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 960, 600
sc.render.fps = 24
sc.frame_start, sc.frame_end = 1, len(images)
se = sc.sequence_editor_create()
pistes = getattr(se, "strips", None) or se.sequences
s = pistes.new_image("rendu", os.path.join(DOSSIER, images[0]), 1, 1)
for f in images[1:]:
    s.elements.append(f)

ims = sc.render.image_settings
if hasattr(ims, "media_type"):
    ims.media_type = "VIDEO"
ims.file_format = "FFMPEG"
ff = sc.render.ffmpeg
ff.format = "MPEG4"
ff.codec = "H264"
ff.constant_rate_factor = "HIGH"
ff.ffmpeg_preset = "BEST"
ff.gopsize = 24
ff.audio_codec = "NONE"
sc.view_settings.view_transform = "Standard"  # les images sont déjà étalonnées
sc.render.filepath = os.path.join(SITE, "videos", "hero-3d.mp4")
sc.render.use_file_extension = False
bpy.ops.render.render(animation=True)
print("FINI", len(images), "images")
