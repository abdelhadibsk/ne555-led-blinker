"""Genere kicad/blink.kicad_pcb : placement et routage manuels, plan de masse au dos.

Coordonnees locales en mm, origine en haut a gauche de la carte (58 x 40 mm).
Les nets des pastilles viennent de la netlist exportee du schema (verif/blink_kicad.net).
"""
import copy, pathlib, math
from sexp import *
from design import *
ROOT = pathlib.Path(__file__).resolve().parent.parent
W, H, OX, OY, RC = 58.0, 40.0, 100.0, 80.0, 3.0

nl = loads((ROOT/"verif/blink_kicad.net").read_text(encoding="utf-8"))
PAD = {(str(get(d, "ref")[1]), str(get(d, "pin")[1])): (str(get(n, "name")[1]), get(d, "pinfunction"), get(d, "pintype"))
       for n in find(get(nl, "nets"), "net") for d in find(n, "node")}
NETS = [""] + sorted({v[0] for v in PAD.values()})
N = lambda name: ["net", NETS.index(name), Q(name)]

# ref: x, y, rotation, position du texte de reference
PLACE = {
 "J1": (5.9, 17.5, 270, (10.1, 13.3)),  "C4": (16.5, 17.5, 270, (16.5, 13.9)),
 "C3": (36.31, 12.0, 180, (29.0, 12.0)),"U1": (30.0, 16.0, 0, (27.4, 16.0)),
 "C2": (37.62, 27.2, 180, (35.12, 29.6)),
 "R1": (43.0, 14.0, 0, (55.7, 14.0)),   "R2": (53.16, 18.0, 180, (55.7, 18.0)),
 "C1": (43.0, 24.5, 0, (45.5, 28.4)),   "R3": (13.0, 28.0, 0, (10.6, 28.0)),
 "D1": (28.5, 33.0, 180, (32.0, 33.0)),
 "H1": (4.0, 4.0, 0, None), "H2": (W-4, 4.0, 0, None), "H3": (4.0, H-4, 0, None), "H4": (W-4, H-4, 0, None),
}
def font(size=1.0, th=0.15): return ["effects", ["font", ["size", size, size], ["thickness", th]]]
def footprint(ref):
    lid, val, fpid, ds, desc, mfr, mpn = PARTS[ref]; x, y, rot, rpos = PLACE[ref]
    ln, n = fpid.split(":")
    src = loads(pathlib.Path(FP, ln + ".pretty", n + ".kicad_mod").read_text(encoding="utf-8"))
    out = ["footprint", Q(fpid), ["layer", Q("F.Cu")], ["uuid", Q(uid("fp", ref))], ["at", OX+x, OY+y, rot]]
    a = math.radians(rot); vals = {"Reference": ref, "Value": val, "Datasheet": ds, "Description": desc}
    done = False
    for i, e in enumerate(src[2:]):
        if not isinstance(e, list) or e[0] in ("version", "generator", "generator_version", "layer", "uuid", "embedded_fonts"): continue
        e = copy.deepcopy(e)
        if e[0] == "property":
            if e[1] in vals: e[2] = Q(vals.pop(e[1]))
            at = get(e, "at"); ang = float(at[3]) if len(at) > 3 else 0
            if e[1] == "Reference":
                if rpos:                       # position voulue sur la carte -> repere de l'empreinte
                    dx, dy = rpos[0]-x, rpos[1]-y
                    at[1:] = [round(dx*math.cos(a)-dy*math.sin(a), 4), round(dx*math.sin(a)+dy*math.cos(a), 4), 0]
                else: e.append(["hide", "yes"])
            else: at[1:] = [*at[1:3], (ang+rot) % 360]
        elif e[0] in ("fp_text", "pad"):
            at = get(e, "at"); ang = float(at[3]) if len(at) > 3 else 0
            at[1:] = [*at[1:3], (ang+rot) % 360]
        if e[0] == "attr" and not done:
            hid = lambda k, v: ["property", Q(k), Q(v), ["at", 0, 0, rot], ["unlocked", "yes"], ["layer", Q("F.Fab")], ["hide", "yes"], ["uuid", Q(uid("prop", ref, k))], font()]
            out += [hid(k, v) for k, v in vals.items()]
            if mpn: out += [hid("Manufacturer", mfr), hid("MPN", mpn)]
            out += [["path", Q("/"+uid("sym", ref))], ["sheetname", Q("/")], ["sheetfile", Q("blink.kicad_sch")]]; done = True
        if e[0] == "pad" and e[1]:
            name, fn, ty = PAD[(ref, str(e[1]))]; e.append(N(name))
            if fn: e.append(["pinfunction", Q(fn[1])])
            if ty: e.append(["pintype", Q(ty[1])])
        if e[0] in ("property", "pad") or e[0].startswith("fp_"):
            e = [z for z in e if not (isinstance(z, list) and z[0] == "uuid")] + [["uuid", Q(uid("e", ref, i))]]
        out.append(e)
    assert done, ref
    return out

seg, gr = [], []
def track(net, width, layer, *pts):
    for p, q in zip(pts, pts[1:]):
        dx, dy = abs(p[0]-q[0]), abs(p[1]-q[1]); assert min(dx, dy) < 1e-6 or abs(dx-dy) < 1e-6, (net, p, q)  # 45/90 deg
        seg.append(["segment", ["start", OX+p[0], OY+p[1]], ["end", OX+q[0], OY+q[1]], ["width", width], ["layer", Q(layer)],
                    ["net", NETS.index(net)], ["uuid", Q(uid("s", net, p, q))]])
F, B = "F.Cu", "B.Cu"
# VCC : J1 -> C4 -> C3 -> U1.8 -> R1, derivations R3 et RESET
track("VCC", 1.0, F, (5.9,17.5),(12,17.5),(16.5,17.5),(25,9),(34.5,9),(36.31,10.81),(36.31,12),(37.62,13.31),(37.62,16))
track("VCC", 1.0, F, (12,17.5),(12,27),(13,28))
track("VCC", 0.5, F, (37.62,13.31),(38.31,14),(43,14))
track("VCC", 0.5, F, (37.62,16),(30,23.62))
# noeuds de temporisation
track("/DISCH", 0.5, F, (37.62,18.54),(40.16,16),(53.16,16)); track("/DISCH", 0.5, F, (53.16,14),(53.16,16),(53.16,18))
track("/TIMING", 0.5, F, (37.62,21.08),(43,21.08)); track("/TIMING", 0.5, F, (43,18),(43,21.08),(43,24.5))
track("/TIMING", 0.5, B, (30,18.54),(32.54,18.54),(35.08,21.08),(37.62,21.08))
track("/CTRL", 0.5, F, (37.62,23.62),(37.62,27.2))
# LED
track("/OUT", 0.5, F, (30,21.08),(28.5,22.58),(28.5,33)); track("/LED_A", 0.5, F, (23.16,28),(23.16,30.2),(25.96,33))

def line(x1, y1, x2, y2): gr.append(["gr_line", ["start", OX+x1, OY+y1], ["end", OX+x2, OY+y2], ["stroke", ["width", 0.1], ["type", "solid"]], ["layer", Q("Edge.Cuts")], ["uuid", Q(uid("edge", x1, y1, x2, y2))]])
def arc(cx, cy, a0):
    p = [(OX+cx+RC*math.cos(math.radians(t)), OY+cy+RC*math.sin(math.radians(t))) for t in (a0, a0+45, a0+90)]
    gr.append(["gr_arc", ["start", *p[0]], ["mid", *p[1]], ["end", *p[2]], ["stroke", ["width", 0.1], ["type", "solid"]], ["layer", Q("Edge.Cuts")], ["uuid", Q(uid("arc", cx, cy))]])
line(RC,0,W-RC,0); line(W,RC,W,H-RC); line(W-RC,H,RC,H); line(0,H-RC,0,RC)
arc(RC,RC,180); arc(W-RC,RC,270); arc(W-RC,H-RC,0); arc(RC,H-RC,90)
def silk(t, x, y, size=1.0, th=0.15): gr.append(["gr_text", Q(t), ["at", OX+x, OY+y, 0], ["layer", Q("F.SilkS")], ["uuid", Q(uid("silk", t, x))], font(size, th)])
silk("NE555  1 Hz", 29, 4, 1.5, 0.25); silk("v1.0  2026-12", 46, 4, 0.9, 0.14)
silk("+5V", 5.0, 13.3, 1.2, 0.2); silk("GND", 5.0, 26.9, 1.2, 0.2)
# valeurs a l'interieur des corps : visibles pendant le montage
silk("82k", 48.08, 14); silk("680k", 48.08, 18); silk("470", 18.08, 28)
silk("1u", 45.5, 24.5); silk("100n", 35.12, 27.2, 0.8, 0.13); silk("100n", 33.81, 12, 0.8, 0.13); silk("100u", 16.5, 24.6, 0.8, 0.13)

zone = ["zone", ["net", NETS.index("GND")], ["net_name", Q("GND")], ["layer", Q(B)], ["uuid", Q(uid("zone"))], ["name", Q("GND")], ["hatch", "edge", 0.5], ["connect_pads", ["clearance", 0.3]],
        ["min_thickness", 0.25], ["fill", "yes", ["thermal_gap", 0.5], ["thermal_bridge_width", 0.6]],
        ["polygon", ["pts", *[["xy", OX+x, OY+y] for x, y in ((0.5,0.5),(W-0.5,0.5),(W-0.5,H-0.5),(0.5,H-0.5))]]]]
layers = [(0,"F.Cu","signal"),(2,"B.Cu","signal"),(9,"F.Adhes","user"),(11,"B.Adhes","user"),(13,"F.Paste","user"),(15,"B.Paste","user"),
          (5,"F.SilkS","user"),(7,"B.SilkS","user"),(1,"F.Mask","user"),(3,"B.Mask","user"),(17,"Dwgs.User","user"),(19,"Cmts.User","user"),
          (25,"Edge.Cuts","user"),(27,"Margin","user"),(31,"F.CrtYd","user"),(29,"B.CrtYd","user"),(35,"F.Fab","user"),(33,"B.Fab","user")]
pcb = ["kicad_pcb", ["version", 20241229], ["generator", Q("pcbnew")], ["generator_version", Q("9.0")], ["general", ["thickness", 1.6], ["legacy_teardrops", "no"]],
       ["paper", Q("A4")], ["title_block", ["title", Q("Clignotant LED 1 Hz - NE555")], ["date", Q("2026-12-31")], ["rev", Q("1.0")]],
       ["layers", *[[i, Q(n), t] for i, n, t in layers]], ["setup", ["pad_to_mask_clearance", 0], ["allow_soldermask_bridges_in_footprints", "no"]],
       *[["net", i, Q(n)] for i, n in enumerate(NETS)], *[footprint(r) for r in PLACE], *gr, *seg, zone, ["embedded_fonts", "no"]]
out = ROOT/"kicad"/"blink.kicad_pcb"; out.write_text(dumps(pcb) + "\n", encoding="utf-8", newline="\n"); print(out)
