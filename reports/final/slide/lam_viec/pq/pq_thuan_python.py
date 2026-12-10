# Đọc tối thiểu một file parquet (thuần Python) để rút vài dòng theo chỉ số. Chỉ đọc.
import struct, sys, zlib
class R:
    def __init__(s, b, p=0): s.b, s.p = b, p
    def byte(s): v = s.b[s.p]; s.p += 1; return v
    def varint(s):
        r = sh = 0
        while True:
            x = s.byte(); r |= (x & 0x7f) << sh; sh += 7
            if not x & 0x80: return r
    def zz(s): v = s.varint(); return (v >> 1) ^ -(v & 1)
    def val(s, t):
        if t == 1: return True
        if t == 2: return False
        if t == 3: v = s.b[s.p]; s.p += 1; return v
        if t in (4, 5, 6): return s.zz()
        if t == 7: v = struct.unpack_from("<d", s.b, s.p)[0]; s.p += 8; return v
        if t == 8: n = s.varint(); v = s.b[s.p:s.p+n]; s.p += n; return v
        if t in (9, 10):
            h = s.byte(); n = h >> 4; et = h & 15
            if n == 15: n = s.varint()
            out = []
            for _ in range(n):
                if et in (1, 2): out.append(s.byte() == 1)
                else: out.append(s.val(et))
            return out
        if t == 11:
            n = s.varint(); d = {}
            if n:
                h = s.byte(); kt, vt = h >> 4, h & 15
                for _ in range(n): k = s.val(kt); d[k] = s.val(vt)
            return d
        if t == 12: return s.struct()
        raise ValueError(t)
    def struct(s):
        d = {}; last = 0
        while True:
            h = s.byte()
            if h == 0: return d
            t = h & 15; dl = h >> 4
            fid = last + dl if dl else s.zz()
            last = fid
            d[fid] = s.val(t)
def snappy(b):
    r = R(b); n = r.varint(); out = bytearray(); p = r.p
    while p < len(b):
        tag = b[p]; p += 1; t = tag & 3
        if t == 0:
            ln = tag >> 2
            if ln >= 60:
                nb = ln - 59; ln = int.from_bytes(b[p:p+nb], "little"); p += nb
            ln += 1; out += b[p:p+ln]; p += ln
        else:
            if t == 1: ln = ((tag >> 2) & 7) + 4; off = ((tag >> 5) << 8) | b[p]; p += 1
            elif t == 2: ln = (tag >> 2) + 1; off = int.from_bytes(b[p:p+2], "little"); p += 2
            else: ln = (tag >> 2) + 1; off = int.from_bytes(b[p:p+4], "little"); p += 4
            for _ in range(ln): out.append(out[-off])
    assert len(out) == n
    return bytes(out)
def decomp(codec, b):
    if codec == 0: return b
    if codec == 1: return snappy(b)
    if codec == 2: return zlib.decompress(b, 31)
    raise ValueError("codec %d" % codec)
def hybrid(b, p, bw, count):
    out = []; byw = (bw + 7) // 8
    r = R(b, p)
    while len(out) < count:
        h = r.varint()
        if h & 1:
            g = h >> 1; nb = g * bw
            chunk = int.from_bytes(r.b[r.p:r.p+nb], "little"); r.p += nb
            m = (1 << bw) - 1 if bw else 0
            for i in range(g * 8): out.append((chunk >> (i * bw)) & m if bw else 0)
        else:
            v = int.from_bytes(r.b[r.p:r.p+byw], "little"); r.p += byw
            out += [v] * (h >> 1)
    return out[:count]
def plain(b, p, ptype, n):
    out = []
    for _ in range(n):
        if ptype == 6:
            ln = struct.unpack_from("<i", b, p)[0]; p += 4; out.append(b[p:p+ln].decode("utf-8")); p += ln
        elif ptype == 5: out.append(struct.unpack_from("<d", b, p)[0]); p += 8
        elif ptype == 2: out.append(struct.unpack_from("<q", b, p)[0]); p += 8
        elif ptype == 1: out.append(struct.unpack_from("<i", b, p)[0]); p += 4
        elif ptype == 4: out.append(struct.unpack_from("<f", b, p)[0]); p += 4
        elif ptype == 0:
            out.append(bool((b[p // 8 if False else 0]))) ; raise ValueError("bool")
        else: raise ValueError("ptype %d" % ptype)
    return out
def read(path, rows, cols=None):
    f = open(path, "rb").read()
    assert f[:4] == b"PAR1" and f[-4:] == b"PAR1"
    fl = struct.unpack("<i", f[-8:-4])[0]
    meta = R(f[-8-fl:-8]).struct()
    schema = meta[2]; leaves = [e for e in schema[1:] if 5 not in e or not e[5]]
    res = {r: {} for r in rows}; start = 0
    for rg in meta[4]:
        nrows = rg[3]; want = [r for r in rows if start <= r < start + nrows]
        if want:
            for ci, cc in enumerate(rg[1]):
                md = cc[3]; name = b".".join(md[3]).decode(); ptype = md[1]; codec = md[4]
                if cols and name not in cols: continue
                optional = leaves[ci].get(3, 0) == 1
                off = md.get(11) or md[9]
                end = off + md[7]; p = off; dic = None; vals = []
                while p < end and len(vals) < nrows:
                    r = R(f, p); ph = r.struct(); p = r.p; csz = ph[3]
                    raw = f[p:p+csz]; p += csz
                    if ph[1] == 2:
                        dic = plain(decomp(codec, raw), 0, ptype, ph[7][1])
                    elif ph[1] == 0:
                        b = decomp(codec, raw); q = 0; nv = ph[5][1]; enc = ph[5][2]
                        if optional:
                            ln = struct.unpack_from("<i", b, q)[0]; q += 4
                            dl = hybrid(b, q, 1, nv); q += ln
                        else: dl = [1] * nv
                        nn = sum(dl)
                        if enc in (2, 8):
                            bw = b[q]; q += 1; idx = hybrid(b, q, bw, nn); v = [dic[i] for i in idx]
                        else: v = plain(b, q, ptype, nn)
                        it = iter(v); vals += [next(it) if d else None for d in dl]
                    elif ph[1] == 3:
                        h = ph[8]; nv = h[1]; dlen = h[5]; rlen = h.get(6, 0)
                        q = p - csz
                        dl = hybrid(f, q + rlen, 1, nv) if optional else [1] * nv
                        body = f[q + rlen + dlen:p]
                        if h.get(7, True): body = decomp(codec, body)
                        nn = sum(dl); enc = h[4]
                        if enc in (2, 8):
                            bw = body[0]; idx = hybrid(body, 1, bw, nn); v = [dic[i] for i in idx]
                        else: v = plain(body, 0, ptype, nn)
                        it = iter(v); vals += [next(it) if d else None for d in dl]
                for r_ in want: res[r_][name] = vals[r_ - start]
        start += nrows
    return res
if __name__ == "__main__":
    out = read(sys.argv[1], [int(x) for x in sys.argv[2:]])
    for r, d in out.items():
        print("== dòng", r)
        for k, v in d.items(): print(" ", k, "=", (v[:200] if isinstance(v, str) else v))
