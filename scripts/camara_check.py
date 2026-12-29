"""Mira la cámara de cada plano de story.json antes de pintar (17/12: el dueño vio planos con la cámara metida en un
personaje: en rock-egg se veía solo el torso de pip, en cat-shadow la nuca del que habla y en glow-hands un brazo
tapando la cara). Para cada personaje del plano, al principio y al final del movimiento de cámara:
  - cámara dentro del cuerpo o a menos de 1,6 de él,
  - el que tiene cara en el plano (el primero o el que cambia de expresión) con la cabeza fuera del encuadre
    mientras el cuerpo llena la imagen,
  - la mano que levanta (handUpQuick) entre la cámara y su cara,
  - el que habla (talk) de perfil o de espaldas (más de 75 grados), que solo enseña el pelo.
Un plano con "detail": true enseña una parte del cuerpo a propósito (los zapatos que estallan): ahí no se pide la cabeza.
uso: python camara_check.py projects/<p> [más carpetas]   (sale con error si algún plano falla)"""
import json, math, os, sys

ALTO_CABEZA, W, H = 4.3, 720, 1280


def mira(cam, u):
    k0, k1 = cam["keys"][0], cam["keys"][-1]
    lerp = lambda a, b: [a[i] + (b[i] - a[i]) * u for i in range(3)]
    return lerp(k0["pos"], k1["pos"]), lerp(k0["target"], k1["target"])


def proyecta(p, pos, tgt, fov):
    """(x, y) en [-1, 1] del punto p en la imagen y su profundidad; None si queda detrás."""
    f = [tgt[i] - pos[i] for i in range(3)]; n = math.sqrt(sum(x * x for x in f)); f = [x / n for x in f]
    r = [f[2], 0, -f[0]]; rn = math.hypot(r[0], r[2]) or 1e-6; r = [r[0] / rn, 0, r[2] / rn]
    up = [-f[1] * f[0], 1 - f[1] * f[1], -f[1] * f[2]]; un = math.sqrt(sum(x * x for x in up)); up = [x / un for x in up]
    d = [p[i] - pos[i] for i in range(3)]
    z = sum(d[i] * f[i] for i in range(3))
    if z <= 0.05:
        return None
    t = math.tan(math.radians(fov) / 2)
    return -sum(d[i] * r[i] for i in range(3)) / (z * t * W / H), sum(d[i] * up[i] for i in range(3)) / (z * t), z


def revisa(story):
    fallos = []
    for s in story["shots"]:
        cam = s["camera"]; fov = cam.get("fov", 47)
        for k, a in enumerate(s.get("actors", [])):
            puntos = [p["pos"] for p in a.get("path", [])] or [a["pos"]]
            con_cara = k == 0 or len(a.get("faces", [])) > 1 or a.get("talk")
            for u in (0, 1):
                pos, tgt = mira(cam, u)
                talla = a["scale"][-1 if u else 0]["v"] if a.get("scale") else 1  # 22/12: personajes que cambian de tamaño
                alto = a["lift"][-1 if u else 0]["y"] if a.get("lift") else 0  # 29/12: personajes subidos a algo
                for x, z in puntos:
                    nombre = f'{s["id"]}: {a["character"]}'
                    if math.hypot(pos[0] - x, pos[2] - z) < 1.6 * talla and alto - 1 < pos[1] < alto + 6.2 * talla:
                        fallos.append(f"{nombre} con la cámara dentro o pegada al cuerpo"); continue
                    if not con_cara:
                        continue
                    cab, pie = proyecta((x, alto + ALTO_CABEZA * talla, z), pos, tgt, fov), proyecta((x, alto + 1.0 * talla, z), pos, tgt, fov)
                    if not s.get("detail") and pie and abs(pie[0]) < 1 and abs(pie[1]) < 1.3 and (cab is None or cab[1] > 1.0 or abs(cab[0]) > 1.05) \
                            and pie[2] < 9 * talla:
                        fallos.append(f"{nombre} sale sin cabeza (solo el cuerpo llena la imagen)")
                    yaw = math.radians(a.get("yaw") or 0)
                    acam = (pos[0] - x, pos[2] - z); n = math.hypot(*acam) or 1
                    derecha = (-math.cos(yaw), math.sin(yaw))  # la mano derecha (mirando a +Z queda hacia -X)
                    mano = {"handUpQuick": derecha, "handUpQuickL": (-derecha[0], -derecha[1])}
                    if any(c["clip"] in mano and (mano[c["clip"]][0] * acam[0] + mano[c["clip"]][1] * acam[1]) / n > 0.3 for c in a.get("clips", [])) \
                            and n < 11 and abs(pos[1] - alto - ALTO_CABEZA * talla) < 1.5:
                        fallos.append(f"{nombre} se tapa la cara con la mano que levanta (cámara por el lado de esa mano)")
                    hacia = (math.sin(yaw), math.cos(yaw))
                    ang = math.degrees(math.acos(max(-1, min(1, (hacia[0] * acam[0] + hacia[1] * acam[1]) / n))))
                    if a.get("talk") and cab and abs(cab[0]) < 0.8 and cab[2] < 12 and ang > 75:
                        fallos.append(f"{nombre} habla y no se le ve la cara (mira {ang:.0f} grados lejos de la cámara)")
    return sorted(set(fallos), key=fallos.index)


if __name__ == "__main__":
    malo = False
    for carpeta in sys.argv[1:]:
        f = revisa(json.load(open(os.path.join(carpeta, "story.json"), encoding="utf-8")))
        print(f"{os.path.basename(carpeta.rstrip('/'))}: cámara {'OK' if not f else 'PROBLEMA'}")
        for x in f:
            print("  PROBLEMA", x)
        malo |= bool(f)
    sys.exit(1 if malo else 0)
