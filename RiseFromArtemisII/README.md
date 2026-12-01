# "Rise" the ZGI from Artemis II - Cabin Prop for FreeIva

Peluche de cabina (IVA) agarrable para Kerbal Space Program 1.12.

Modelo: **Rise**, el *Zero Gravity Indicator* (ZGI) de **Artemis II** — el peluche
con gorra cuyo diseno fue propuesto por un nino y elegido para la mision.
En la vida real su trabajo es flotar dentro de la cabina para mostrar cuando la
nave entra en gravedad cero. Aqui hace lo mismo: con FreeIva se puede agarrar,
soltar y dejar flotando.

---

## Descarga

- **Release de GitHub** (recomendado):
  [releases/latest](https://github.com/Angel-Matias/RiseFromArtemisII/releases/latest)
  → descarga `RiseFromArtemisII-<version>.zip`.
- **CKAN**: cuando el mod este en el indice, aparece como
  **"Rise" the ZGI from Artemis II - Cabin Prop for FreeIva**.

---

## Requisitos

- **KSP 1.12.x**
- **FreeIva** — necesario. Es el que aporta el modulo `PhysicalProp`: sin el, el
  prop se ve pero **no se puede agarrar**. El nombre del mod lo dice.
- **ModuleManager** (para el `:NEEDS[FreeIva]` y el parche de colocación)

---

## Instalacion

### Desde el zip de la release

1. Descomprime `RiseFromArtemisII-<version>.zip`.
2. Veras una carpeta `GameData`. Copiala (o su contenido) en la raiz de KSP:
   `KerbalSpaceProgram/GameData/RiseFromArtemisII/...`
   Si ya tienes una carpeta `GameData`, basta con meter `RiseFromArtemisII`
   dentro de ella.
3. Reinicia KSP.

El zip lleva la carpeta `GameData` para que quede claro donde va: todo lo que
necesita el mod va dentro de `GameData/RiseFromArtemisII`.

### Manual (desde el repo)

1. Copia la carpeta `RiseFromArtemisII` dentro de `KerbalSpaceProgram/GameData/`.
2. El modelo y su textura ya vienen incluidos:
   - `Props/Rise/Rise.mu`
   - `Props/Rise/RiseAtlas.png`
3. Coloca el prop en una cabina (ver abajo).
4. Reinicia KSP.

---

## Texturas

El modelo usa **una sola textura** (`RiseAtlas.png`, 2048×2048) para los tres
materiales, con las partes en zonas separadas del atlas:

| Parte | Zona del atlas |
|---|---|
| Capucha / globo (mapamundi) | izquierda (U 0.00–0.60) |
| Visera | abajo-derecha (U 0.60–1.00, V 0.00–0.50) |
| Cara / cabeza | arriba-derecha (U 0.60–1.00, V 0.50–1.00) |

Se hace así a propósito: un solo material y un solo submesh evitan los problemas
de reparto de texturas entre materiales al importar en KSP.


---

## Colocar el prop en las cabinas

`Patches/RisePlacement.cfg` **ya esta activo** y coloca el peluche en **57
`INTERNAL`s**: todas las cabinas `mk1/mk2/mk3` stock, y sus variantes
`DE_IVAExtension`, `KSA`, `MAS` y `RPM` (las que cambia el selector de IVA).
La lista se genero escaneando los `INTERNAL` reales de esta instalacion.

```cfg
@INTERNAL[Mk1-3]
{
    PROP
    {
        name = Rise_ZGI
        position = 0.35, 0.2, 0
        rotation = 0, 180, 0
        scale = 1, 1, 1
    }
}
```

| Campo | Que es |
|---|---|
| `position` | metros dentro de la cabina (X, Y, Z) |
| `rotation` | grados (X, Y, Z) |
| `scale` | tamano; `1` es el tamano real (25 cm) |

### Tamano: igual que los props de ASET

El modelo esta **modelado en metros**, igual que los props de ASET, asi que se
coloca con `scale = 1` como ellos (sus `BigBag`/`MediumBag`/`CrewManual` van a
`1,1,1`). Para comparar, los props de ASET miden:

| Prop ASET | Tamano del modelo |
|---|---|
| `BigBag` | 0.276 x 0.288 x 0.442 m |
| `MediumBag` | 0.270 x 0.125 x 0.222 m |
| `CrewManual01` | 0.202 x 0.345 x 0.042 m |
| **Rise** | **0.278 x 0.252 x 0.219 m** |

La posicion inicial (`0.35, 0.2, 0`) sale del hueco donde ASET coloca su
`ASET_RecoveryBeacon` en el mk1 pod (`0.386, 0.200, 0.004`), metido 3 cm hacia
dentro para que el peluche no toque la pared. La `rotation = 0, 180, 0` gira la
cara (que en el modelo mira a +X) hacia el centro de la cabina.

**Si sale muy grande o muy chico:** cambia `scale` en el bloque de esa cabina
(`0.8` mas chico, `1.2` mas grande).

**Si no lo ves en alguna cabina:** cambia `position` en ese bloque, de 0.1 en
0.1 (por ejemplo `0, 0.55, -0.3`). Cada cabina tiene el origen en un sitio
distinto, asi que una posicion universal no puede ser perfecta en todas.

---

## Exportar el modelo desde Blender (io_object_mu)

Checklist que evita los errores clasicos:

1. **Shader**: `KSP/Diffuse` en el panel **Mu Shader** → `shaderName`.
2. **Textura en el nodo** `_MainTex` (para verlo en Blender).
3. **Textura tambien en Mu Shader → Textures → `_MainTex`** (esto es lo que se
   exporta al `.mu`). Si solo pones una de las dos, en KSP sale sin textura.
4. **Vertex colors en blanco**: si el material usa `Vertex Color`, sin atributo de
   color el resultado es **negro**. Crea uno y pintalo blanco.
5. **Export Mu** → `Props/Rise/Rise.mu`.

### Bug de io_object_mu con varios materiales

La version del addon `io_object_mu` usada para exportar tiene un fallo en
`export_mu/mesh.py` → `build_submeshes()`: mete **todas** las caras en **un unico
submesh**. En el `.mu` el reparto de texturas va por submesh, asi que KSP acaba
aplicando **una sola textura a todo el modelo**.

Por eso este prop usa **un solo material + atlas**: no depende de ese reparto.
Si algun dia quieres varios materiales, parchea la funcion para agrupar por
`tri.material_index`:

```python
def build_submeshes(mesh):
    submeshes = [[] for _ in range(len(mesh.materials))]
    for i, tri in enumerate(mesh.loop_triangles):
        submeshes[tri.material_index].append(i)
    return submeshes
```


---

## Notas honestas

- El prop **no tiene funcion**: solo se agarra, se suelta y hace ruido al caer.
- Probado en KSP 1.12.5 (Epic) con FreeIva 0.2.20, junto a ASET, DE_IVAExtension,
  KSA, MAS y RPM.
- `RiseFromArtemisII.version` y `.netkan` apuntan a este repositorio de GitHub;
  si cambias de Angel-Matias u organizacion hay que actualizar esas URLs.


---

## Publicar una version nueva (mantenedor)

1. Cambia `VERSION` en `RiseFromArtemisII.version`.
2. `git commit -am "release: X.Y.Z"` y `git push`.
3. `git tag vX.Y.Z` y `git push origin vX.Y.Z`.
4. GitHub Actions crea `RiseFromArtemisII-X.Y.Z.zip` y publica la release con
   ese zip adjunto. Si el tag no coincide con `.version`, el workflow falla a
   proposito (asi no se publica un zip con la version equivocada).

Para generar el mismo zip en local sin tocar GitHub:

```
powershell -ExecutionPolicy Bypass -File tools\make_zip.ps1
```

---

## Licencia

MIT. Ver `LICENSE.txt`.
