"""Relit les fichiers de fabrication et les confronte a la carte et au schema ; cree le zip."""
import collections, csv, pathlib, re, sys, zipfile
from sexp import *
ROOT = pathlib.Path(__file__).resolve().parent.parent; G = ROOT/"fabrication/gerber"
pcb = loads((ROOT/"kicad/blink.kicad_pcb").read_text(encoding="utf-8"))
err = []
def check(c, m): print(("OK     " if c else "ERREUR ") + m); err.extend([] if c else [m])
want = {"PTH": collections.Counter(), "NPTH": collections.Counter()}
for fp in find(pcb, "footprint"):
    for p in find(fp, "pad"): want["NPTH" if p[2] == "np_thru_hole" else "PTH"][float(get(p, "drill")[1])] += 1
for kind in want:
    t = next(G.glob(f"*-{kind}.drl")).read_text(); tools = dict(re.findall(r"^T(\d+)C([\d.]+)", t, re.M)); got = collections.Counter(); cur = None
    for l in t.split("%", 1)[1].splitlines():
        if re.fullmatch(r"T\d+", l): cur = l[1:]
        elif l.startswith("X"): got[float(tools[cur])] += 1
    check(got == want[kind] and "METRIC" in t, f"percage {kind} : {dict(sorted(got.items()))}")
exts = {"F_Cu":"gtl","B_Cu":"gbl","F_Mask":"gts","B_Mask":"gbs","F_Silkscreen":"gto","B_Silkscreen":"gbo","Edge_Cuts":"gm1"}
for n, e in exts.items():
    f = list(G.glob(f"*{n}.{e}")); t = f[0].read_text() if f else ""
    check(bool(f) and t.rstrip().endswith("M02*"), f"{n} : {len(re.findall(r'D0[123][*]', t))} operations, fin de fichier correcte")
for n, e in (("F_Cu","gtl"),("B_Cu","gbl")):
    t = next(G.glob(f"*{n}.{e}")).read_text()
    pads = set(re.findall(r"%TO\.P,([^,*]+),([^,*]+)", t)); check(len(pads) == 26, f"{n} : {len(pads)} pastilles identifiees sur 26")
t = next(G.glob("*Edge_Cuts.gm1")).read_text(); xy = [(int(a)/1e6, int(b)/1e6) for a, b in re.findall(r"^X(-?\d+)Y(-?\d+)", t, re.M)]
w, h = max(x for x, _ in xy)-min(x for x, _ in xy), max(y for _, y in xy)-min(y for _, y in xy); check(abs(w-58) < .01 and abs(h-40) < .01, f"contour {w:.2f} x {h:.2f} mm")
bom = list(csv.DictReader((ROOT/"fabrication/BOM.csv").open(encoding="utf-8")))
refs = sorted(r for l in bom for r in l["Reference"].split(",")); fps = sorted(next(p[2] for p in find(f, "property") if p[1] == "Reference") for f in find(pcb, "footprint"))
check(refs == [r for r in fps if r[0] != "H"], f"BOM : {len(refs)} composants, identiques a ceux de la carte (hors trous H1-H4)")
check(all(l["Reference fabricant"] and l["Fabricant"] for l in bom), "BOM : reference fabricant sur chaque ligne")
check(sum(int(l["Qte"]) for l in bom) == len(refs), "BOM : quantites coherentes")
if err: sys.exit(1)
z = ROOT/"fabrication/blink_v1.0_gerber.zip"
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
    for p in sorted(G.iterdir()): f.write(p, p.name)
print("zip :", ", ".join(zipfile.ZipFile(z).namelist()))
