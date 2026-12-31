"""Genere kicad/blink.kicad_sch a partir des symboles de la bibliotheque officielle KiCad."""
import copy, pathlib, functools
from sexp import *
from design import *

@functools.cache
def lib(name): return loads(pathlib.Path(SYM, name + ".kicad_sym").read_text(encoding="utf-8"))
def libsym(lid):
    ln, n = lid.split(":")
    s = copy.deepcopy(next(e for e in find(lib(ln), "symbol") if e[1] == n))
    ext = get(s, "extends")
    if ext:                                   # symbole derive : on aplatit le parent
        base = copy.deepcopy(next(e for e in find(lib(ln), "symbol") if e[1] == ext[1]))
        own = {p[1]: p for p in find(s, "property")}
        base = [own.pop(e[1], e) if isinstance(e, list) and e[0] == "property" else e for e in base]
        for e in base:
            if isinstance(e, list) and e[0] == "symbol": e[1] = Q(e[1].replace(ext[1], n, 1))
        s = base
    s[1] = Q(lid)
    return s

items, used = [], {}
def eff(just=None, hide=False, size=1.27):
    e = ["effects", ["font", ["size", size, size]]]
    if just: e.append(["justify", *just.split()])
    if hide: e.append(["hide", "yes"])
    return e
def prop(k, v, x, y, a=0, **kw): return ["property", Q(k), Q(v), ["at", x, y, a], eff(**kw)]
def place(ref, x, y, rot=0, mirror=None, rpos=(2.54, -1.27), vpos=(2.54, 1.27), just="left", ta=0):
    lid, val, fp, ds, desc, mfr, mpn = PARTS[ref]; used[lid] = libsym(lid)
    s = ["symbol", ["lib_id", Q(lid)], ["at", x, y, rot]]
    if mirror: s.append(["mirror", mirror])
    hole = ref[0] == "H"
    s += [["unit", 1], ["exclude_from_sim", "yes" if hole else "no"], ["in_bom", "no" if hole else "yes"],
          ["on_board", "yes"], ["dnp", "no"], ["uuid", Q(uid("sym", ref))],
          prop("Reference", ref, x+rpos[0], y+rpos[1], ta, just=just), prop("Value", val, x+vpos[0], y+vpos[1], ta, just=just),
          prop("Footprint", fp, x, y, hide=True), prop("Datasheet", ds, x, y, hide=True), prop("Description", desc, x, y, hide=True)]
    if mpn: s += [prop("Manufacturer", mfr, x, y, hide=True), prop("MPN", mpn, x, y, hide=True)]
    pins = [get(p, "number")[1] for u in find(used[lid], "symbol") for p in find(u, "pin")]
    s += [["pin", Q(p), ["uuid", Q(uid("pin", ref, p))]] for p in sorted(pins)]
    s.append(["instances", ["project", Q(PROJECT), ["path", Q("/"+SHEET), ["reference", Q(ref)], ["unit", 1]]]])
    items.append(s)
_n = [0]
def power(kind, x, y, rot=0, vdy=None):
    _n[0] += 1; lid = "power:" + kind; used[lid] = libsym(lid)
    ref = ("#FLG" if kind == "PWR_FLAG" else "#PWR") + f"{_n[0]:02d}"
    dy = vdy if vdy is not None else (3.81 if kind == "GND" else -3.81)
    items.append(["symbol", ["lib_id", Q(lid)], ["at", x, y, rot], ["unit", 1], ["exclude_from_sim", "no"], ["in_bom", "yes"],
        ["on_board", "yes"], ["dnp", "no"], ["uuid", Q(uid("pwr", _n[0]))], prop("Reference", ref, x, y, hide=True),
        prop("Value", kind, x, y+dy), prop("Footprint", "", x, y, hide=True), prop("Datasheet", "", x, y, hide=True),
        prop("Description", "", x, y, hide=True), ["pin", Q("1"), ["uuid", Q(uid("pwrpin", _n[0]))]],
        ["instances", ["project", Q(PROJECT), ["path", Q("/"+SHEET), ["reference", Q(ref)], ["unit", 1]]]]])
def wire(*pts):
    for a, b in zip(pts, pts[1:]):
        items.append(["wire", ["pts", ["xy", *a], ["xy", *b]], ["stroke", ["width", 0], ["type", "default"]], ["uuid", Q(uid("w", a, b))]])
def junc(*pts):
    for p in pts: items.append(["junction", ["at", *p], ["diameter", 0], ["color", 0, 0, 0, 0], ["uuid", Q(uid("j", p))]])
def label(n, x, y, just="left bottom", a=0): items.append(["label", Q(n), ["at", x, y, a], eff(just), ["uuid", Q(uid("l", n, x, y))]])
def text(t, x, y, size=1.27): items.append(["text", Q(t), ["exclude_from_sim", "no"], ["at", x, y, 0], eff("left top", size=size), ["uuid", Q(uid("t", x, y))]])

# --- alimentation
place("J1", 45.72, 83.82, mirror="y", rpos=(0, -5.08), vpos=(0, -2.54), just=None)
wire((50.8,83.82),(53.34,83.82),(53.34,76.2),(59.69,76.2),(66.04,76.2),(73.66,76.2),(81.28,76.2),(81.28,78.74)); wire((66.04,76.2),(66.04,78.74))
wire((50.8,86.36),(53.34,86.36),(53.34,88.9),(59.69,88.9),(66.04,88.9),(73.66,88.9),(81.28,88.9),(81.28,86.36)); wire((66.04,88.9),(66.04,86.36))
place("C4", 66.04, 82.55); place("C3", 81.28, 82.55)
power("PWR_FLAG", 59.69, 76.2); power("PWR_FLAG", 59.69, 88.9, 180, 3.81); power("VCC", 73.66, 76.2); power("GND", 73.66, 88.9)
junc((59.69,76.2),(66.04,76.2),(73.66,76.2),(59.69,88.9),(66.04,88.9),(73.66,88.9))
# --- temporisation
power("VCC", 101.6, 71.12); wire((101.6,71.12),(101.6,73.66)); place("R1", 101.6, 77.47)
wire((101.6,81.28),(101.6,86.36),(101.6,87.63)); wire((101.6,86.36),(116.84,86.36)); junc((101.6,86.36)); label("DISCH", 104.14, 86.36)
place("R2", 101.6, 91.44); wire((101.6,95.25),(101.6,97.79),(101.6,100.33)); place("C1", 101.6, 104.14)
wire((101.6,107.95),(101.6,110.49)); power("GND", 101.6, 110.49)
wire((116.84,91.44),(111.76,91.44),(111.76,93.98),(111.76,97.79),(101.6,97.79)); wire((116.84,93.98),(111.76,93.98))
junc((101.6,97.79),(111.76,93.98)); label("TIMING", 102.87, 97.79)
# --- NE555
place("U1", 127, 88.9, rpos=(5.08, 9.525), vpos=(5.08, 12.065))
wire((116.84,83.82),(114.3,83.82),(114.3,78.74)); power("VCC", 114.3, 78.74)
wire((129.54,78.74),(129.54,71.12)); power("VCC", 129.54, 71.12)
wire((127,78.74),(127,63.5),(120.65,63.5)); label("CTRL", 121.92, 63.5); place("C2", 120.65, 67.31, rpos=(-2.54,-1.27), vpos=(-2.54,1.27), just="right")
power("GND", 120.65, 71.12); wire((127,99.06),(127,101.6)); power("GND", 127, 101.6)
# --- LED commandee par le niveau bas de OUT
power("VCC", 152.4, 60.96); wire((152.4,60.96),(152.4,64.77)); place("R3", 152.4, 68.58)
wire((152.4,72.39),(152.4,76.2)); label("LED_A", 152.4, 74.93, "right bottom", 180); place("D1", 152.4, 80.01, 90, rpos=(3.81, -1.27), vpos=(3.81, 1.27), ta=90, just="right")
wire((152.4,83.82),(152.4,88.9),(137.16,88.9)); label("OUT", 140.97, 88.9)
for i in range(4): place(f"H{i+1}", 154.94 + 12.7*i, 104.14, rpos=(3.81, -1.27), vpos=(3.81, 1.27))

text("ALIMENTATION 5 V DC (4,5 a 5,5 V)\nPas de protection contre l'inversion : respecter + et -", 40.64, 99.06)
text("OSCILLATEUR ASTABLE\ntH = 0,693 (R1+R2) C1 = 0,543 s\ntL = 0,693 R2 C1 = 0,457 s\nf = 1,44 / ((R1+2 R2) C1) = 1,00 Hz", 86.36, 52.07)
text("LED allumee quand OUT est a l'etat bas (tL)\nI = (5 - 1,9 - 0,1) / 470 = 6,4 mA", 142.24, 50.8)
text("Fixations M3", 154.94, 96.52)

sch = ["kicad_sch", ["version", 20250114], ["generator", Q("eeschema")], ["generator_version", Q("9.0")], ["uuid", Q(SHEET)], ["paper", Q("A4")],
  ["title_block", ["title", Q("Clignotant LED 1 Hz - NE555")], ["date", Q("2026-12-31")], ["rev", Q("1.0")]],
  ["lib_symbols", *used.values()], *items, ["sheet_instances", ["path", Q("/"), ["page", Q("1")]]], ["embedded_fonts", "no"]]
out = pathlib.Path(__file__).resolve().parent.parent/"kicad"/"blink.kicad_sch"
out.write_text(dumps(sch) + "\n", encoding="utf-8", newline="\n"); print(out)
