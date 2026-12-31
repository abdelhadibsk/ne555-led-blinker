"""Genere sim/blink.asc : schema LTspice du circuit complet du PCB.

Meme references, memes noms de nets et memes valeurs que le schema KiCad.
VJ1 (source 5 V) represente ce qui est branche sur le bornier J1 :
borne + = J1 broche 1, borne - = J1 broche 2.
"""
import pathlib, sys

LED_MODEL = sys.argv[1]
w, f, s = [], [], []
def wire(*pts):
    for a, b in zip(pts, pts[1:]): w.append(f"WIRE {a[0]} {a[1]} {b[0]} {b[1]}")
def flag(x, y, n): f.append(f"FLAG {x} {y} {n}")
def sym(kind, x, y, ref, val, rot="R0", extra=()):
    s.append(f"SYMBOL {kind} {x} {y} {rot}"); s.extend(extra)
    s.append(f"SYMATTR InstName {ref}")
    if val: s.append(f"SYMATTR Value {val}")

# U1 : 1=GND 2=TRIG 3=OUT 4=RST (gauche) / 8=VCC 7=DIS 6=THRS 5=CV (droite)
sym(r"Misc\\NE555", 640, 400, "U1", "")
wire((528,304),(496,304)); flag(496,304,"0")
wire((528,368),(432,368)); flag(432,368,"TIMING")
wire((528,432),(416,432)); flag(480,432,"OUT")
wire((528,496),(496,496)); flag(496,496,"VCC")
wire((752,304),(784,304),(784,160),(896,160)); flag(784,160,"VCC")
# reseau de temporisation
sym("res", 880, 208, "R1", "56k");  wire((896,160),(896,224))
wire((752,368),(896,368)); wire((896,304),(896,368)); flag(832,368,"DISCH")
sym("res", 880, 368, "R2", "300k"); wire((896,368),(896,384))
wire((752,432),(832,432),(832,496),(896,496)); wire((896,464),(896,496)); flag(832,464,"TIMING")
sym("cap", 880, 528, "C1", "2.2u"); wire((896,496),(896,528)); flag(896,592,"0")
# decouplage de la broche CONT
sym("cap", 736, 528, "C2", "10n");  wire((752,496),(752,528)); flag(752,592,"0"); flag(752,512,"CTRL")
# LED commandee par le niveau bas de OUT
sym("res", 288, 208, "R3", "470");  wire((304,160),(304,224)); flag(304,160,"VCC")
wire((304,304),(304,336)); flag(304,320,"LED_A")
sym("LED", 288, 336, "D1", "WP7113ID"); wire((304,400),(304,432),(416,432))
# alimentation
sym("voltage", 64, 208, "VJ1", "PWL(0 0 10m 5)"); wire((64,160),(64,224)); wire((64,304),(64,336)); flag(64,336,"0")
wire((64,160),(208,160)); flag(64,160,"VCC")
sym("cap", 112, 208, "C3", "100n"); wire((128,160),(128,208)); wire((128,272),(128,336)); flag(128,336,"0")
sym("polcap", 192, 208, "C4", "100u"); wire((208,160),(208,208)); wire((208,272),(208,336)); flag(208,336,"0")

d = [
 f"{LED_MODEL}",
 r".tran 0 12 0 1m",
 r".meas TRAN T8 TRIG V(OUT)=2.5 RISE=2 TARG V(OUT)=2.5 RISE=10",
 r".meas TRAN FREQ PARAM 8/T8",
 r".meas TRAN T_HIGH TRIG V(OUT)=2.5 RISE=2 TARG V(OUT)=2.5 FALL=2",
 r".meas TRAN T_LOW TRIG V(OUT)=2.5 FALL=2 TARG V(OUT)=2.5 RISE=3",
 r".meas TRAN I_LED_MAX MAX I(D1) FROM 3 TO 11",
 r".meas TRAN VT_MIN MIN V(TIMING) FROM 3 TO 11",
 r".meas TRAN VT_MAX MAX V(TIMING) FROM 3 TO 11",
]
t = [f"TEXT 48 {688+32*i} Left 2 !{x}" for i, x in enumerate(d)]
t += ["TEXT 48 80 Left 2 ;PCB clignotant NE555 ~1 Hz - meme netlist que le schema KiCad (VJ1 = ce qui est branche sur J1)"]
out = pathlib.Path(__file__).parent.parent / "sim" / "blink.asc"
out.write_text("\n".join(["Version 4","SHEET 1 1200 1000",*w,*f,*s,*t])+"\n", encoding="ascii", newline="\n")
print(out)
