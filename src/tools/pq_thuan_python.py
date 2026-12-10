# Đọc parquet thuần Python + numpy (cột phẳng; snappy, gzip; trang v1, v2; mã hóa PLAIN và từ điển). Dùng khi không có pyarrow. Chỉ in số tổng hợp.
# Dùng: import sys; sys.path.insert(0, "src/tools"); import pq_thuan_python as pq; pq.read(duong_dan, ["cot1", "cot2"])
# Đọc parquet tối giản, thuần Python + numpy (chỉ cột phẳng). Không in dữ liệu dòng.
import struct, zlib, numpy as np
class TR:
    def __init__(s,b,p=0): s.b=b; s.p=p
    def byte(s): v=s.b[s.p]; s.p+=1; return v
    def varint(s):
        r=sh=0
        while True:
            x=s.byte(); r|=(x&0x7f)<<sh; sh+=7
            if not x&0x80: return r
    def zz(s): n=s.varint(); return (n>>1)^-(n&1)
    def val(s,t):
        if t==1: return True
        if t==2: return False
        if t==3: v=s.byte(); return v-256 if v>127 else v
        if t in(4,5,6): return s.zz()
        if t==7: v=struct.unpack_from('<d',s.b,s.p)[0]; s.p+=8; return v
        if t==8: n=s.varint(); v=bytes(s.b[s.p:s.p+n]); s.p+=n; return v
        if t in(9,10):
            h=s.byte(); n=h>>4; et=h&15
            if n==15: n=s.varint()
            return [s.val(et) if et not in(1,2) else bool(s.byte()==1) for _ in range(n)]
        if t==12: return s.struct()
        raise ValueError(t)
    def struct(s):
        d={}; last=0
        while True:
            h=s.byte()
            if h==0: return d
            t=h&15; dl=h>>4
            fid=last+dl if dl else s.zz()
            d[fid]=s.val(t); last=fid
def snappy(b):
    t=TR(b); n=t.varint(); p=t.p; out=bytearray()
    while p<len(b):
        c=b[p]; p+=1; k=c&3
        if k==0:
            L=c>>2
            if L>=60:
                nb=L-59; L=int.from_bytes(b[p:p+nb],'little'); p+=nb
            L+=1; out+=b[p:p+L]; p+=L; continue
        if k==1: L=((c>>2)&7)+4; off=((c>>5)<<8)|b[p]; p+=1
        elif k==2: L=(c>>2)+1; off=b[p]|(b[p+1]<<8); p+=2
        else: L=(c>>2)+1; off=int.from_bytes(b[p:p+4],'little'); p+=4
        st=len(out)-off
        if off>=L: out+=out[st:st+L]
        else:
            for i in range(L): out.append(out[st+i])
    assert len(out)==n; return bytes(out)
def dec(codec,b):
    if codec==0: return b
    if codec==1: return snappy(b)
    if codec==2: return zlib.decompress(b,47)
    raise ValueError(f"codec {codec} chưa hỗ trợ")
def rle(b,bw,n):
    t=TR(b); out=np.empty(n,np.int64); i=0; nb=(bw+7)//8
    while i<n and t.p<len(b):
        h=t.varint()
        if h&1:
            g=h>>1; cnt=g*8; raw=np.frombuffer(b,np.uint8,g*bw,t.p); t.p+=g*bw
            bits=np.unpackbits(raw,bitorder='little').reshape(-1,bw) if bw else np.zeros((cnt,0),np.uint8)
            v=(bits.astype(np.int64)<<np.arange(bw)).sum(1) if bw else np.zeros(cnt,np.int64)
            k=min(cnt,n-i); out[i:i+k]=v[:k]; i+=k
        else:
            cnt=h>>1; v=int.from_bytes(b[t.p:t.p+nb],'little'); t.p+=nb
            k=min(cnt,n-i); out[i:i+k]=v; i+=k
    return out[:i]
NP={1:'<i4',2:'<i8',4:'<f4',5:'<f8'}
def plain(b,typ,n):
    if typ in NP: return np.frombuffer(b,NP[typ],n)
    if typ==0: return np.unpackbits(np.frombuffer(b,np.uint8),bitorder='little')[:n].astype(bool)
    if typ==6:
        out=[];p=0
        for _ in range(n):
            L=struct.unpack_from('<i',b,p)[0]; p+=4; out.append(b[p:p+L].decode('utf-8','replace')); p+=L
        return np.array(out,dtype=object)
    raise ValueError(typ)
def meta(path):
    f=open(path,'rb'); f.seek(-8,2); L=struct.unpack('<i',f.read(4))[0]; f.seek(-8-L,2)
    return TR(f.read(L)).struct()
def columns(path):
    m=meta(path); return [(e.get(4).decode(),e.get(1),e.get(3)) for e in m[2][1:]]
def read(path,cols):
    m=meta(path); sch={e[4].decode():e for e in m[2][1:] if 5 not in e or not e.get(5)}
    res={c:[] for c in cols}
    with open(path,'rb') as f:
        for rg in m[4]:
            for cc in rg[1]:
                md=cc[3]; name='.'.join(x.decode() for x in md[3])
                if name not in res: continue
                typ=md[1]; codec=md[4]; opt=sch[name].get(3,0)==1
                start=md.get(11) or md[9]; start=min(start,md[9]) if md.get(11) else md[9]
                f.seek(start); raw=f.read(md[7]); p=0; dct=None; got=0; nv=md[5]
                while got<nv:
                    t=TR(raw,p); h=t.struct(); p=t.p; body=raw[p:p+h[3]]; p+=h[3]
                    if h[1]==2:
                        dh=h[7]; dct=plain(dec(codec,body),typ,dh[1]); continue
                    if h[1]==0:
                        dh=h[5]; n=dh[1]; enc=dh[2]; data=dec(codec,body); q=0
                        if opt:
                            L=struct.unpack_from('<i',data,0)[0]; dl=rle(data[4:4+L],1,n); q=4+L
                        else: dl=np.ones(n,np.int64)
                    elif h[1]==3:
                        dh=h[8]; n=dh[1]; enc=dh[4]; dlen=dh.get(5,0); rlen=dh.get(6,0)
                        lv=body[:rlen+dlen]; rest=body[rlen+dlen:]
                        if dh.get(7,True): rest=dec(codec,rest)
                        dl=rle(lv[rlen:],1,n) if opt and dlen else np.ones(n,np.int64)
                        data=rest; q=0
                    else: continue
                    nn=int((dl==1).sum()); v=data[q:]
                    if enc in(2,8): bw=v[0]; idx=rle(v[1:],bw,nn); vals=dct[idx]
                    elif enc==0: vals=plain(v,typ,nn)
                    else: raise ValueError(f"encoding {enc}")
                    if nn<n:
                        full=np.full(n,np.nan if typ in(4,5) else None,dtype=float if typ in(4,5) else object); full[dl==1]=vals; vals=full
                    res[name].append(vals); got+=n
    return {c:np.concatenate(v) if v else None for c,v in res.items()}
