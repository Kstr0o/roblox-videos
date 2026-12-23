"""Voz del narrador del canal (elegida por el dueño el 23/12 para TODOS los vídeos): Qwen3-TTS clonando una referencia
que NO está en el repo (es público): llega por los secretos VOZ_REF_1 y VOZ_REF_2, o en local por voz/privada/ref.wav y
ref.txt (en .gitignore). Su ritmo, sus pausas y su tono son los suyos: no se acelera ni se sube de tono después. Cada trozo se "escucha" antes de aceptarlo (norma del dueño):
se generan hasta TOMAS versiones y se queda la mejor según
  - transcripción con faster-whisper igual al texto (sin palabras rotas, saltos ni bugs),
  - ritmo de la voz (3,3-5,6 palabras/s),
  - sin huecos largos dentro,
  - final que cae en afirmaciones y sube en preguntas.
Las frases muy cortas ("The janitor's.") van en el mismo trozo que la anterior para que la entonación tenga contexto,
pero nunca se juntan frases de párrafos distintos ni se corta en abreviaturas ("Mrs. Pell").
16/12 (el dueño oyó fallos de entonación en el lote): además se escucha CADA FRASE del trozo con los tiempos de palabra:
  - frases pegadas (sin respiro entre una y otra: "We would have in the morning"),
  - cortes en mitad de frase ("the sea keeps its... count"),
  - afirmaciones que suben al final aunque estén en mitad del trozo.
Deja un informe <salida>_escucha.json con lo que se oyó en cada trozo."""
import json, os, re
import numpy as np, soundfile as sf

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOMAS, BUENA = 4, 0.15
PAUSA, PAUSA_PARRAFO = 0.05, 0.1  # segundos entre trozos (más los bordes de _recortar: la voz elegida respira ~0,13 s)
PAUSA_FRASE = 0.05  # entre frases dentro de un trozo
LARGO = 34  # palabras por trozo: con varias frases seguidas la entonación sale natural (23/12; antes casi frase a frase)
_ABREV = re.compile(r'\b(Mr|Mrs|Ms|Dr|St|Mt|Jr|Sr|vs)\.$')


def frases_de(parrafo):
    frases = []
    # 22/12: la frase también acaba en comillas (morning." That), salvo si sigue en minúscula ("Are you okay?" he yelled)
    for f in re.split(r'(?:(?<=[.!?…])|(?<=[.!?…]["”]))\s+(?![a-z])', parrafo.strip()):
        if frases and _ABREV.search(frases[-1]):
            frases[-1] += ' ' + f            # "Mrs." no acaba la frase
        elif f.strip():
            frases.append(f.strip())
    return frases


def trozos_de(texto, con_parrafo=False):
    """Trozos de voz. Con con_parrafo=True devuelve también si cada trozo empieza párrafo (pausa más larga)."""
    tr, nuevo = [], []
    for parrafo in re.split(r'\n\s*\n', texto.strip()):
        primero = True
        for f in frases_de(parrafo):
            if not primero and len((tr[-1] + ' ' + f).split()) <= LARGO:
                tr[-1] += ' ' + f
            else:
                tr.append(f); nuevo.append(primero)
            primero = False
    return list(zip(tr, nuevo)) if con_parrafo else tr


_U = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
_D = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()


def _numero(n):
    """Cifras en palabras (whisper escribe "900,000" donde el guion dice "nine hundred thousand")."""
    if n < 20:
        return _U[n]
    if n < 100:
        return _D[n // 10] + ('' if n % 10 == 0 else ' ' + _U[n % 10])
    if n < 1000:
        return _U[n // 100] + ' hundred' + ('' if n % 100 == 0 else ' ' + _numero(n % 100))
    for base, nombre in ((10 ** 9, 'billion'), (10 ** 6, 'million'), (1000, 'thousand')):
        if n >= base:
            return _numero(n // base) + ' ' + nombre + ('' if n % base == 0 else ' ' + _numero(n % base))


def _palabras(t):
    t = re.sub(r'\d[\d,]*', lambda m: ' ' + _numero(int(m.group().replace(',', ''))) + ' ', t)
    return re.findall(r"[a-z]+", t.lower().replace('’', "'").replace("'", '').replace('-', ' '))


def _f0(y, sr):
    fr, hop, v = int(0.04 * sr), int(0.01 * sr), []
    for i in range(0, len(y) - fr, hop):
        x = y[i:i + fr]
        if np.sqrt(np.mean(x ** 2)) < 0.02:
            v.append(0); continue
        c = np.correlate(x, x, 'full')[fr - 1:]
        lo, hi = int(sr / 450), int(sr / 70)
        k = lo + int(np.argmax(c[lo:hi]))
        v.append(sr / k if c[k] > 0.4 * c[0] else 0)
    return np.array(v)


def pausa_real(y, sr, a, b):
    """Silencio más largo (s) entre el final aproximado de una palabra (a) y el inicio de la siguiente (b), medido en el
    audio: whisper alarga cada palabra hasta la siguiente y sus tiempos casi nunca dejan hueco aunque se oiga la pausa."""
    i0, i1 = max(0, int((a - 0.3) * sr)), min(len(y), int((b + 0.3) * sr))
    v = y[i0:i1]; w = int(sr * 0.02)
    if len(v) < w * 2: return 0.0
    e = np.sqrt(np.mean(v[:len(v) // w * w].reshape(-1, w) ** 2, axis=1))
    voz = np.percentile(np.abs(y), 99) + 1e-6
    largo = mx = 0
    for x in e:
        largo = largo + 1 if x < voz * 0.03 else 0; mx = max(mx, largo)
    return mx * 0.02


def _tiempos(texto, pal):
    """Tiempos (inicio, fin) de cada palabra del guion según whisper (None si no se oyó), si acaba frase y si lleva coma."""
    import difflib
    frases = frases_de(texto)
    guion, fin_frase, frases_texto = [], [], []
    for f in frases:
        ws = _palabras(f)
        guion += ws; fin_frase += [False] * (len(ws) - 1) + [True]
        crudas = [x for x in f.split() if _palabras(x)]
        frases_texto += crudas if len(crudas) == len(ws) else [''] * len(ws)
    oidas = [(_palabras(p.word), p.start, p.end) for p in pal]
    plano = [(w, a, b) for ws, a, b in oidas for w in ws]
    t = [None] * len(guion)
    for tag, i0, i1, j0, j1 in difflib.SequenceMatcher(None, guion, [w for w, _, _ in plano], autojunk=False).get_opcodes():
        if tag == 'equal':
            for k in range(i1 - i0): t[i0 + k] = plano[j0 + k][1:]
    return frases, guion, t, fin_frase, [bool(re.search(r'[,;:—–-]$', x)) for x in frases_texto]


def _sube(y, sr):
    """Cuánto sube el tono al final (últimos 15 % de tramos con voz frente a la mediana)."""
    p = _f0(y, sr); vo = np.where(p > 0)[0]
    return float(np.median(p[vo[-max(1, int(len(vo) * 0.15)):]]) / np.median(p[vo])) if len(vo) > 20 else 1.0


def _frases_oidas(texto, pal, y, sr):
    """Mira cada frase del trozo con los tiempos de palabra de whisper. Devuelve (penalización, avisos)."""
    frases, guion, t, fin_frase, coma = _tiempos(texto, pal)
    pen, avisos = 0.0, []
    for i in range(len(guion) - 1):
        if t[i] is None or t[i + 1] is None: continue
        hueco = pausa_real(y, sr, t[i][1], t[i + 1][0])
        if fin_frase[i] and hueco < 0.06:
            pen += 0.6; avisos.append(f'frases pegadas: "{guion[i]} | {guion[i + 1]}"')
        elif not fin_frase[i] and not coma[i] and hueco > 0.35:
            pen += 0.6; avisos.append(f'corte en mitad de frase: "{guion[i]} ... {guion[i + 1]}" ({hueco:.2f} s)')
    # final de cada afirmación: el tono de su última palabra no debe subir sobre el de la frase
    p = _f0(y, sr); ini = 0
    for f in frases:
        n = len(_palabras(f)); idx = [k for k in range(ini, ini + n) if t[k] is not None]; ini += n
        if not idx or f.rstrip().endswith('?'): continue
        a, b = t[idx[0]][0], t[idx[-1]][1]; ua = t[idx[-1]][0]
        fr = lambda x: int(x / 0.01)
        todo, ult = p[fr(a):fr(b)], p[fr(ua):fr(b)]
        todo, ult = todo[todo > 0], ult[ult > 0]
        if len(todo) > 20 and len(ult) > 4 and np.median(ult) / np.median(todo) > 1.12:
            pen += 0.5; avisos.append(f'afirmación que sube al final: "{f[-40:]}"')
    return pen, avisos


def _silencio(y, sr, a, b):
    """(inicio, fin) en muestras del silencio más largo entre a-0,3 s y b+0,3 s (mismo criterio que pausa_real)."""
    i0, i1 = max(0, int((a - 0.3) * sr)), min(len(y), int((b + 0.3) * sr))
    w = int(sr * 0.02); n = (i1 - i0) // w
    if n < 2: return i0, i0
    e = np.sqrt(np.mean(y[i0:i0 + n * w].reshape(-1, w) ** 2, axis=1))
    voz = np.percentile(np.abs(y), 99) + 1e-6
    mejor, ini = (0, 0), None
    for k, x in enumerate(list(e) + [1e9]):
        if x < voz * 0.03:
            ini = k if ini is None else ini
        elif ini is not None:
            if k - ini > mejor[1] - mejor[0]: mejor = (ini, k)
            ini = None
    return i0 + mejor[0] * w, i0 + mejor[1] * w


def _recortar(y, sr):
    nz = np.where(np.abs(y) > 0.01)[0]
    return y[max(0, nz[0] - int(sr * 0.06)):nz[-1] + int(sr * 0.06)] if len(nz) else y


def _oir(w, y, sr):
    y16 = np.interp(np.arange(0, len(y), sr / 16000), np.arange(len(y)), y).astype(np.float32)
    return [p for s in w.transcribe(y16, language='en', beam_size=5, word_timestamps=True)[0] for p in (s.words or [])]


def bajar_final(z, sr):
    """17/12 ("Nothing left." y "Not even round." salían como pregunta en todas las tomas): la última palabra se dice
    más grave y un poco más lenta, como cae una afirmación. Se remuestrea el tramo final:
    baja el tono en la misma proporción que lo alarga, sin cambiar nada más."""
    r = min(1.4, _sube(z, sr))
    # desde donde empieza lo que mide _sube (el último 15 % de tramos con voz), en el punto más callado de los 0,15 s
    # de antes; no desde el último respiro, que en "left" es el cierre de la "t" y solo bajaba la "t" (17/12)
    p = _f0(z, sr); vo = np.where(p > 0)[0]
    if len(vo) <= 20:
        return z
    hop = int(0.01 * sr); a = vo[-max(1, int(len(vo) * 0.15))] * hop
    e = [np.sqrt(np.mean(z[k:k + hop] ** 2)) for k in range(max(0, a - int(0.15 * sr)), a + 1, hop)]
    ini = max(0, a - int(0.15 * sr)) + int(np.argmin(e)) * hop
    cola = z[ini:]
    n = int(len(cola) * r)
    nueva = np.interp(np.linspace(0, len(cola) - 1, n), np.arange(len(cola)), cola).astype(np.float32)
    return np.concatenate([z[:ini], nueva])


def pulir(w, y, sr, texto, rehacer=None):
    """17/12 (el dueño oyó en los vídeos rehechos finales que suben, "Dad went as... pale" y "Clouds. Blue." pegado):
    se parte la toma elegida en frases por el punto más callado entre una y otra y se vuelve a montar:
      - cada frase separada de la siguiente por PAUSA_FRASE de silencio (nunca pegadas),
      - los silencios de más de 0,12 s en mitad de frase (sin coma) se quedan en 0,06 s,
      - si una afirmación sube al final, se dice esa frase sola (rehacer) y se usa la toma que no sube."""
    frases, guion, t, fin, coma = _tiempos(texto, _oir(w, y, sr))
    # cortes entre frases (solo donde whisper oyó las dos palabras de alrededor)
    cortes, i0 = [], 0
    limites = [i for i in range(len(guion) - 1) if fin[i]]
    if rehacer and len(frases) > 1 and any(t[i] is None or t[i + 1] is None for i in limites):
        # whisper no oyó bien dónde acaba una frase ("Clouds. Blue." -> "Cloud's blue"): no se puede cortar por ahí,
        # así que el trozo se dice frase a frase y se junta con su pausa
        sueltas = [rehacer(f) for f in frases]
        if all(x is not None for x in sueltas):
            return np.concatenate([x for f, o in zip(frases, sueltas) for x in (pulir(w, o[3], sr, f), np.zeros(int(sr * PAUSA_FRASE), dtype=np.float32))][:-1])
    for nf, i in enumerate(limites):
        if t[i] is None or t[i + 1] is None:
            continue
        a, b = int((t[i][1] - 0.1) * sr), int((t[i + 1][0] + 0.1) * sr)
        fr = int(sr * 0.01); e = [np.sqrt(np.mean(y[k:k + fr] ** 2)) for k in range(max(0, a), max(a + fr, b), fr)]
        cortes.append((max(0, a) + int(np.argmin(e)) * fr, nf + 1, i + 1))
    trozos, ini_s, ini_f, ini_w = [], 0, 0, 0
    for c, nf, iw in cortes + [(len(y), len(frases), len(guion))]:
        trozos.append([y[ini_s:c], ini_s, ' '.join(frases[ini_f:nf]), list(range(ini_w, iw))])
        ini_s, ini_f, ini_w = c, nf, iw
    piezas = []
    for z, off, txt, ws in trozos:
        # silencios largos en mitad de frase, de atrás adelante para no mover los tiempos que quedan por mirar
        for i in reversed(ws[:-1]):
            if fin[i] or coma[i] or t[i] is None or t[i + 1] is None:
                continue
            s0, s1 = _silencio(z, sr, t[i][1] - off / sr, t[i + 1][0] - off / sr)
            if s1 - s0 > 0.12 * sr:
                quita = s1 - s0 - int(0.06 * sr); m = s0 + int(0.03 * sr)
                z = np.concatenate([z[:m], z[m + quita:]])
        z = _recortar(z, sr)
        if rehacer and len(frases_de(txt)) == 1 and not txt.rstrip().endswith('?') and _sube(z, sr) > 1.12:
            otra = rehacer(txt)
            if otra is not None and otra[2]['wer'] <= 0.1 and _sube(otra[3], sr) < _sube(z, sr):
                z = pulir(w, otra[3], sr, txt)
        if not txt.rstrip().endswith('?') and _sube(z, sr) > 1.12:
            z = bajar_final(z, sr)
        piezas.append(z)
    return np.concatenate([x for p in piezas for x in (p, np.zeros(int(sr * PAUSA_FRASE), dtype=np.float32))][:-1])


def _nota(w, y, sr, texto):
    y16 = np.interp(np.arange(0, len(y), sr / 16000), np.arange(len(y)), y).astype(np.float32)
    segs = list(w.transcribe(y16, language='en', beam_size=5, word_timestamps=True)[0])
    oido = ' '.join(s.text for s in segs)
    a, b = _palabras(texto), _palabras(oido)
    d = np.zeros((len(a) + 1, len(b) + 1)); d[:, 0] = range(len(a) + 1); d[0, :] = range(len(b) + 1)
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (a[i - 1] != b[j - 1]))
    wer = d[-1, -1] / max(1, len(a))
    if ''.join(a) == ''.join(b):
        wer = 0.0  # "streetlights" / "street lights": mismas letras, solo cambia dónde corta whisper
    pps = len(a) / (len(y) / sr)
    ritmo = max(0, 3.3 - pps) + max(0, pps - 5.6)
    e = [np.sqrt(np.mean(y[i:i + int(sr * 0.05)] ** 2)) for i in range(0, len(y), int(sr * 0.05))]
    h = mx = 0
    for v in e:
        h = h + 1 if v < 0.01 else 0; mx = max(mx, h)
    p = _f0(y, sr); vo = np.where(p > 0)[0]; final = 0.0
    if len(vo) > 20:
        sube = np.median(p[vo[-int(len(vo) * 0.15):]]) / np.median(p[vo])
        final = max(0, sube - 1.05) * 4 if not texto.rstrip().endswith('?') else max(0, 1.0 - sube) * 2
    frases, avisos = _frases_oidas(texto, [p for s in segs for p in (s.words or [])], y, sr)
    # 23/12 ("I really did." se quedó en "I really"): si no se oye la última palabra, el trozo se repite
    comida = 0.5 if a and b and a[-1] != b[-1] and ''.join(a)[-2:] != ''.join(b)[-2:] else 0
    nota = wer * 5 + ritmo + max(0, mx * 0.05 - 0.6) + final + frases + comida
    return nota, {'oido': oido.strip(), 'wer': round(wer, 2), 'pal_s': round(pps, 2), 'hueco_max': round(mx * 0.05, 2), 'final': round(final, 2), 'avisos': avisos}


def referencia():
    """(wav, texto) de la voz del canal: voz/privada/ en local; en Actions, los secretos (un tar.gz con ref.ogg y ref.txt
    en base64, partido en dos). Sin referencia se para: nunca se narra con otra voz sin querer."""
    d = os.path.join(RAIZ, 'voz', 'privada')
    if not os.path.exists(os.path.join(d, 'ref.wav')):
        b = ''.join(os.environ.get(f'VOZ_REF_{k}', '').strip() for k in (1, 2))
        if not b:
            raise SystemExit('voz: falta la referencia del narrador (secretos VOZ_REF_1 y VOZ_REF_2 o voz/privada/ref.wav)')
        import base64, io, subprocess, tarfile
        os.makedirs(d, exist_ok=True)
        with tarfile.open(fileobj=io.BytesIO(base64.b64decode(b))) as t:
            for n in ('ref.ogg', 'ref.txt'):
                open(os.path.join(d, n), 'wb').write(t.extractfile(n).read())
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(d, 'ref.ogg'), '-ac', '1', '-ar', '24000', os.path.join(d, 'ref.wav')], check=True)
    return os.path.join(d, 'ref.wav'), open(os.path.join(d, 'ref.txt'), encoding='utf-8').read().strip()


def narrar(texto, salida):
    """Escribe salida (wav 44,1 kHz mono). Devuelve (segundos, informe). Lanza excepción si algo falla."""
    import subprocess, torch
    ref_wav, ref_txt = referencia()
    from qwen_tts import Qwen3TTSModel
    from faster_whisper import WhisperModel
    torch.set_num_threads(os.cpu_count() or 4)
    m = Qwen3TTSModel.from_pretrained(os.environ.get('QWEN_DIR') or 'Qwen/Qwen3-TTS-12Hz-1.7B-Base',
                                      **(dict(device_map='cuda:0', dtype=torch.bfloat16) if torch.cuda.is_available() else dict(device_map='cpu', dtype=torch.float32)))
    prompt = m.create_voice_clone_prompt(ref_audio=ref_wav, ref_text=ref_txt)
    w = WhisperModel('small.en', device='cpu', compute_type='int8')
    partes, informe, sr = [], [], None
    def toma(t, k):
        torch.manual_seed(7 + 101 * k)
        wavs, sr_ = m.generate_voice_clone(text=t, language='English', voice_clone_prompt=prompt)
        y = np.asarray(wavs[0], dtype=np.float32).squeeze()
        nz = np.where(np.abs(y) > 0.01)[0]
        if len(nz):
            y = y[max(0, nz[0] - int(sr_ * 0.06)):nz[-1] + int(sr_ * 0.06)]
        return y, sr_

    def mejor_de(t, tomas, base=0):
        mejor = None
        for k in range(base, base + tomas):
            y, sr_ = toma(t, k)
            nota, info = _nota(w, y, sr_, t)
            if mejor is None or nota < mejor[0]:
                mejor = (nota, k, info, y)
            if nota < BUENA:
                break
        return mejor, sr_

    def decir(t, base=0):
        """Mejor toma de un trozo, ya pulida: (nota, toma, info, audio)."""
        mejor, sr = mejor_de(t, TOMAS, base)
        frases = frases_de(t)
        if mejor[0] >= 1 and len(frases) > 1:
            # 16/12: frases muy cortas juntas ("Theo. Just one.", "Clouds. Blue.") salen pegadas en todas las tomas:
            # se dice cada frase por separado y se juntan con su pausa
            sueltas = [mejor_de(f, 3)[0][3] for f in frases]
            y = np.concatenate([x for f in sueltas for x in (f, np.zeros(int(sr * PAUSA), dtype=np.float32))][:-1])
            nota, info = _nota(w, y, sr, t)
            if nota < mejor[0]:
                mejor = (nota, 'por frases', info, y)
        y = pulir(w, mejor[3], sr, t, lambda f: mejor_de(f, 3)[0])
        if not t.rstrip().endswith('?') and _sube(y, sr) > 1.1:
            # el final del trozo sube frente al tono de todo el trozo (lo que mide la escucha), aunque la frase sola no
            y = bajar_final(y, sr)
        nota, info = _nota(w, y, sr, t)
        return (nota, mejor[1], info, y), sr

    for i, (t, parrafo) in enumerate(trozos_de(texto, con_parrafo=True)):
        mejor, sr = decir(t)
        # 23/12 (paper-planes y giant-rocks se pararon): los fallos cuentan ya pulidos. Si queda alguno, dos intentos más con
        # tomas nuevas y, si sigue, el trozo partido en dos por la frase del medio
        for base in (TOMAS, 2 * TOMAS):
            if mejor[0] < 0.4: break
            otra, sr = decir(t, base)
            if otra[0] < mejor[0]: mejor = otra
        frases = frases_de(t)
        if mejor[0] >= 0.4 and len(frases) > 1:
            m2 = len(frases) // 2
            mitades = [decir(' '.join(x))[0] for x in (frases[:m2], frases[m2:])]
            y = np.concatenate([mitades[0][3], np.zeros(int(sr * PAUSA), dtype=np.float32), mitades[1][3]])
            nota, info = _nota(w, y, sr, t)
            if nota < mejor[0]: mejor = (nota, 'en dos', info, y)
        informe.append({'trozo': i, 'texto': t, 'toma': mejor[1], 'nota': round(mejor[0], 2), **mejor[2]})
        print(f"  escucha {i}: toma {mejor[1]} nota {mejor[0]:.2f} oído: {mejor[2]['oido'][:70]} | wer {mejor[2]['wer']} pal/s {mejor[2]['pal_s']} hueco {mejor[2]['hueco_max']} final {mejor[2]['final']} {mejor[2]['avisos']}", flush=True)
        if i: partes.append(np.zeros(int(sr * (PAUSA_PARRAFO if parrafo else PAUSA)), dtype=np.float32))
        partes.append(mejor[3])
    tmp = salida.replace('.wav', '_n.wav')
    sf.write(tmp, np.concatenate(partes), sr)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-ac', '1', '-ar', '44100', salida], check=True)
    os.remove(tmp)
    json.dump(informe, open(salida.replace('.wav', '_escucha.json'), 'w'), indent=1, ensure_ascii=False)
    malos = [x for x in informe if x['nota'] >= 1]
    print(f"voz: narrador, {len(informe)} trozos escuchados, {len(malos)} dudosos: {[x['trozo'] for x in malos]}", flush=True)
    return len(np.concatenate(partes)) / sr, informe
