"""Deja en privado y sin fecha la versión vieja de un vídeo rehecho (no lo borra: se puede recuperar).
uso: python quitar_viejo.py cola.json <proyecto> [<proyecto> ...]
Solo la toca si la nueva (`id`) está en YouTube, procesada y programada para la hora de cola.json. Usa YT_CLIENT_ID,
YT_CLIENT_SECRET y YT_TOKEN_4NQ1N."""
import json
import os
import sys

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

cola = {v['proyecto']: v for v in json.load(open(sys.argv[1], encoding='utf-8'))['videos']}
yt = build('youtube', 'v3', credentials=Credentials(None, refresh_token=os.environ['YT_TOKEN_4NQ1N'], client_id=os.environ['YT_CLIENT_ID'],
                                                    client_secret=os.environ['YT_CLIENT_SECRET'], token_uri='https://oauth2.googleapis.com/token'))
mal = 0
for p in sys.argv[2:]:
    v = cola[p]; nuevo, viejo = v.get('id'), v.get('id_viejo')
    if not nuevo or not viejo or nuevo == viejo or v.get('estado') != 'subido':
        print(f'{p}: no hay versión nueva subida, no toco nada'); mal = 1; continue
    r = {x['id']: x for x in yt.videos().list(part='status,snippet,contentDetails', id=f'{nuevo},{viejo}').execute()['items']}
    n, o = r.get(nuevo), r.get(viejo)
    hora = (n or {}).get('status', {}).get('publishAt', '')
    if not n or n['status'].get('uploadStatus') != 'processed' or hora[:16] != v['publicar'][:16]:
        print(f'{p}: la nueva ({nuevo}) no está procesada y programada ({(n or {}).get("status")}), no toco la vieja'); mal = 1; continue
    if not o:
        print(f'{p}: la vieja ({viejo}) ya no existe'); continue
    if o['status']['privacyStatus'] == 'public':
        print(f'{p}: la vieja ({viejo}) ya es pública, no la toco'); mal = 1; continue
    st = {k: o['status'][k] for k in ('license', 'embeddable', 'publicStatsViewable', 'selfDeclaredMadeForKids', 'containsSyntheticMedia') if k in o['status']}
    yt.videos().update(part='status', body={'id': viejo, 'status': {**st, 'privacyStatus': 'private'}}).execute()
    s = yt.videos().list(part='status', id=viejo).execute()['items'][0]['status']
    ok = s['privacyStatus'] == 'private' and not s.get('publishAt'); mal |= not ok
    print(f'{p}: nueva {nuevo} programada {hora}; vieja {viejo} {"en privado sin fecha" if ok else "SIGUE PROGRAMADA: " + str(s)}')
sys.exit(mal)
