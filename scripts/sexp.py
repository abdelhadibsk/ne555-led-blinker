"""Lecture / ecriture minimale des S-expressions KiCad. Une chaine entre guillemets devient Q(str)."""
import re
class Q(str): pass
_tok = re.compile(r'\s*(?:(\()|(\))|"((?:[^"\\]|\\.)*)"|([^\s()"]+))', re.S)
def loads(t):
    st = [[]]; i = 0; n = len(t.rstrip())
    while i < n:
        m = _tok.match(t, i); i = m.end()
        if m[1]: st.append([])
        elif m[2]: x = st.pop(); st[-1].append(x)
        elif m[3] is not None: st[-1].append(Q(re.sub(r'\\(.)', lambda k: {"n":"\n"}.get(k[1], k[1]), m[3])))
        else: st[-1].append(m[4])
    return st[0][0]
def dumps(x, d=0):
    if isinstance(x, list):
        if all(not isinstance(e, list) for e in x): return "(" + " ".join(dumps(e) for e in x) + ")"
        return "(" + " ".join(dumps(e) for e in x if not isinstance(e, list)) + "".join(
            "\n" + "\t"*(d+1) + dumps(e, d+1) for e in x if isinstance(e, list)) + "\n" + "\t"*d + ")"
    if isinstance(x, Q): return '"' + x.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
    return f"{x:.6f}".rstrip("0").rstrip(".") if isinstance(x, float) else str(x)
def find(x, k): return [e for e in x if isinstance(e, list) and e and e[0] == k]
def get(x, k):
    r = find(x, k); return r[0] if r else None
