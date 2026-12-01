# Reexporta Rise.mu en METROS REALES (como los props de ASET) sin tocar el atlas.
# - restaura las UVs originales de "Rise (Artemis II).blend"
# - empaqueta las UVs en el atlas RiseAtlas (mismo LAYOUT que el atlas ya generado)
# - deja UN solo material (KSP/Diffuse + _MainTex = RiseAtlas)
# - hornea la escala 0.1 y la transformada del objeto en la malla
# - exporta Rise.mu a las dos carpetas
import bpy
import os

BLEND = r"C:\Users\angel\Desktop\Modelos Y Animaciones En Blender\Rise (Artemis II) (Para KSP).blend"
ORIG = r"C:\Users\angel\Desktop\Modelos Y Animaciones En Blender\Rise (Artemis II).blend"
DIRS = [
    r"C:\Users\angel\Desktop\agente\RiseFromArtemisII\Props\Rise",
    r"C:\Program Files\Epic Games\KerbalSpaceProgram\English\GameData\RiseFromArtemisII\Props\Rise",
]
TEXNAME = "RiseAtlas"
SCALE = 0.1   # el modelo esta modelado 10x mas grande que la realidad

# mismo mapeo que genero RiseAtlas.png
LAYOUT = {
    0: (0.00, 0.60, 0.00, 1.00),   # capucha / mapamundi
    1: (0.60, 1.00, 0.00, 0.50),   # visera
    2: (0.60, 1.00, 0.50, 1.00),   # cara / cabeza
}

bpy.ops.wm.open_mainfile(filepath=BLEND)
t = bpy.data.objects["Rise"]
me = t.data


def find_orig(prefix, nfaces):
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith(prefix) and len(o.data.polygons) == nfaces:
            return o
    with bpy.data.libraries.load(ORIG, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith(prefix)]
    for o in dst.objects:
        if o and o.type == "MESH" and len(o.data.polygons) == nfaces:
            return o
    raise RuntimeError("no encontrado " + prefix)


# --- 1) UVs originales ---
g = find_orig("Gorra De Rise", 7424)
s = find_orig("Sphere.001", 512)
gm, sm = g.data, s.data
while len(me.uv_layers) > 0:
    me.uv_layers.remove(me.uv_layers[0])
layers = [me.uv_layers.new(name=u.name) for u in gm.uv_layers]
for fi in range(len(gm.polygons)):
    tp, gp = me.polygons[fi], gm.polygons[fi]
    for k in range(tp.loop_total):
        tli, gli = tp.loop_start + k, gp.loop_start + k
        for li, gl in enumerate(gm.uv_layers):
            layers[li].data[tli].uv = gl.data[gli].uv
soff = len(gm.polygons)
for fi in range(len(sm.polygons)):
    tp, sp = me.polygons[soff + fi], sm.polygons[fi]
    for k in range(tp.loop_total):
        tli, sli = tp.loop_start + k, sp.loop_start + k
        uv0 = sm.uv_layers[0].data[sli].uv
        for li in range(len(layers)):
            layers[li].data[tli].uv = uv0
me.uv_layers.active = layers[0]
for i, lay in enumerate(layers):
    lay.active_render = (i == 0)
me.update()
print("UV:", [u.name for u in me.uv_layers])

# --- 2) empaquetar UVs en las zonas del atlas ---
uv = me.uv_layers.active
for poly in me.polygons:
    r = LAYOUT.get(poly.material_index)
    if not r:
        continue
    r0, r1, r2, r3 = r
    for li in poly.loop_indices:
        c = uv.data[li].uv
        c.x = r0 + c.x * (r1 - r0)
        c.y = r2 + c.y * (r3 - r2)
me.update()

# --- 3) UN SOLO material ---
mat = bpy.data.materials.new(TEXNAME)
mat.use_nodes = True
mp = mat.mumatprop
mp.shaderName = "KSP/Diffuse"
cols = mp.color.properties
while len(cols) > 0:
    cols.remove(0)
ci = cols.add()
ci.name = "_Color"
ci.value = (1.0, 1.0, 1.0, 1.0)
props = mp.texture.properties
while len(props) > 0:
    props.remove(0)
it = props.add()
it.name = "_MainTex"
it.tex = TEXNAME
it.type = False
it.scale = (1.0, 1.0)
it.offset = (0.0, 0.0)

for p in me.polygons:
    p.material_index = 0
me.materials.clear()
me.materials.append(mat)
print("MATERIALES:", [m.name for m in me.materials])

# --- 4) escalar a metros y hornear la transformada en la malla ---
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
for o in list(bpy.context.selected_objects):
    o.select_set(False)
t.select_set(True)
bpy.context.view_layer.objects.active = t
# Solo la escala: la rotacion/posicion las escribe el exportador en la
# transformada raiz del .mu (hornearlas tambien las duplicaria y giraba el modelo).
t.scale = (SCALE, SCALE, SCALE)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
t.location = (t.location[0] * SCALE, t.location[1] * SCALE, t.location[2] * SCALE)
print("TRANSFORM -> loc=%s rot=%s scale=%s"
      % (tuple(round(v, 5) for v in t.location),
         tuple(round(v, 5) for v in t.rotation_euler),
         tuple(round(v, 5) for v in t.scale)))

xs = [v.co.x for v in me.vertices]
ys = [v.co.y for v in me.vertices]
zs = [v.co.z for v in me.vertices]
print("TAMANO (m): X %.3f  Y %.3f  Z %.3f   centro (%.3f, %.3f, %.3f)"
      % (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs),
         (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2))

# --- 5) capa de Unity ---
# El .mu guarda tag+layer por objeto. Con layer 0 (Default) la camara de IVA no
# dibuja el prop: se ve desde fuera mirando por la ventana, pero no en la vista
# interna. Los props de ASET usan layer 20 ("Internal Space").
LAYER = 20


def set_layer(ob):
    ob.muproperties.layer = LAYER
    for c in ob.children:
        set_layer(c)


set_layer(t)
print("LAYER:", t.muproperties.layer, "| tag:", t.muproperties.tag)

# --- 6) exportar ---
for d in DIRS:
    p = os.path.join(d, "Rise.mu")
    bpy.ops.export_object.ksp_mu(filepath=p, check_existing=False)
    print("MU:", p, os.path.getsize(p), "bytes")
print("FIN")
