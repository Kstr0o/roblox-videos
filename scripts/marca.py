"""Pone el nombre y la frase sobre el banner pintado y recorta la foto de perfil.
Uso: python marca.py <banner.png> <perfil.png> <carpeta salida> <nombre> <frase>
Banner 2560x1440: la zona que se ve en todos los aparatos es la franja central de 1546x423."""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

banner, perfil, out, nombre, frase = sys.argv[1:6]
FONT = "public/fonts/Poppins-Bold.ttf"

def texto(im, xy, s, size, fill, anchor="mm", sombra=10):
    f = ImageFont.truetype(FONT, size)
    capa = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(capa).text(xy, s, font=f, fill=(0, 0, 0, 200), anchor=anchor, stroke_width=sombra, stroke_fill=(0, 0, 0, 200))
    capa = capa.filter(ImageFilter.GaussianBlur(sombra / 2))
    im.alpha_composite(capa)
    ImageDraw.Draw(im).text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=max(4, size // 18), stroke_fill=(30, 20, 40, 255))

b = Image.open(banner).convert("RGBA").resize((2560, 1440), Image.LANCZOS)
x = 1280 - 773 + 330  # a la izquierda de la franja segura (507..2053 x 508..931), sobre la pared
partes = nombre.split(" ", 2)
lineas = [" ".join(partes[:2]), partes[2]] if len(partes) == 3 else [nombre]
y = 720 - 62 * (len(lineas) - 1) - 40
for l in lineas:
    texto(b, (x, y), l, 120, (255, 255, 255, 255)); y += 124
texto(b, (x, y - 20), frase, 40, (255, 216, 59, 255))
b.convert("RGB").save(f"{out}/banner.jpg", quality=92)

p = Image.open(perfil).convert("RGB").resize((800, 800), Image.LANCZOS)
p.save(f"{out}/perfil.png")
# vista previa con el recorte redondo de YouTube
m = Image.new("L", (800, 800), 0); ImageDraw.Draw(m).ellipse((0, 0, 799, 799), fill=255)
v = Image.new("RGB", (800, 800), (255, 255, 255)); v.paste(p, (0, 0), m); v.save(f"{out}/perfil_redondo.png")
