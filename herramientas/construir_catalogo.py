#!/usr/bin/env python3
"""Reconstruye catalogo.json a partir de clips/<fuente>/*.json y recetas/<fuente>/*.json.

uso: python3 herramientas/construir_catalogo.py            (desde la raíz del repo)
Un clip «_sitio» es la versión sin avance de un ciclo y no tiene entrada propia: cuelga de su ciclo como `en_sitio`.
"""
import json, re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ETIQUETAS = {  # palabra del id -> etiqueta
    'caminar': 'caminar', 'trotar': 'trote', 'correr': 'correr', 'esprintar': 'esprint', 'arrancar': 'arranque', 'frenar': 'frenada',
    'frenado': 'frenada', 'giro': 'giro', 'retroceder': 'retroceso', 'patada': 'patada', 'salto': 'salto', 'caer': 'caída',
    'caida': 'caída', 'rodilla': 'rodilla', 'rodillas': 'rodilla', 'esquivar': 'esquiva', 'agacharse': 'agacharse', 'estocada': 'estocada',
    'esgrima': 'esgrima', 'guardia': 'guardia', 'lanzar': 'lanzamiento', 'lanzarse': 'caída', 'espera': 'espera', 'paso': 'paso lateral',
    'lateral': 'paso lateral', 'golpe': 'golpe', 'recibido': 'golpe recibido', 'muerte': 'muerte', 'rodar': 'voltereta', 'espada': 'espada',
    'formal': 'formal', 'agachado': 'agachado', 'directo': 'puño', 'cruzado': 'puño', 'q': 'quaternius', 'ataque': 'ataque', 'avanzar': 'avance', 'levantarse': 'levantarse', 'bajar': 'agacharse', 'arma': 'arma en mano',
}

def main():
    registro = json.loads((RAIZ / 'herramientas' / 'fuentes-registro.json').read_text())['sources']
    clips = []
    for receta in sorted((RAIZ / 'recetas').glob('*/*.json')):
        fuente, grupo = receta.parent.name, receta.stem
        spec = json.loads(receta.read_text())['clips']
        informe = json.loads((RAIZ / 'informes' / fuente / f'{grupo}.json').read_text())
        for cid, c in spec.items():
            archivo = RAIZ / 'clips' / fuente / f'{cid}.json'
            if not archivo.exists():
                raise SystemExit(f'falta {archivo}')
            d = json.loads(archivo.read_text())
            sitio = RAIZ / 'clips' / fuente / f'{cid}_sitio.json'
            etiquetas = sorted({grupo} | {ETIQUETAS[p] for p in re.split(r'[_]', cid) if p in ETIQUETAS}
                                | ({'ciclo'} if d['loop'] else {'toma única'}))
            clips.append({
                'id': cid, 'fuente': fuente, 'grupo': grupo,
                'origen': 'animación a mano' if fuente.startswith('quaternius') else 'captura de movimiento',
                'toma': c.get('animation') or c['file'], 'recorte': c.get('trim_s'), 'velocidad_mps': c.get('speed') or informe[cid].get('speed_mps'),
                'descripcion': c['description'], 'etiquetas': etiquetas,
                'fps': d['fps'], 'bucle': d['loop'], 'avance_m': d['avance_m'], 'duracion_s': d['duracion_s'], 'cuadros': len(d['frames']),
                'archivo': str(archivo.relative_to(RAIZ)), 'archivo_en_sitio': str(sitio.relative_to(RAIZ)) if sitio.exists() else None,
                'licencia': registro[fuente]['license'], 'atribucion': registro[fuente]['attribution'],
                'avisos': informe[cid].get('warnings', []),
            })
    salida = {'schema': 'pixel-series-mocap-catalogo', 'version': 1,
              'esqueleto': 'generador de personajes: 53 huesos humanoides, nombres tipo VRM/Unity, Y arriba, frente +Z, metros, 60 fps',
              'formato_clip': 'character-motion-clip v1 (ver docs/FORMATO.md)', 'total': len(clips), 'clips': clips}
    (RAIZ / 'catalogo.json').write_text(json.dumps(salida, ensure_ascii=False, indent=1) + '\n')
    print(len(clips), 'clips en catalogo.json')

if __name__ == '__main__':
    main()
