#!/usr/bin/env python3
"""Hornea por lotes todas las tomas de una fuente de la biblioteca con hornear.py de pixel-series-studio.

uso:  python3 herramientas/hornear_lote.py --estudio <pixel-series-studio> --glb personaje.glb --biblioteca <mocap> \
          --fuente cmu --indice indice_cmu.json --salida clips/cmu --trozo 0 --de 14

Cada toma sale como <salida>/sujeto-NN/<id>.json.gz (4 decimales). Una toma que falla queda en el informe del trozo con su error y no detiene el lote.
Si el archivo ya existe se salta, así que se puede cortar y reanudar. Las tomas que casi no avanzan se orientan por el pecho (`facing`).
"""
import argparse, json, re, sys, time
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument('--estudio', required=True); ap.add_argument('--glb', required=True); ap.add_argument('--biblioteca', required=True)
ap.add_argument('--fuente', default='cmu'); ap.add_argument('--indice'); ap.add_argument('--salida', required=True)
ap.add_argument('--informes', help='carpeta de informes (por defecto, <salida>/../../informes/<fuente>)')
ap.add_argument('--trozo', type=int, default=0); ap.add_argument('--de', type=int, default=1)
ap.add_argument('--solo', nargs='*')
ap.add_argument('--formato', default='cmu', choices=['cmu', 'bvh'], help='cmu: ASF/AMC; bvh: un BVH por toma')
ap.add_argument('--perfil', help='perfil de retarget para BVH (accad, 100style…)')
ap.add_argument('--sin-subcarpetas', action='store_true')
ap.add_argument('--fps-toma', type=float, default=60.0, help='fps de las tomas BVH, para convertir recortes en cuadros a segundos')
a = ap.parse_args()
sys.path.insert(0, str(Path(a.estudio) / 'movimiento')); sys.path.insert(0, str(Path(a.estudio) / 'movimiento' / 'lib'))
import hornear as H, retarget as RT, locomotion as L  # noqa: E402

reg = json.loads((Path(a.estudio) / 'movimiento' / 'fuentes.json').read_text())['sources'][a.fuente]
idx = json.loads(Path(a.indice).read_text()) if a.indice else {'tomas': {}, 'sujetos': {}}
datos = Path(a.biblioteca) / 'fuentes' / a.fuente / 'datos'
ext = '*.amc' if a.formato == 'cmu' else '*.bvh'
tomas = sorted(str(p.relative_to(datos)) for p in datos.rglob(ext))
if a.solo:
    tomas = [t for t in tomas if Path(t).stem in a.solo]
tomas = tomas[a.trozo::a.de]
out = Path(a.salida); out.mkdir(parents=True, exist_ok=True)
inf = Path(a.informes or out.parent.parent / 'informes' / a.fuente); inf.mkdir(parents=True, exist_ok=True)
tgt = RT.Target(a.glb)
informe = {}
t0 = time.time()
for n, f in enumerate(tomas):
    cid = Path(f).stem
    if a.formato == 'cmu':
        sub = out / ('sujeto-' + cid.split('_')[0].zfill(2)); sub.mkdir(exist_ok=True)  # una subcarpeta por sujeto (grupo de tomas del mismo actor y tema)
    else:
        sub = out / (Path(f).parent.name if str(Path(f).parent) != '.' else '.'); sub.mkdir(parents=True, exist_ok=True)
    if (sub / f'{cid}.json.gz').exists():
        continue
    if a.formato == 'cmu':
        suj = cid.split('_')[0].lstrip('0') or '0'
        desc = idx['tomas'].get(cid) or idx['sujetos'].get(suj, '')
        entry = dict(source=a.fuente, file=f, loop=False, description=desc)
    else:
        d = idx.get(cid) or {}
        desc = d.get('descripcion', '') if isinstance(d, dict) else str(d)
        entry = dict(source=a.fuente, file=f, format='bvh', profile=a.perfil, loop=False, description=desc)
        if isinstance(d, dict) and d.get('recorte_frames'):  # tramo útil de la toma (100STYLE: Frame_Cuts.csv); los cuadros son de la toma a su fps
            entry['trim_s'] = [x / a.fps_toma for x in d['recorte_frames']]
    try:
        src, _ = H.load_source(entry, a.biblioteca)
        root = next(iter(src.pos))
        p = src.pos[root][:, [0, 2]]
        viaja = float(((p[-1] - p[0]) ** 2).sum() ** .5)
        entry['heading'] = 'all' if viaja > 0.6 else 'facing'
        clip, info = H.bake_clip(tgt, entry, a.biblioteca, 60.0)
        meta = dict(id=cid, personaje=Path(a.glb).stem, fuente=reg['name'], licencia=reg['license'], atribucion=reg.get('attribution', ''),
                    toma=f, descripcion=desc, velocidad_mps=info['speed_mps'], metodo='mocap→retarget mundial con bisagras, pies por IK, límites articulares',
                    generador='movimiento/hornear.py')
        H.write_clip(sub / cid, L.to_json(clip, meta), True, 4)
        informe[cid] = info
    except Exception as e:  # noqa: BLE001
        informe[cid] = dict(error=f'{type(e).__name__}: {e}')
    if n % 20 == 0:
        print(f'[{a.trozo}/{a.de}] {n + 1}/{len(tomas)}  {time.time() - t0:.0f}s', flush=True)
        (inf / f'lote-{a.trozo:02d}.json').write_text(json.dumps(informe, ensure_ascii=False))
(inf / f'lote-{a.trozo:02d}.json').write_text(json.dumps(informe, ensure_ascii=False))
print(f'[{a.trozo}/{a.de}] fin: {len(informe)} tomas, {sum("error" in v for v in informe.values())} con error, {time.time() - t0:.0f}s')
