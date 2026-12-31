"""Compare le brochage NE555 : datasheet TI p.3 <-> symbole KiCad <-> symbole LTspice."""
import pathlib, re, os, sys, warnings
warnings.filterwarnings("ignore")
import pymupdf
ROOT = pathlib.Path(__file__).resolve().parent.parent
t = pymupdf.open(ROOT/"datasheets/NE555_TI.pdf")[2].get_text()
t = t[t.index("Table 4-1. Pin Functions"):]
ds = {}
for n in ("CONT","DISCH","GND","OUT","RESET","THRES","TRIG","VCC"):
    ds[re.search(rf"^{n}\n(\d)\n", t, re.M)[1]] = n
k = pathlib.Path(r"C:\Program Files\KiCad\11.0\share\kicad\symbols\Timer.kicad_sym").read_text(encoding="utf-8")
i = k.index('(symbol "NE555D"'); k = k[i:k.index("(embedded_fonts", i)]
ki = {num: name for name, num in re.findall(r'\(name "([^"]+)".*?\(number "(\d+)"', k, re.S)}
a = (pathlib.Path(os.environ["LOCALAPPDATA"])/"LTspice/lib/sym/Misc/NE555.asy").read_text(encoding="latin-1")
lt = {o: n for n, o in re.findall(r"PINATTR PinName (\S+)\s+PINATTR SpiceOrder (\d)", a)}
syn = {"CONT":{"CONT","CV"},"DISCH":{"DISCH","DIS"},"GND":{"GND"},"OUT":{"OUT"},"RESET":{"~{RST}","RST"},
       "THRES":{"THRES","THRS"},"TRIG":{"TRIG"},"VCC":{"VCC","Vcc"}}
bad = 0
for p in map(str, range(1, 9)):
    ok = ki[p] in syn[ds[p]] and lt[p] in syn[ds[p]]; bad += not ok
    print(f"broche {p}: datasheet {ds[p]:6} KiCad {ki[p]:7} LTspice {lt[p]:5} {'OK' if ok else 'ERREUR'}")
sys.exit(bad)
