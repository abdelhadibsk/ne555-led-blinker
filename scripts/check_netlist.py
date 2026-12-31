"""Compare broche par broche la netlist KiCad exportee et la netlist simulee par LTspice.

usage : check_netlist.py <export KiCad kicadsexpr> <netlist LTspice .net> [carte .kicad_pcb]
Les noms de nets doivent etre identiques, a deux conventions pres :
  - SPICE appelle la masse 0, KiCad GND ; KiCad prefixe d'un / les nets locaux.
Avec la carte en 3e argument, le net de chaque pastille est aussi compare.
"""
import pathlib, re, sys
from sexp import *
# ordre des noeuds SPICE -> numero de broche KiCad
ORDER = {"U": "12345678",   # .subckt NE555 1..8 = broches 1..8 (verifie par check_pinout.py)
         "R": "12", "C": "12",
         "D": "21",          # SPICE : anode puis cathode ; KiCad : 1 = K, 2 = A
         "J": "12"}          # source VJ1 : + sur J1.1, - sur J1.2
def netname(n): n = n.lstrip("/"); return "0" if n == "GND" else n.upper()
def value(v):
    m = re.fullmatch(r"([\d.]+)\s*([pnuµkM]?)(?:F|Ohm)?", v)
    return round(float(m[1]) * {"p":1e-12,"n":1e-9,"u":1e-6,"µ":1e-6,"k":1e3,"M":1e6,"":1}[m[2]], 15) if m else v

def kicad(path):
    x = loads(pathlib.Path(path).read_text(encoding="utf-8")); pins, val, allp = {}, {}, {}
    for c in find(get(x, "components"), "comp"): val[str(get(c, "ref")[1])] = value(get(c, "value")[1])
    for n in find(get(x, "nets"), "net"):
        for d in find(n, "node"):
            k = f"{get(d,'ref')[1]}.{get(d,'pin')[1]}"; assert k not in pins, k
            pins[k] = netname(get(n, "name")[1])
    return pins, val
def spice(path):
    pins, val = {}, {}
    for l in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        l = l.split(";")[0].strip()
        m = re.match(r"(?:X§)?([A-Z]+\d+)\s+(.*)", l)
        if not m or l[0] not in "XRCDV": continue
        ref = m[1][1:] if m[1].startswith("VJ") else m[1]
        order = ORDER[ref[0]]; f = m[2].split()
        for p, n in zip(order, f): pins[f"{ref}.{p}"] = netname(n)
        val[ref] = value(f[len(order)])
    return pins, val

k, kv = kicad(sys.argv[1]); s, sv = spice(sys.argv[2])
b = {}
if len(sys.argv) > 3:
    for fp in find(loads(pathlib.Path(sys.argv[3]).read_text(encoding="utf-8")), "footprint"):
        ref = next(p[2] for p in find(fp, "property") if p[1] == "Reference")
        for p in find(fp, "pad"):
            if p[1]: b[f"{ref}.{p[1]}"] = netname(get(p, "net")[-1]) if get(p, "net") else "(aucun)"
bad = 0
print(f"{'broche':8}{'KiCad':10}{'LTspice':10}" + (f"{'carte':10}" if b else ""))
for p in sorted(set(k) | set(s) | set(b)):
    row = [k.get(p, "ABSENT"), s.get(p, "ABSENT")] + ([b.get(p, "ABSENT")] if b else [])
    ok = len(set(row)) == 1; bad += not ok
    print(f"{p:8}" + "".join(f"{c:10}" for c in row) + ("OK" if ok else "<<< DIFFERENT"))
print("valeurs :")
for r in sorted(set(kv) | set(sv)):
    if r.startswith("H"): continue               # trous de fixation : aucune broche
    if r == "J1": print(f"  {r:4} bornier <-> source 5 V VJ1"); continue
    ok = kv.get(r) == sv.get(r); bad += not ok
    print(f"  {r:4} {kv.get(r)!s:10} {sv.get(r)!s:10} {'OK' if ok else '<<< DIFFERENT'}")
print(f"{len(set(k)|set(s)|set(b))} broches comparees, {bad} ecart(s)")
sys.exit(bool(bad))
