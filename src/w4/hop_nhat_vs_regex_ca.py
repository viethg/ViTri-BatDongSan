# Chuyển NGUYÊN VĂN từ scratchpad phiên phụ (hn_vs_re.py, 26/11/2026) cho phân tích docs/w4/HOP_NHAT_VS_REGEX.md (decision_log điểm 394). Chỉ đọc, chỉ đếm.
# Đọc nhãn T7 + khóa, tìm mọi ca hợp nhất sai mà regex không sai; in để phân loại.
import re, sys
import numpy as np, pandas as pd
R = "C:/Users/ADMIN/Desktop/New folder/"
N_ = pd.read_csv(R+"data/labels/w3/t7_nhan.csv", encoding="utf-8-sig", dtype=str, keep_default_na=False)
K = pd.read_csv(R+"data/labels/w3/t7_khoa.csv", encoding="utf-8-sig")
D = K.merge(N_, on="ma_the", suffixes=("", "_nhan"))
df = pd.read_parquet(R+"data/processed/df_scope_p1.parquet", columns=["id","name","description"]).set_index("id")
D["tt"] = (df.loc[D.id,"name"].astype(str)+" . "+df.loc[D.id,"description"].astype(str)).values
NHAN = {"frontage":"mat_tien","road_width":"duong","floors":"tang","bedrooms":"phong_ngu","bathrooms":"ve_sinh"}
MET = {"frontage","road_width"}
num = lambda s: pd.to_numeric(pd.Series(s).astype(str).str.strip().str.replace(",",".",regex=False).replace("",np.nan),errors="coerce").values
b_ = lambda s: pd.Series(s).astype(str).str.lower().eq("true").values
def ok(f,l,v):
    if l!=l and v!=v: return True
    if l!=l or v!=v: return False
    return abs(l-v)<=0.1+1e-9 if f in MET else l==v
def loai(f,l,v):
    if l==l and v==v: return "đọc sai"
    return "bỏ sót" if l==l else "đọc thừa"
rows=[]
for f,col in NHAN.items():
    G = D if f in MET else D[D.nhom=="nha"]
    hoi=b_(G[f"{col}_hoi"]); lung=b_(G["co_lung"]) if f=="floors" else np.zeros(len(G),bool)
    G=G[~hoi & ~lung]; L=num(G[col])
    for (_,g),l in zip(G.iterrows(),L):
        hn,rg,go=g[f"{f}_hop_nhat"],g[f"{f}_regex"],g[f"{f}_goc"]
        if not ok(f,l,hn) and ok(f,l,rg):
            rows.append(dict(truong=f,ma_the=g.ma_the,id=g.id,nhom=g.nhom,loai_hn=loai(f,l,hn),nhan=l,goc=go,regex=rg,hop_nhat=hn,tt=g.tt))
X=pd.DataFrame(rows)
print(len(X)); print(X.groupby(["truong","loai_hn"]).size())
X.to_csv(sys.argv[1],index=False,encoding="utf-8-sig")
# ca ngược: regex sai, hợp nhất đúng
cnt={}
for f,col in NHAN.items():
    G = D if f in MET else D[D.nhom=="nha"]
    hoi=b_(G[f"{col}_hoi"]); lung=b_(G["co_lung"]) if f=="floors" else np.zeros(len(G),bool)
    G=G[~hoi & ~lung]; L=num(G[col])
    cnt[f]=dict(n=len(G),hn_sai_re_dung=int(sum((not ok(f,l,h)) and ok(f,l,r) for l,h,r in zip(L,G[f"{f}_hop_nhat"],G[f"{f}_regex"]))),
               re_sai_hn_dung=int(sum((not ok(f,l,r)) and ok(f,l,h) for l,h,r in zip(L,G[f"{f}_hop_nhat"],G[f"{f}_regex"]))),
               ca_hai_sai=int(sum((not ok(f,l,r)) and (not ok(f,l,h)) for l,h,r in zip(L,G[f"{f}_hop_nhat"],G[f"{f}_regex"]))),
               co_goc=int(G[f"{f}_goc"].notna().sum()), co_nhan=int((~np.isnan(L)).sum()))
print(pd.DataFrame(cnt).T)
