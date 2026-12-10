import re, html, json
def doc(f):
    raw = open(f, encoding="utf-8", errors="ignore").read()
    try: raw = raw.encode("latin-1").decode("utf-8")
    except Exception: pass
    return raw
def dv(x):
    if isinstance(x, list) and len(x) == 2 and x[0] in (0, 1):
        if x[0] == 1: return [dv(i) for i in x[1]]
        v = x[1]
        return {k: dv(w) for k, w in v.items()} if isinstance(v, dict) else v
    if isinstance(x, dict): return {k: dv(w) for k, w in x.items()}
    return x
def props(raw):
    out = []
    for p in re.findall(r'props="([^"]*)"', raw):
        try: out.append(dv(json.loads(html.unescape(p))))
        except Exception: pass
    return out
