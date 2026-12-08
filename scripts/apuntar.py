"""Apunta en cola.json lo que ha subido el lote. uso: python apuntar.py cola.json <carpeta con resultado_*.json>
Cada resultado es {"proyecto", "id", "publicar"} (o {"proyecto", "error"})."""
import glob
import json
import os
import sys

ruta, carpeta = sys.argv[1:3]
cola = json.load(open(ruta, encoding='utf-8'))
por = {v['proyecto']: v for v in cola['videos']}
for f in glob.glob(os.path.join(carpeta, '**', 'resultado_*.json'), recursive=True):
    r = json.load(open(f, encoding='utf-8'))
    v = por.get(r['proyecto'])
    if not v:
        continue
    if r.get('id'):
        v.update(estado='subido', id=r['id'], publicar=r['publicar'])
        print(f"{r['proyecto']}: subido {r['id']} para {r['publicar']}")
    else:
        v['ultimo_error'] = r.get('error', 'desconocido')
        print(f"{r['proyecto']}: NO subido ({v['ultimo_error']})")
json.dump(cola, open(ruta, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
