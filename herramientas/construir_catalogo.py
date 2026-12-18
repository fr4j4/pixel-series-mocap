#!/usr/bin/env python3
"""Reconstruye catalogo.json a partir de clips/<fuente>/**/<id>.json[.gz], recetas/, informes/ y los índices oficiales.

uso: python3 herramientas/construir_catalogo.py            (desde la raíz del repo)

- `clips/<fuente>/…/<id>.json[.gz]`: cada clip; sus datos (toma, descripción, licencia) vienen de su `meta`.
- `<id>_sitio.*`: el mismo ciclo sin avance; no tiene entrada propia, cuelga de su ciclo como `archivo_en_sitio`.
- `informes/<fuente>/*.json`: calidad de cada clip (patinaje, costura, avisos), de `hornear.py`.
- `recetas/<fuente>/*.json`: para los clips de selección, qué toma y qué recorte se usó.
- `externos/<fuente>.json`: fuentes cuyos clips no están en git sino en un release (campo `descarga`).
Las etiquetas salen de la descripción original (en inglés para CMU) con el diccionario ETIQUETAS.
"""
import gzip, json, re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ETIQUETAS = {  # palabra o fragmento de la descripción -> etiqueta en español
    'walk': 'caminar', 'caminar': 'caminar', 'run': 'correr', 'jog': 'correr', 'correr': 'correr', 'sprint': 'esprint', 'jump': 'salto', 'hop': 'salto',
    'leap': 'salto', 'skip': 'saltito', 'turn': 'giro', 'veer': 'giro', 'stop': 'frenada', 'start': 'arranque', 'kick': 'patada', 'punch': 'puñetazo',
    'jab': 'puñetazo', 'hook': 'puñetazo', 'block': 'bloqueo', 'dodge': 'esquiva', 'fight': 'pelea', 'boxing': 'boxeo', 'martial': 'artes marciales',
    'karate': 'artes marciales', 'sword': 'espada', 'fencing': 'esgrima', 'lunge': 'estocada', 'crouch': 'agachado', 'squat': 'agachado', 'crawl': 'gateo',
    'climb': 'trepar', 'hang': 'colgarse', 'swing': 'balanceo', 'stand': 'de pie', 'idle': 'espera', 'sit': 'sentarse', 'lie': 'acostarse', 'lay': 'acostarse',
    'fall': 'caída', 'get up': 'levantarse', 'dance': 'baile', 'ballet': 'baile', 'salsa': 'baile', 'cartwheel': 'acrobacia', 'flip': 'acrobacia',
    'handspring': 'acrobacia', 'gymnast': 'gimnasia', 'basketball': 'baloncesto', 'soccer': 'fútbol', 'golf': 'golf', 'tennis': 'raqueta', 'racquet': 'raqueta',
    'frisbee': 'frisbi', 'throw': 'lanzamiento', 'catch': 'atrapar', 'pick up': 'recoger', 'lift': 'levantar peso', 'carry': 'cargar', 'push': 'empujar',
    'pull': 'tirar', 'wave': 'saludo', 'bow': 'reverencia', 'shake': 'saludo', 'hug': 'abrazo', 'drink': 'beber', 'eat': 'comer', 'talk': 'hablar',
    'laugh': 'risa', 'stretch': 'estiramiento', 'exercise': 'ejercicio', 'yoga': 'yoga', 'pantomime': 'pantomima', 'gesture': 'gesto', 'expression': 'expresión',
    'angry': 'enojo', 'happy': 'alegría', 'sad': 'tristeza', 'scared': 'miedo', 'tired': 'cansancio', 'drunk': 'ebrio', 'backward': 'hacia atrás',
    'sidestep': 'paso lateral', 'side step': 'paso lateral', 'stairs': 'escaleras', 'step': 'escalón', 'box': 'caja', 'ball': 'pelota', 'two subjects': 'dos personas',
    'terrain': 'terreno irregular', 'obstacle': 'obstáculos', 'balance': 'equilibrio', 'slow': 'lento', 'fast': 'rápido', 'sneak': 'sigilo', 'march': 'marcha',
    'limp': 'cojera', 'zombie': 'zombi', 'robot': 'robot', 'monkey': 'mono', 'stoop': 'encorvado', 'strut': 'pavoneo', 'swagger': 'pavoneo', 'dog': 'perro',
}
ORIGEN = {'quaternius-ual1': 'animación a mano'}


def abrir(f):
    return json.loads((gzip.open(f, 'rt', encoding='utf8') if f.suffix == '.gz' else open(f, encoding='utf8')).read())


def etiquetar(texto, extra):
    t = ' ' + re.sub(r'([a-z])([A-Z])', r'\1 \2', texto).lower().replace('_', ' ') + ' '
    out = {v for k, v in ETIQUETAS.items() if re.search(r'(?<![a-z])' + re.escape(k), t)}
    return sorted(out | set(extra))


def main():
    registro = json.loads((RAIZ / 'herramientas' / 'fuentes-registro.json').read_text())['sources']
    informes = {}
    for f in sorted((RAIZ / 'informes').glob('*/*.json')):
        for cid, v in json.loads(f.read_text()).items():
            informes.setdefault((f.parent.name, cid), v)
    recetas = {}
    for f in sorted((RAIZ / 'recetas').glob('*/*.json')):
        for cid, c in json.loads(f.read_text())['clips'].items():
            recetas[(f.parent.name, cid)] = (f.stem, c)
    clips = []
    for fuente_dir in sorted((RAIZ / 'clips').iterdir()):
        fuente = fuente_dir.name
        reg = registro[fuente.split('@')[0]] if fuente in registro else registro[fuente]
        archivos = sorted(p for p in fuente_dir.rglob('*') if p.name.endswith(('.json', '.json.gz')))
        por_id = {}
        for p in archivos:
            por_id[re.sub(r'\.json(\.gz)?$', '', p.name)] = p
        for cid, p in por_id.items():
            if cid.endswith('_sitio') and cid[:-6] in por_id:
                continue
            d = abrir(p)
            m = d.get('meta', {})
            sitio = por_id.get(cid + '_sitio')
            rec = recetas.get((fuente, cid))
            inf = informes.get((fuente, cid), {})
            grupo = rec[0] if rec else p.parent.name
            desc = (rec[1].get('description') if rec else None) or m.get('descripcion', '')
            toma = (rec[1].get('animation') or rec[1]['file']) if rec else m.get('toma')
            extra = {grupo if rec else None} - {None}
            extra |= {'ciclo'} if d['loop'] else {'toma única'}
            clips.append({
                'id': cid, 'fuente': fuente, 'grupo': grupo, 'origen': ORIGEN.get(fuente, 'captura de movimiento'),
                'toma': toma, 'recorte': rec[1].get('trim_s') if rec else None, 'descripcion': desc,
                'etiquetas': etiquetar(f'{desc} {cid if rec else ""}', extra), 'fps': d['fps'], 'bucle': d['loop'], 'avance_m': d['avance_m'],
                'duracion_s': d['duracion_s'], 'cuadros': len(d['frames']), 'archivo': str(p.relative_to(RAIZ)),
                'archivo_en_sitio': str(sitio.relative_to(RAIZ)) if sitio else None,
                'licencia': reg['license'], 'atribucion': reg['attribution'], 'avisos': inf.get('warnings', []),
                **({'error_horneado': inf['error']} if 'error' in inf else {}),
            })
    existentes = {(c['fuente'], c['id']) for c in clips}
    fallidos = [{'fuente': f, 'id': cid, 'error': v['error']} for (f, cid), v in sorted(informes.items()) if 'error' in v and (f, cid) not in existentes]
    externos = []
    for f in sorted((RAIZ / 'externos').glob('*.json')) if (RAIZ / 'externos').exists() else []:
        ext = json.loads(f.read_text())
        url = {a['archivo']: a['descarga'] for a in ext['assets']}
        for c in ext['clips']:  # los clips externos entran al catálogo con su `descarga` (el asset del release que los contiene)
            clips.append({**{k: v for k, v in c.items() if k != 'asset'}, 'archivo': None, 'archivo_en_sitio': None, 'descarga': url[c['asset']],
                          'etiquetas': etiquetar(c['descripcion'], {'toma única'} if not c['bucle'] else {'ciclo'}, ), 'avisos': c['avisos']})
        externos.append({k: v for k, v in ext.items() if k != 'clips'})
    salida = {'schema': 'pixel-series-mocap-catalogo', 'version': 2,
              'esqueleto': 'generador de personajes: 53 huesos humanoides, nombres tipo VRM/Unity, Y arriba, frente +Z, metros, 60 fps',
              'formato_clip': 'character-motion-clip v1 (ver docs/FORMATO.md); los .json.gz son el mismo JSON con 4 decimales y gzip',
              'total': len(clips), 'por_fuente': {k: sum(c['fuente'] == k for c in clips) for k in sorted({c['fuente'] for c in clips})},
              'clips': clips, 'externos': externos, 'fallidos': fallidos}
    (RAIZ / 'catalogo.json').write_text(json.dumps(salida, ensure_ascii=False, separators=(',', ':')) + '\n')
    import csv
    with open(RAIZ / 'catalogo.csv', 'w', newline='', encoding='utf8') as f:  # para navegarlo en GitHub o una hoja de cálculo
        w = csv.writer(f)
        w.writerow(['id', 'fuente', 'grupo', 'descripcion', 'etiquetas', 'duracion_s', 'bucle', 'avance_m', 'archivo'])
        for c in clips:
            w.writerow([c['id'], c['fuente'], c['grupo'], c['descripcion'], ';'.join(c['etiquetas']), c['duracion_s'], c['bucle'], c['avance_m'], c['archivo'] or c['descarga']])
    print(len(clips), 'clips en catalogo.json', salida['por_fuente'], f'{len(fallidos)} tomas fallidas')


if __name__ == '__main__':
    main()
