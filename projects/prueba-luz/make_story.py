"""Prueba de luz (21/12, no es un vídeo del canal): plano 0 aéreo, día con cielo azul y calima, tarjetas HUD de colores,
recuerdo sin color y giro con cielo rojo y apagón. Se borra antes de fusionar."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *

init(__file__)
STREET = dict(set="suburbStreet", lookName="DAY_BLUE", shadow={"focus": [0, 0, -10], "extent": 60})
S("00_drone", 0, [A("pip", 0, 0, 0, "happyArcs", talk=True)], drone(0, 0), **STREET)
S("01_sea", W("Yesterday it walked"), [A("nell", 0, -2, 10, "bigHappy", clips=[("presentPlate", -8)], talk=True), A("pip", 3.2, 0, -40, "laugh")],
  med(1, -1, side=1.5, dist=12.5), set="beach", lookName="DAY_BLUE", shadow={"focus": [0, 0, -4], "extent": 40})
S("02_school", W("At school"), [A("pip", 0, 0, 0, "neutralTalk", talk=True)], med(0, 0, side=-1.5, dist=16, fov=50),
  set="schoolFront", lookName="DAY_BLUE", shadow={"focus": [0, 0, -6], "extent": 40})
S("03_zero", W("Mine has been"), [A("pip", 0, 0, -6, "worried", talk=True)], close(0, 0, -1.0), set="schoolFront", lookName="DAY_BLUE")
S("04_past", W("Grandpa says"), [A("gramps", -1.6, -2, 20, "neutralTalk", talk=True), A("pip", 1.8, 0, -30, "worried")],
  med(0, -1, side=1, dist=12), set="classroom", lookName="PAST_GRAY")
S("05_jump", W("This morning"), [A("pip", 0, 0, 0, "bigHappy", faces=[(W("nine thousand"), "laugh")])], close(0, 0, 1.0),
  set="park", lookName="DAY_BLUE", vfx=[aura(0, 0, "#5CFF8A", sparks=20, count=8, height=5)])
S("06_red", W("Then the sky"), [A("pip", 0, 0, 180, "worried")], cam((6, 9, 22), (0, 6, -30), (5, 8, 19), (0, 7, -30), 55), **{**STREET, "lookName": "SKY_RED"})
S("07_stop", W("And the turtle"), [A("pip", 0, 0, -8, "worried", talk=True)], close(0, 0, -1.0, shake=SHAKE_HIT(4)), set="suburbStreet", lookName="BLACKOUT_RED")
S("08_look", W("It turned"), [A("pip", 0, 0, 0, "deadpan", faces=[(W("straight at me"), "worried")], blink=False)], close(0, 0, 0.4, push=0.12), set="suburbStreet", lookName="BLACKOUT_RED")
hud("At school", "turtle trust", "class average 87")
hud("Mine has been", "pip", "trust 0", color=HUD_DANGER)
hud("This morning", "system", "trust 9,000", color=HUD_OK, valueColor=HUD_OK, value2="limit: 100", seconds=2.2)
hud("And the turtle", "warning", "turtle stopped", color=HUD_DANGER)
finish("prueba-luz", names=["Grandpa"], keys=["nine thousand", "red"])
