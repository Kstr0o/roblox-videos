"""Plan del lote semanal: qué proyectos de cola.json se renderizan y suben, y a qué hora se publica cada uno.
uso: python plan_lote.py cola.json            -> escribe en $GITHUB_OUTPUT proyectos, trozos (matrices) y plan
Un proyecto entra si su estado es "listo" (la sesión de guiones del martes lo deja así cuando el storyboard está bien).
Publicación: `por_dia` vídeos al día a las horas de `horas_utc`, empezando el día siguiente al último ya programado
(o mañana) y sin repetir hueco."""
import datetime as dt
import json
import os
import sys

cola = json.load(open(sys.argv[1], encoding='utf-8'))
cfg = cola.get('config', {})
horas = cfg.get('horas_utc', ['16:00'])[: cfg.get('por_dia', 1)]
trozos = int(cfg.get('trozos', 16))
maximo = int(cfg.get('max_por_lote', 7))
hoy = dt.datetime.now(dt.timezone.utc)

ocupados = {v['publicar'] for v in cola['videos'] if v.get('publicar') and v.get('estado') == 'subido'}
dia = max([dt.datetime.fromisoformat(p.replace('Z', '+00:00')) for p in ocupados] + [hoy]).date()
if dia <= hoy.date():
    dia = hoy.date()

def huecos():
    d = dia
    while True:
        for h in horas:
            hh, mm = map(int, h.split(':'))
            t = dt.datetime(d.year, d.month, d.day, hh, mm, tzinfo=dt.timezone.utc)
            if t > hoy + dt.timedelta(hours=8) and t.strftime('%Y-%m-%dT%H:%M:%SZ') not in ocupados:
                yield t.strftime('%Y-%m-%dT%H:%M:%SZ')
        d += dt.timedelta(days=1)

h = huecos()
plan = [{'proyecto': v['proyecto'], 'publicar': next(h)} for v in cola['videos'] if v.get('estado') == 'listo'][:maximo]
for p in plan:
    print(f"{p['proyecto']}: se publica {p['publicar']}")
if not plan:
    print('nada listo en cola.json')
out = os.environ.get('GITHUB_OUTPUT')
if out:
    with open(out, 'a') as f:
        f.write('hay=' + ('1' if plan else '0') + '\n')
        f.write('proyectos=' + json.dumps(plan) + '\n')
        f.write('trozos=' + json.dumps([{'proyecto': p['proyecto'], 'i': i, 'n': trozos} for p in plan for i in range(trozos)]) + '\n')
