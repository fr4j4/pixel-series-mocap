# Formato del clip (`character-motion-clip` v1)

```json
{
  "schema": "character-motion-clip", "version": 1,
  "fps": 60, "loop": true, "en_sitio": false, "avance_m": 1.31, "duracion_s": 1.15,
  "huesos": ["Hips", "Spine", "..."],
  "meta": {"id": "caminar", "fuente": "...", "licencia": "...", "atribucion": "...", "toma": "16_47.amc", "descripcion": "...", "velocidad_mps": 1.3},
  "frames": [{"hips": [x, y, z], "q": {"LeftUpperLeg": [x, y, z, w]}, "contactos": {"L": 1, "R": 0}, "fase": 0.25}]
}
```

- Ejes: Y arriba, frente +Z, izquierda +X, metros. 60 fps.
- `q`: rotación **local** del nodo del GLB, igual que `bone.quaternion` en three.js, como `[x, y, z, w]`. Los huesos ausentes están en reposo.
- `hips`: traslación del nodo `Hips` en metros.
- `loop`: el cuadro que sigue al último es el primero con la cadera adelantada en `avance_m`.
- `en_sitio`: el ciclo sin avance (los archivos `<id>_sitio.json`), para cintas de correr o para que el motor mueva el personaje.
- `contactos`: pie plantado (tobillo o bola) en cada cuadro. `fase`: 0 a 1 por zancada (0 cuando apoya el pie izquierdo), para encadenar ciclos en el mismo punto del paso.
- `meta.fuente`, `meta.licencia` y `meta.atribucion` viajan con cada clip.

La especificación completa, con el pipeline de horneado y el reproductor, está en el `movimiento/README.md` de pixel-series-studio.

## Archivos `.json.gz`

Los clips de lote se guardan como `<id>.json.gz`: el mismo JSON, con todos los números a 4 decimales y comprimido con gzip. Al descomprimirlo es un clip idéntico en estructura a los `.json` de la selección. Las tomas de lote no son ciclos (`loop: false`); `fase` y `contactos` valen igual.
