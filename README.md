# pixel-series-mocap

Clips de captura de movimiento ya procesados para los personajes del generador de personajes de
[pixel-series-studio](https://github.com/fr4j4/pixel-series-studio): ciclos de locomoción y acciones de combate, listos para
reproducir en el motor sin tocar las bases originales.

Cada clip lleva su fuente, licencia y atribución. Solo hay fuentes que permiten redistribuir lo derivado.

## Contenido

| Fuente | Licencia | Clips | Carpeta |
|---|---|---|---|
| CMU Graphics Lab Motion Capture Database | Uso libre (no revender la base tal cual) | 33 (13 de locomoción, 20 de combate), más 5 versiones «en sitio» | [`clips/cmu/`](clips/cmu) |
| Quaternius Universal Animation Library (Standard) | CC0 1.0 | 16 animaciones hechas a mano (no es captura) | [`clips/quaternius-ual1/`](clips/quaternius-ual1) |

Las licencias y atribuciones están en [`LICENSES/ATTRIBUTION.md`](LICENSES/ATTRIBUTION.md). Quedan fuera, por licencia, Mixamo, AMASS, LaFAN1,
Bandai Namco y SFU. Las bases crudas (ASF/AMC, BVH) y los videos no están en este repo.

## Estructura

```
catalogo.json              índice de todos los clips: id, fuente, toma, recorte, descripción, etiquetas, fps, bucle, avance, licencia
clips/<fuente>/<id>.json   el clip en el formato del motor (docs/FORMATO.md); <id>_sitio.json es el mismo ciclo sin avance
recetas/<fuente>/*.json    qué toma, qué tramo, velocidad, espejo… con que se horneó cada clip (sin datos)
informes/<fuente>/*.json   métricas de calidad de cada clip: patinaje, costura del ciclo, grados recortados, avisos
LICENSES/ATTRIBUTION.md    licencia y atribución de cada fuente
docs/FORMATO.md            formato del clip
herramientas/              construir_catalogo.py y el registro de fuentes
```

## Cómo se usa

1. Busca el clip en `catalogo.json` (por `id`, `etiquetas` o `descripcion`).
2. Descarga `clips/<fuente>/<id>.json` (por ejemplo desde `https://raw.githubusercontent.com/<usuario>/pixel-series-mocap/main/clips/cmu/caminar.json`).
3. Reprodúcelo con `motor/movimiento.js` de pixel-series-studio (`sampleClip`, `MotionPlayer`), o conviértelo a pista para personajes de
   bloques con `movimiento/bloques.mjs`.

Los clips son rotaciones locales por hueso del esqueleto de 53 huesos que produce el generador de personajes, así que sirven en cualquier
personaje del generador. Para otro esqueleto hay que volver a hornear con las recetas.

## Cómo se hicieron

Con `movimiento/hornear.py` de pixel-series-studio sobre un personaje del generador (plantilla `mateo`, 30.000 triángulos), las recetas
de [`recetas/`](recetas) y las tomas originales de cada fuente. Cada clip pasa por el retarget con bisagras, pies fijos por IK, límites
articulares y el validador del motor. Los avisos que queden están en `informes/` y en el campo `avisos` del catálogo.

Para regenerar el catálogo tras añadir clips: `python3 herramientas/construir_catalogo.py`.

## Añadir una fuente

1. Confirma que su licencia permite redistribuir lo derivado, y añádela a `LICENSES/ATTRIBUTION.md`.
2. Pon sus clips en `clips/<fuente>/`, su receta en `recetas/<fuente>/` y su informe en `informes/<fuente>/`.
3. Registra la fuente en `herramientas/fuentes-registro.json` y regenera el catálogo.
