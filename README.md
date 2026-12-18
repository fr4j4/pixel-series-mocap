# pixel-series-mocap

Biblioteca de clips de movimiento ya procesados para los personajes del generador de personajes de
[pixel-series-studio](https://github.com/fr4j4/pixel-series-studio): captura de movimiento real y animaciones hechas a mano, horneadas al
esqueleto del generador y listas para reproducir en el motor, sin tocar las bases originales.

Cada clip lleva su fuente, licencia y atribución. Solo hay fuentes que permiten redistribuir lo derivado.

## Contenido

| Fuente | Licencia | Clips | Dónde |
|---|---|---|---|
| CMU Graphics Lab Motion Capture Database | Uso libre (no revender la base tal cual) | 2.546: 2.513 tomas de la base y 33 clips de selección (locomoción y combate) | git, [`clips/cmu/`](clips/cmu) |
| ACCAD Open Motion Project (Ohio State University) | CC BY 3.0 | 296 (Male 1, Male 2 y Female 1) | git, [`clips/accad/`](clips/accad) |
| Quaternius Universal Animation Library (Standard) | CC0 1.0 | 16 animaciones hechas a mano (no es captura) | git, [`clips/quaternius-ual1/`](clips/quaternius-ual1) |
| 100STYLE Dataset (Ian Mason) | CC BY 4.0 | 810 tomas: 100 estilos × 8 movimientos (caminar, correr, hacia atrás, de lado, idling y transiciones) | release `clips-100style-v1` (ver «Descargas a pedido») |

Licencias y atribuciones: [`LICENSES/ATTRIBUTION.md`](LICENSES/ATTRIBUTION.md). Lo que queda fuera y por qué, abajo. Las bases crudas (ASF/AMC, BVH, C3D)
y los videos no están en este repo.

## Estructura

```
catalogo.json              índice de todos los clips: id, fuente, grupo, toma, recorte, descripción, etiquetas, fps, bucle, avance, licencia, avisos
catalogo.csv               lo mismo en una tabla, para navegarlo en GitHub o en una hoja de cálculo
clips/<fuente>/…           los clips: <id>.json (selección) o <id>.json.gz (lotes); <id>_sitio.* es el mismo ciclo sin avance
  cmu/seleccion/           33 clips de locomoción y combate elegidos y recortados a mano (recetas/cmu/)
  cmu/sujeto-NN/           una carpeta por sujeto de CMU (mismo actor y tema); cada toma como <NN_MM>.json.gz
  accad/<Male1|Male2|Female1>_bvh/
  quaternius-ual1/
recetas/<fuente>/*.json    qué toma, qué tramo, velocidad, espejo… con que se horneó cada clip de selección (sin datos)
informes/<fuente>/*.json   calidad de cada clip: patinaje, costura del ciclo, grados recortados, avisos
externos/<fuente>.json     fuentes que no están en git sino en un release (campo `descarga`)
LICENSES/                  licencias y atribuciones
docs/FORMATO.md            formato del clip
herramientas/              construir_catalogo.py, hornear_lote.py y el registro de fuentes
```

## Cómo se usa

1. Busca el clip en `catalogo.json` o `catalogo.csv`: por `id`, `etiquetas` (en español) o `descripcion` (el texto original de la fuente, en inglés para CMU y 100STYLE).
2. Baja `clips/<fuente>/…/<id>.json[.gz]`, por ejemplo
   `https://raw.githubusercontent.com/<usuario>/pixel-series-mocap/main/clips/cmu/seleccion/caminar.json`. Un `.json.gz` es el mismo JSON con 4 decimales y gzip:
   `gzip.open` en Python o `zlib.gunzipSync` en Node.
3. Reprodúcelo con `motor/movimiento.js` de pixel-series-studio (`sampleClip`, `MotionPlayer`), o conviértelo a pista para personajes de bloques con `movimiento/bloques.mjs`.

Los clips son rotaciones locales por hueso del esqueleto de 53 huesos del generador de personajes, así que sirven en cualquier personaje del generador. Para otro
esqueleto hay que volver a hornear.

## Descargas a pedido (100STYLE)

100STYLE (810 tomas, 233 MB) va como assets del release [`clips-100style-v1`](../../releases/tag/clips-100style-v1): un `.tar` por estilo (`100style-<Estilo>.tar`) con sus 8 o más `.json.gz`.
`catalogo.json` lista cada toma con su campo `descarga` (la URL del asset que la contiene) y `archivo_en_asset` (su ruta dentro del `.tar`); `externos/100style.json` trae además los
assets con su tamaño. El motor puede bajar solo el estilo que necesite y guardarlo en caché. Mientras el repo sea privado, la descarga necesita un token con acceso al repo
(`gh release download clips-100style-v1 -p '100style-Aeroplane.tar' -R <usuario>/pixel-series-mocap`).

## Cómo se hicieron

Con `movimiento/hornear.py` de pixel-series-studio sobre un personaje del generador (plantilla `mateo`, 30.000 triángulos), con `herramientas/hornear_lote.py` para los lotes. Cada
clip pasa por el retarget con bisagras, pies fijos por IK, límites articulares y el validador del motor. Los avisos que queden están en `informes/` y en el campo `avisos` del catálogo
(patinaje de más de 5 mm, un pico aislado, una articulación ligeramente fuera de límite). Las tomas se hornean enteras, sin recorte, salvo la selección y 100STYLE.

- **CMU:** cada toma se orienta por la dirección de avance; las que casi no avanzan, por el pecho. La descripción es la del índice oficial de CMU; las tomas que el índice no describe llevan el título oficial de su sujeto.
- **ACCAD:** BVH de Male 1, Male 2 y Female 1. La descripción sale del catálogo en PDF de ACCAD; si no se pudo alinear con el nombre del archivo, se usa el nombre. Los 215 clips de Male 1 y Male 2 están horneados con el reposo calibrado de `movimiento/calibrar_accad.py` (pixel-series-studio, PR 112): la pose cero de esos dos esqueletos no es una T-pose y la primera versión salía con columna, cuello y piernas torcidos.
- **Quaternius:** animaciones hechas a mano, no captura; los ciclos de un solo cuadro de apoyo se usan enteros.
- **100STYLE:** cada toma se recorta al tramo útil de `Frame_Cuts.csv`, con un máximo de 20 s (las originales duran hasta 2 minutos).

### Tomas que no se pudieron hornear

Están en `fallidos` de `catalogo.json`: tres tomas de ACCAD con otro esqueleto (`Male2_B24_WalkToCrouch`, `Male2_C19_RunToJumpToWalk`, `Male2_C20_RunToPickupBox`: no tienen el hueso `ToSpine`)
y dos de CMU demasiado cortas (`90_10`, `121_10`).

## Fuentes que no están, y por qué

- **HDM05** (CC BY-SA 3.0 según su página): no se pudo verificar la licencia en la página oficial desde el servidor de horneado (responde 403). Si se confirma, iría en su propia carpeta bajo CC BY-SA 3.0, sin contagiar al resto.
- **Mixamo**: los archivos no son redistribuibles. Nunca va en este repo.
- **AMASS, LaFAN1 (CC BY-NC-ND), Bandai Namco, SFU**: solo investigación o no comercial.

## Regenerar y añadir

- Catálogo: `python3 herramientas/construir_catalogo.py`.
- Una fuente nueva: confirma que su licencia permite redistribuir lo derivado, añádela a `LICENSES/ATTRIBUTION.md` y a `herramientas/fuentes-registro.json`, hornea con `hornear_lote.py` a `clips/<fuente>/` y regenera el catálogo.
