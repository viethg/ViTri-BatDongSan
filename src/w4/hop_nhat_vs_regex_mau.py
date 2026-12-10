# Chuyển NGUYÊN VĂN từ scratchpad phiên phụ (mau.py, 26/11/2026) cho phân tích docs/w4/HOP_NHAT_VS_REGEX.md (decision_log điểm 394). Chỉ đọc, chỉ đếm.
import numpy as np, pandas as pd
R="C:/Users/ADMIN/Desktop/New folder/"
N_=pd.read_csv(R+"data/labels/w3/t7_nhan.csv",encoding="utf-8-sig",dtype=str,keep_default_na=False)
K=pd.read_csv(R+"data/labels/w3/t7_khoa.csv",encoding="utf-8-sig"); D=K.merge(N_,on="ma_the",suffixes=("","_nhan"))
NHAN={"frontage":"mat_tien","road_width":"duong","floors":"tang","bedrooms":"phong_ngu","bathrooms":"ve_sinh"}; MET={"frontage","road_width"}
num=lambda s: pd.to_numeric(pd.Series(s).astype(str).str.strip().str.replace(",",".",regex=False).replace("",np.nan),errors="coerce").values
b_=lambda s: pd.Series(s).astype(str).str.lower().eq("true").values
def wil(k,n,z=1.959964):
    if n==0: return (np.nan,np.nan)
    p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/d; return round((c-h)*100,1),round((c+h)*100,1)
for f,col in NHAN.items():
    G=D if f in MET else D[D.nhom=="nha"]
    hoi=b_(G[f"{col}_hoi"]); lung=b_(G["co_lung"]) if f=="floors" else np.zeros(len(G),bool)
    G=G[~hoi&~lung]; L=num(G[col]); g=G[f"{f}_goc"].values.astype(float); r=G[f"{f}_regex"].values.astype(float)
    bl=~np.isnan(L)&~np.isnan(g); lech=bl&((np.abs(L-g)>0.1+1e-9) if f in MET else (L!=g))
    tr=~np.isnan(L)&np.isnan(g); thua=np.isnan(L)&~np.isnan(g)
    br=~np.isnan(g)&~np.isnan(r); lr=br&((np.abs(r-g)>0.1+1e-9) if f in MET else (r!=g))
    print(f, "n",len(G),"| gốc&nhãn",int(bl.sum()),"gốc≠nhãn",int(lech.sum()),wil(int(lech.sum()),int(bl.sum())),
          "| gốc có, nhãn trống",int(thua.sum()),"/ nhãn trống",int(np.isnan(L).sum()),"| gốc&regex",int(br.sum()),"lệch",int(lr.sum()))
