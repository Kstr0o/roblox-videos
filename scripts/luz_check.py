"""Curva de luz de una historia (21/12, OK del dueño). En 8 historias de referencia medidas segundo a segundo, 6 pasan
casi todo el vídeo de día con cielo azul y sol duro (brillo medio 106-149 de 255, saturación ~49 %), bajan a casi negro
(20) solo en los momentos de miedo, y el giro llega con un cambio de luz. bell-zero (todo noche en una arena) dio
brillo 98 sin bajar nunca de 60: todo "igual".
  python scripts/luz_check.py projects/<p>               mira story.json: CHECK si falla algo (sale con error)
  python scripts/luz_check.py --video out/<p>.mp4         mide el vídeo pintado (1 foto por segundo): AVISO si se sale
Reglas de story.json:
  - al menos el 30 % de los planos con luz de día (familia DIA),
  - en el último 40 % de los planos aparece una luz que no salía antes (el giro cambia la luz),
  - AVISO si el plano 0 no es aéreo (cámara a más de 25 de altura al empezar; helper drone() de historia_kit)."""
import json, os, subprocess, sys

DIA = {"DAY_BLUE", "YARD_MORNING", "DAY_SUN", "DAY_COOL", "GOLDEN_HOUR", "PEACH_HIGHKEY", "INTERIOR_BRIGHT", "INTERIOR_NEUTRAL", "FIRE_WARM", "VALLEY_DAY", "VALLEY_DAWN", "VALLEY_DUSK", "INSIDE_WARM"}


def luma(hexc):
    h = hexc.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def luz(s):
    """nombre de la luz del plano; un look() propio con cielo oscuro cuenta como noche"""
    sky = (s.get("lookOverrides") or {}).get("sky")
    if sky and s["look"] in DIA and luma(sky["top"]) < 0.25:
        return s["look"] + "+oscuro"
    if sky and s["look"] not in DIA and luma(sky["top"]) > 0.45:
        return s["look"] + "+claro"
    return s["look"]


def es_dia(nombre):
    return nombre in DIA or nombre.endswith("+claro")


def revisa(story):
    shots = story["shots"]
    n = len(shots)
    luces = [luz(s) for s in shots]
    checks, avisos = [], []
    dia = sum(es_dia(l) for l in luces)
    if dia < 0.3 * n:
        checks.append(f"solo {dia} de {n} planos con luz de día (mínimo el 30 %): DAY_BLUE fuera, INTERIOR_BRIGHT dentro")
    corte = int(n * 0.6)
    nuevas = set(luces[corte:]) - set(luces[:corte])
    if not nuevas:
        checks.append(f"el último 40 % (desde el plano {shots[corte]['id']}) no cambia la luz: el giro necesita una luz nueva (noche, BLACKOUT_RED, PAST_GRAY...)")
    k0 = shots[0]["camera"]["keys"][0]
    if k0["pos"][1] < 25:
        avisos.append("el plano 0 no es aéreo (usa drone() para enseñar el mundo y caer sobre pip antes de 1,5 s)")
    return luces, checks, avisos


def mide(video):
    """brillo medio (0-255) de 1 foto por segundo con ffmpeg signalstats"""
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", "fps=1,scale=144:-2,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-", "-f", "null", "-"],
                         capture_output=True, text=True).stdout
    ys = [float(l.split("=")[1]) for l in out.splitlines() if "YAVG=" in l]
    if not ys:
        raise SystemExit("no se pudo medir el vídeo")
    m = sum(ys) / len(ys)
    print(f"brillo medio {m:.0f} (de {min(ys):.0f} a {max(ys):.0f}) en {len(ys)} fotos")
    if not 100 <= m <= 150:
        print("  AVISO brillo medio fuera de 100-150 (las referencias: 106-149)")
    ys.sort()
    p90 = ys[int(len(ys) * 0.9) - 1]
    print(f"  el 10 % más claro empieza en {p90:.0f}")
    if p90 < 130:
        print("  AVISO faltan planos claros de día: en las referencias el 10 % más claro pasa de 133-171 (bell-zero: 124)")


if __name__ == "__main__":
    if sys.argv[1] == "--video":
        mide(sys.argv[2]); sys.exit()
    malo = False
    for carpeta in sys.argv[1:]:
        luces, checks, avisos = revisa(json.load(open(os.path.join(carpeta, "story.json"), encoding="utf-8")))
        print(f"{os.path.basename(carpeta.rstrip('/'))}: luz {'OK' if not checks else 'PROBLEMA'} ({' > '.join(dict.fromkeys(luces))})")
        for x in checks:
            print("  CHECK", x)
        for x in avisos:
            print("  AVISO", x)
        malo |= bool(checks)
    sys.exit(1 if malo else 0)
