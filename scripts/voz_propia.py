"""Narración: la voz del narrador del canal (scripts/narrador.py, elegida el 23/12, escucha cada trozo y se queda con
la mejor toma). Si falla, las voces de shorts-auto: Qwen3-TTS clonando la referencia del tono y, si no, Supertonic M5.
Nunca la voz de prueba de la skill.
uso: python voz_propia.py <carpeta de shorts-auto> <script.txt> <narration.wav> [tono] [velocidad]
tono: energia (por defecto), misterio, humor, drama. Las referencias están en shorts-auto/voz/qwen/.
velocidad: 1.38 es la del canal desde el 15/12 (la "acelerada" que eligió el dueño, unas 3,8 palabras/s); el lote la pone por defecto.
16/12: la velocidad es un RITMO objetivo (2,75 palabras/s por cada 1,0: 1.38 = 3,8 pal/s), no un multiplicador fijo: la toma
del narrador ya sale a 2,6-3,3 pal/s y x1,38 la dejaba a 4,3 pal/s, más rápida de lo elegido y con la entonación atropellada.
23/12: la voz del narrador va a su ritmo natural (~4,5 palabras/s) y en su tono: `velocidad` solo se aplica a las de reserva."""
import os
import re
import sys

sa, guion, salida = sys.argv[1:4]
tono = sys.argv[4] if len(sys.argv) > 4 else os.environ.get('VOZ_TONO', 'energia')
sys.path.insert(0, os.path.join(sa, 'motor'))
import voz  # noqa: E402  (motor/voz.py de shorts-auto)

texto = open(guion, encoding='utf-8').read().strip()
# una frase por tramo, como en los canales: el ritmo de la skill es un plano por frase
frases = [f.strip() for f in re.split(r'(?<=[.!?…])\s+', texto) if f.strip()]
os.makedirs(os.path.dirname(os.path.abspath(salida)), exist_ok=True)
lista = os.path.join(os.path.dirname(os.path.abspath(guion)), 'voz_lista.ogg')
if os.path.exists(lista):  # 23/12: narración ya hecha y escuchada en el PC (con voz_lista.txt, el guion que dice)
    if open(lista[:-3] + 'txt', encoding='utf-8').read().split() != texto.split():
        sys.exit('voz: voz_lista.ogg no dice el guion actual: bórrala o rehazla')
    import subprocess
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', lista, '-ac', '1', '-ar', '44100', salida], check=True)
    print('voz: narrador, ya hecha (voz_lista.ogg)')
    sys.exit(0)
for motor in ('narrador', 'qwen', 'supertonic'):
    try:
        if motor == 'narrador':
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import narrador  # noqa: E402
            dur, _ = narrador.narrar(texto, salida)
            break
        if motor == 'qwen':
            dur, _ = voz.sintetizar_qwen(frases, 'en', salida, tono=tono)
        else:
            dur, _ = voz.sintetizar_supertonic(frases, 'en', salida)
        print(f'voz: {motor} ({tono if motor == "qwen" else "M5"}), {dur:.1f} s, {len(frases)} frases')
        break
    except Exception as e:
        print(f'voz: {motor} falló: {e!r}')
else:
    sys.exit('voz: ningún motor funcionó')
vel = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
if motor != 'narrador' and abs(vel - 1) > 0.01:
    import soundfile as sf
    base = len(texto.split()) / sf.info(salida).duration
    vel = min(1.6, max(0.9, 2.75 * vel / base))
    # más rápida sin cambiar el tono (atempo) y luego un 4 % más aguda (asetrate), como en los Shorts cortos de referencia
    import subprocess
    tmp = salida.replace('.wav', '_v.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', salida, '-af', f'asetrate=44100*1.04,aresample=44100,atempo={vel / 1.04:.4f}', '-ac', '1', '-ar', '44100', tmp], check=True)
    os.replace(tmp, salida)
    print(f'voz: acelerada x{vel:.2f} (de {base:.2f} a {base * vel:.2f} palabras/s)')
for extra in ('_q.wav', '_s.wav', '_n.wav'):
    p = salida.replace('.wav', extra)
    if os.path.exists(p):
        os.remove(p)
