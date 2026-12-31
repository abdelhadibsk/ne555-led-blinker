"""Lance LTspice sur sim/blink.asc, verifie 0,9 <= f <= 1,1 Hz, puis etudie les tolerances.

Seul le cas nominal (sim/blink.asc, netlist sim/blink.net) sert de critere.
Les autres cas partent de cette meme netlist, modifiee en memoire, et sont informatifs.
"""
import json, pathlib, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
LT = r"C:\Program Files\ADI\LTspice\LTspice.exe"
LED = ".model WP7113ID D(Is=1.454e-13 N=2.827 Rs=6.68 Iave=30m Vpk=5 mfg=Kingbright type=LED)"
FMIN, FMAX = 0.9, 1.1   # critere du cahier des charges, ne pas modifier

def meas(log):
    t = log.read_bytes()
    t = t.decode("utf-16-le") if t[1:2] == b"\0" else t.decode("latin-1")
    if re.search(r"fatal|error", t, re.I): raise SystemExit("Erreur LTspice :\n" + t)
    out = {}
    for m in re.finditer(r"^(\w+): .*?=\s*([-\d.eE+]+)|^(\w+)=([-\d.eE+]+) FROM", t, re.M):
        out[(m[1] or m[3]).lower()] = float(m[2] or m[4])
    return out

def run(path):
    log = path.with_suffix(".log"); log.unlink(missing_ok=True)
    subprocess.run([LT, "-b", str(path)], check=True, timeout=100)
    m = meas(log)
    if "freq" not in m: raise SystemExit(f"Pas de mesure dans {path} :\n" + log.read_bytes().replace(b"\0", b"").decode("latin-1"))
    return m

subprocess.run([sys.executable, str(ROOT/"scripts/make_asc.py"), LED], check=True)
nom = run(ROOT/"sim/blink.asc")
net = (ROOT/"sim/blink.net").read_text(encoding="latin-1")

def sub(*pairs, add="", step="1m"):
    # 16 s au lieu de 12 : 8 periodes completes meme a 0,75 Hz
    t = net
    pairs = (*pairs, (r"^\.tran 0 12 0 1m", f".tran 0 16 0 {step}"))
    for a, b in pairs:
        t, n = re.subn(a, b, t, flags=re.M)
        assert n == 1, (a, n)
    return t.replace(".backanno", add + "\n.backanno")
R = lambda k: [(r"^(R1 .*) 82k$", rf"\1 {82*k}k"), (r"^(R2 .*) 680k$", rf"\1 {680*k}k")]
C = lambda k: [(r"^(C1 .*) 1\S+$", rf"\1 {k}u")]
V = lambda v: [(r"PWL\(0 0 10m 5\)", f"PWL(0 0 10m {v})")]
# entree PNP de TRIG : le courant sort de la broche quand V(TRIG) passe sous CONT/2
BT = "BTRIG 0 TIMING I=2u/(1+exp((V(TIMING)-V(CTRL)/2)/0.052))"
cases = {
 "pas de temps divise par 5 (convergence)": sub(step="0.2m"),
 "C1 +5 %, R1/R2 +1 %": sub(*R(1.01), *C(1.05)),
 "C1 -5 %, R1/R2 -1 %": sub(*R(.99), *C(.95)),
 "VCC = 4,5 V": sub(*V(4.5)),
 "VCC = 5,5 V": sub(*V(5.5)),
 "courant THRES typique 30 nA": sub(add="IBIAS TIMING 0 30n"),
 "courant THRES max 250 nA": sub(add="IBIAS TIMING 0 250n"),
 "courant TRIG max 2 uA": sub(add=BT),
 "cumul defavorable : C1 +5 %, R +1 %, THRES 250 nA, TRIG 2 uA": sub(*R(1.01), *C(1.05), add="IBIAS TIMING 0 250n\n"+BT),
 "CONT au min datasheet 2,6 V": sub(add="VCONT CTRL 0 2.6"),
 "CONT au max datasheet 4,0 V": sub(add="VCONT CTRL 0 4.0"),
}
with tempfile.TemporaryDirectory() as td, ThreadPoolExecutor(5) as ex:
    paths = []
    for i, t in enumerate(cases.values()):
        p = pathlib.Path(td)/f"c{i}.net"; p.write_text(t, encoding="latin-1"); paths.append(p)
    res = dict(zip(cases, ex.map(run, paths)))

ok = FMIN <= nom["freq"] <= FMAX
(ROOT/"sim/resultats.json").write_text(json.dumps(
    {"critere_Hz": [FMIN, FMAX], "nominal": nom, "ok": ok,
     "tolerances_Hz": {k: v["freq"] for k, v in res.items()}}, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"NOMINAL f = {nom['freq']:.4f} Hz  tH = {nom['t_high']:.3f} s  tL = {nom['t_low']:.3f} s  "
      f"I_LED = {nom['i_led_max']*1e3:.2f} mA  -> {'OK' if ok else 'ECHEC'}")
for k, v in res.items(): print(f"  {v['freq']:.4f} Hz  {k}")
sys.exit(not ok)
