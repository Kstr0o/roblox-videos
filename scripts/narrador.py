"""Voz del narrador del canal (elegida por el dueño el 15/12): Qwen3-TTS clonando voz/narrador.wav, que es una voz
diseñada con Qwen VoiceDesign (no copia a nadie). Cada trozo se "escucha" antes de aceptarlo (norma del dueño):
se generan hasta TOMAS versiones y se queda la mejor según
  - transcripción con faster-whisper igual al texto (sin palabras rotas, saltos ni bugs),
  - ritmo normal (2,2-3,6 palabras/s antes de acelerar),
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
TOMAS, BUENA = 6, 0.15
PAUSA, PAUSA_PARRAFO = 0.24, 0.36  # segundos entre trozos (antes de acelerar)
_ABREV = re.compile(r'\b(Mr|Mrs|Ms|Dr|St|Mt|Jr|Sr|vs)\.$')


def frases_de(parrafo):
    frases = []
    for f in re.split(r'(?<=[.!?…])\s+', parrafo.strip()):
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
            if not primero and (len(f.split()) <= 4 or len(tr[-1].split()) <= 4) and len((tr[-1] + ' ' + f).split()) <= 22:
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


def _frases_oidas(texto, pal, y, sr):
    """Mira cada frase del trozo con los tiempos de palabra de whisper. Devuelve (penalización, avisos)."""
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
    pen, avisos = 0.0, []
    for i in range(len(guion) - 1):
        if t[i] is None or t[i + 1] is None: continue
        hueco = pausa_real(y, sr, t[i][1], t[i + 1][0])
        if fin_frase[i] and hueco < 0.1:  # antes de acelerar: tras x1,3 quedan unos 0,075 s
            pen += 0.6; avisos.append(f'frases pegadas: "{guion[i]} | {guion[i + 1]}"')
        elif not fin_frase[i] and not re.search(r'[,;:—–-]$', frases_texto[i]) and hueco > 0.35:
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
    ritmo = max(0, 2.2 - pps) + max(0, pps - 3.6)
    e = [np.sqrt(np.mean(y[i:i + int(sr * 0.05)] ** 2)) for i in range(0, len(y), int(sr * 0.05))]
    h = mx = 0
    for v in e:
        h = h + 1 if v < 0.01 else 0; mx = max(mx, h)
    p = _f0(y, sr); vo = np.where(p > 0)[0]; final = 0.0
    if len(vo) > 20:
        sube = np.median(p[vo[-int(len(vo) * 0.15):]]) / np.median(p[vo])
        final = max(0, sube - 1.05) * 4 if not texto.rstrip().endswith('?') else max(0, 1.0 - sube) * 2
    frases, avisos = _frases_oidas(texto, [p for s in segs for p in (s.words or [])], y, sr)
    nota = wer * 5 + ritmo + max(0, mx * 0.05 - 0.6) + final + frases
    return nota, {'oido': oido.strip(), 'wer': round(wer, 2), 'pal_s': round(pps, 2), 'hueco_max': round(mx * 0.05, 2), 'final': round(final, 2), 'avisos': avisos}


def narrar(texto, salida):
    """Escribe salida (wav 44,1 kHz mono). Devuelve (segundos, informe). Lanza excepción si algo falla."""
    import subprocess, torch
    from qwen_tts import Qwen3TTSModel
    from faster_whisper import WhisperModel
    torch.set_num_threads(os.cpu_count() or 4)
    m = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-Base', device_map='cpu', dtype=torch.float32)
    ref = os.path.join(RAIZ, 'voz', 'narrador')
    prompt = m.create_voice_clone_prompt(ref_audio=ref + '.wav', ref_text=open(ref + '.txt', encoding='utf-8').read().strip())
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

    def mejor_de(t, tomas):
        mejor = None
        for k in range(tomas):
            y, sr_ = toma(t, k)
            nota, info = _nota(w, y, sr_, t)
            if mejor is None or nota < mejor[0]:
                mejor = (nota, k, info, y)
            if nota < BUENA:
                break
        return mejor, sr_

    for i, (t, parrafo) in enumerate(trozos_de(texto, con_parrafo=True)):
        mejor, sr = mejor_de(t, TOMAS)
        frases = frases_de(t)
        if mejor[0] >= 1 and len(frases) > 1:
            # 16/12: frases muy cortas juntas ("Theo. Just one.", "Clouds. Blue.") salen pegadas en todas las tomas:
            # se dice cada frase por separado y se juntan con su pausa
            sueltas = [mejor_de(f, 3)[0][3] for f in frases]
            y = np.concatenate([x for f in sueltas for x in (f, np.zeros(int(sr * PAUSA), dtype=np.float32))][:-1])
            nota, info = _nota(w, y, sr, t)
            if nota < mejor[0]:
                mejor = (nota, 'por frases', info, y)
        informe.append({'trozo': i, 'texto': t, 'toma': mejor[1], 'nota': round(mejor[0], 2), **mejor[2]})
        print(f"  escucha {i}: toma {mejor[1]} nota {mejor[0]:.2f} oído: {mejor[2]['oido'][:70]}", flush=True)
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
