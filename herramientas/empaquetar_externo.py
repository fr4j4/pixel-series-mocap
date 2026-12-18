#!/usr/bin/env python3
"""Empaqueta una fuente grande para un release de GitHub: un .tar por grupo (por estilo en 100STYLE) y su índice en externos/<fuente>.json.

uso: python3 herramientas/empaquetar_externo.py --fuente 100style --clips <carpeta con <grupo>/<id>.json.gz> --informes <carpeta> \
        --indice <indice_100style.json> --etiqueta clips-100style-v1 --repo fr4j4/pixel-series-mocap --salida /ruta/assets
Los .tar llevan los .json.gz tal cual (ya están comprimidos). El índice de externos/ lista cada clip con el asset que lo contiene.
"""
import argparse, gzip, json, shutil, tarfile
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument('--fuente', required=True); ap.add_argument('--clips', required=True); ap.add_argument('--informes', required=True)
ap.add_argument('--indice', required=True); ap.add_argument('--etiqueta', required=True); ap.add_argument('--repo', required=True)
ap.add_argument('--salida', required=True)
a = ap.parse_args()
raiz = Path(__file__).resolve().parent.parent
reg = json.loads((raiz / 'herramientas' / 'fuentes-registro.json').read_text())['sources'][a.fuente]
idx = json.loads(Path(a.indice).read_text())
informes = {}
for f in sorted(Path(a.informes).glob('*.json')):
    informes.update(json.loads(f.read_text()))
salida = Path(a.salida); salida.mkdir(parents=True, exist_ok=True)
base = f'https://github.com/{a.repo}/releases/download/{a.etiqueta}'
assets, clips = [], []
for grupo in sorted(p for p in Path(a.clips).iterdir() if p.is_dir()):
    tar = salida / f'{a.fuente}-{grupo.name}.tar'
    with tarfile.open(tar, 'w') as t:
        for f in sorted(grupo.glob('*.json.gz')):
            t.add(f, arcname=f'{grupo.name}/{f.name}')
    assets.append({'archivo': tar.name, 'bytes': tar.stat().st_size, 'descarga': f'{base}/{tar.name}', 'grupo': grupo.name})
    for f in sorted(grupo.glob('*.json.gz')):
        cid = f.name[:-8]
        d = json.loads(gzip.open(f, 'rt', encoding='utf8').read()); i = idx.get(cid, {}); inf = informes.get(cid, {})
        clips.append({'id': cid, 'fuente': a.fuente, 'grupo': grupo.name, 'origen': 'captura de movimiento', 'toma': d['meta'].get('toma'),
                      'recorte_frames': i.get('recorte_frames'), 'recorte_original_frames': i.get('recorte_original_frames'),
                      'descripcion': i.get('descripcion', ''), 'estilo': i.get('estilo'), 'movimiento': i.get('movimiento'),
                      'fps': d['fps'], 'bucle': d['loop'], 'avance_m': d['avance_m'], 'duracion_s': d['duracion_s'], 'cuadros': len(d['frames']),
                      'archivo_en_asset': f'{grupo.name}/{f.name}', 'asset': tar.name,
                      'licencia': reg['license'], 'atribucion': reg['attribution'], 'avisos': inf.get('warnings', [])})
(raiz / 'externos').mkdir(exist_ok=True)
(raiz / 'externos' / f'{a.fuente}.json').write_text(json.dumps({
    'fuente': a.fuente, 'nombre': reg['name'], 'licencia': reg['license'], 'atribucion': reg['attribution'], 'release': a.etiqueta,
    'repo': a.repo, 'nota': 'cada asset es un .tar con los .json.gz de un grupo; el clip está en archivo_en_asset', 'assets': assets, 'clips': clips,
}, ensure_ascii=False, separators=(',', ':')) + '\n')
print(len(assets), 'assets', len(clips), 'clips', sum(x['bytes'] for x in assets) // 1_000_000, 'MB')
