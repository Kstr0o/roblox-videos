"""Temporary test of the rune effects (21/12): wall runes, obelisks with floor runes, the portal. Not for upload."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
from historia_kit import *

init(__file__)
wall = props(box((0, 4.5, -3.2), (16, 9, 1.2), "#4a4656"), box((0, 0.3, -2.2), (16, 0.6, 1), "#3a3846"))
c = S("wall", "The wall had", [A("pip", -3.5, 0.8, yaw=160, face="neutralTalk", faces=[(W("woke up"), "hollowShock")])],
      cam((5, 5, 16), (-1, 4.4, -2.6), (4, 4.8, 14), (-1, 4.4, -2.6), fov=46), "dungeon", lookName="NIGHT_BLUE",
      setParams={"torches": False}, shadow={"focus": [0, 0, -2], "extent": 30})
shots[-1]["vfx"] = [wall, runes(0, 5.6, -2.55, "#6fe3ff", cols=7, appear=fr(W("touched"), c), wake=40),
                    runes(0, 3.9, -2.55, "#6fe3ff", cols=7, appear=fr(W("touched"), c) + 22, wake=40, variant=3)]
c = S("field", "Out in the", [A("pip", 0, 0, yaw=0, face="hollowShock")],
      cam((0, 15, 22), (0, 2, -1), (0, 11, 17), (0, 3, -1), fov=52), "nightField", lookName="SKY_RED", shadow={"focus": [0, 0, 0], "extent": 40})
a = fr(W("answered"), c)
shots[-1]["vfx"] = [obelisk(x, z, "#6fe3ff", appear=a + k * 5, height=9, yaw=k * 30) for k, (x, z) in enumerate([(-8, -6), (8, -6), (-9, 4), (9, 4)])]
shots[-1]["vfx"] += [runes(0, 0.08, 0, "#6fe3ff", tilt=0, cols=6, rows=6, size=1.3, gap=0.9, order="random", appear=fr(W("the ground"), c), wake=20),
                     circle(0, 0, "#6fe3ff", r=6, appear=fr(W("the ground"), c) + 8)]
c = S("portal", "And behind me", [A("pip", -2.4, 4.5, yaw=25, face="hollowShock")],
      cam((3, 4.2, 17), (-0.5, 4.4, -1), (2.5, 4.2, 15), (-0.5, 4.4, -1), fov=50), "nightField", lookName="BLACKOUT_RED", shadow={"focus": [0, 0, 0], "extent": 40})
shots[-1]["vfx"] = [portal(0, 4.2, -2, "#b06bff", r=3.4, appear=fr(W("tore"), c) - 8)]
finish("prueba-runas", names=["pip"])
