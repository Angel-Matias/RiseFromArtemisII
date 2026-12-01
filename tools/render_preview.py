# ---------------------------------------------------------------------------
# render_preview.py  -  renders de verificacion de UVs/texturas, sin abrir la UI
#
# Uso (PowerShell / CMD):
#   & 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe' --background ^
#     --python "C:\Users\angel\Desktop\agente\render_preview.py"
#
# Salida: C:\Users\angel\Desktop\agente\preview\{front,back,left,right,top,iso}.png
#
# Que hace:
#   1. abre el .blend del prop
#   2. restaura las UVs originales (copia loop por loop desde el .blend base)
#   3. rehace los materiales como Image Texture + Principled (para poder verlos)
#   4. monta camara ORTOGRAFICA automatica desde la bounding box
#   5. renderiza con Workbench en modo TEXTURE (rapido, sin luces)
# ---------------------------------------------------------------------------
import bpy
import os
from mathutils import Vector

# ----------------------------- CONFIG --------------------------------------
BLEND = r"C:\Users\angel\Desktop\Modelos Y Animaciones En Blender\Rise (Artemis II) (Para KSP).blend"
ORIG  = r"C:\Users\angel\Desktop\Modelos Y Animaciones En Blender\Rise (Artemis II).blend"
OUT   = r"C:\Users\angel\Desktop\agente\preview"
OBJ   = "Rise"

# material -> nombre de la imagen que debe mostrar
TEX = {0: "RiseGorra1", 1: "RiseGorra2", 2: "Rise"}

# objetos originales que aportan las UVs: (prefijo, numero de caras)
UV_SOURCES = [("Gorra De Rise", 7424), ("Sphere.001", 512)]

RES = 640
ORTHO_MARGIN = 1.15
# ---------------------------------------------------------------------------

os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
t = bpy.data.objects[OBJ]
me = t.data


def find_orig(prefix, nfaces):
    """Devuelve el objeto original: ya importado en el blend o lo appendea."""
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith(prefix) and len(o.data.polygons) == nfaces:
            return o
    with bpy.data.libraries.load(ORIG, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith(prefix)]
    for o in dst.objects:
        if o and o.type == "MESH" and len(o.data.polygons) == nfaces:
            return o
    raise RuntimeError("no encontrado: " + prefix)


# --- 1) restaurar UVs: se copian por indice de cara y de loop -----------------
srcs = [find_orig(p, n) for p, n in UV_SOURCES]
total = sum(len(s.data.polygons) for s in srcs)
if total != len(me.polygons):
    raise RuntimeError("caras no coinciden: %d vs %d" % (total, len(me.polygons)))

while len(me.uv_layers) > 0:
    me.uv_layers.remove(me.uv_layers[0])
layers = [me.uv_layers.new(name=u.name) for u in srcs[0].data.uv_layers]

face_off = 0
for s in srcs:
    sm = s.data
    for fi in range(len(sm.polygons)):
        tp, sp = me.polygons[face_off + fi], sm.polygons[fi]
        for k in range(tp.loop_total):
            tli, sli = tp.loop_start + k, sp.loop_start + k
            # el primer objeto trae N capas; los siguientes solo 1 -> se replica
            for li in range(len(layers)):
                src_li = li if li < len(sm.uv_layers) else 0
                layers[li].data[tli].uv = sm.uv_layers[src_li].data[sli].uv
    face_off += len(sm.polygons)

me.uv_layers.active = layers[0]
for i, lay in enumerate(layers):
    lay.active_render = (i == 0)
me.update()
print("UV:", [u.name for u in me.uv_layers])


# --- 2) materiales de preview ----------------------------------------------
for i, mat in enumerate(me.materials):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    img = nt.nodes.new("ShaderNodeTexImage")
    uvn = nt.nodes.new("ShaderNodeUVMap")
    uvn.uv_map = me.uv_layers.active.name
    img.image = bpy.data.images.get(TEX.get(i, ""))
    nt.links.new(uvn.outputs["UV"], img.inputs["Vector"])
    nt.links.new(img.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    print("MAT %d %-12s -> %s %s" % (i, mat.name, TEX.get(i),
          tuple(img.image.size) if img.image else "FALTA"))


# --- 3) camara ortografica automatica --------------------------------------
coords = [t.matrix_world @ Vector(c) for c in t.bound_box]
center = sum(coords, Vector()) / 8.0
size = max(max(c[i] for c in coords) - min(c[i] for c in coords) for i in range(3))

cam_data = bpy.data.cameras.new("PrevCam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = size * ORTHO_MARGIN
cam = bpy.data.objects.new("PrevCam", cam_data)
bpy.context.scene.collection.objects.link(cam)
bpy.context.scene.camera = cam


# --- 4) Workbench + TEXTURE: muestra la textura plana, sin luces -----------
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "TEXTURE"   # <-- la clave
sc.display.shading.show_shadows = False
sc.display.shading.show_cavity = False
sc.render.resolution_x = RES
sc.render.resolution_y = RES
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"

VIEWS = {
    "front": (0, -1, 0),
    "back": (0, 1, 0),
    "left": (-1, 0, 0),
    "right": (1, 0, 0),
    "top": (0, 0, 1),
    "iso": (-0.8, -1, 0.6),
}
for name, d in VIEWS.items():
    cam.location = center + Vector(d).normalized() * size * 3.0
    # mirar siempre al centro: -Z de la camara apunta al objetivo
    cam.rotation_euler = (cam.location - center).to_track_quat("Z", "Y").to_euler()
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDER:", sc.render.filepath)
print("FIN")
