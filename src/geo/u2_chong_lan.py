# geo_u U2: mức chồng lấn giữa 8 cách chia (chỉ đếm tin theo nhóm, KHÔNG đo sai số, không thêm cách chia). Mô tả, để đọc bảng u_bang cho đúng.
# Cramér V giữa từng cặp cách chia trên phần phát triển + vài tỉ lệ thành phần. Định nghĩa nhóm lấy đúng như u1_do.py (điểm cắt đọc lại từ CV).
import sys
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from q_lib import Log, GOC_DL
log = Log("results/geo/u_log.txt")
S = pd.read_parquet(GOC_DL + "q_scope.parquet", columns=["listing_id", "Area", "Property Type", "hcm_cu"]).set_index("listing_id")
O = pd.read_parquet(GOC_DL + "q1_osm_E.parquet", columns=["listing_id", "n_poi_500m", "kc_trung_tam_m"]).set_index("listing_id")
D = pd.read_parquet(GOC_DL + "q1_oof.parquet", columns=["listing_id", "unit", "(B,U)"])
ba = lambda x: np.digitize(x, np.percentile(x, [100 / 3, 200 / 3]), right=True)
sv = D.unit.map(D.unit.value_counts()).values
G = pd.DataFrame({"1 loại": (S.loc[D.listing_id, "Property Type"] != "Đất").astype(int).values, "2 vùng": (~S.loc[D.listing_id, "hcm_cu"].values).astype(int),
                  "3 loại đơn vị": D.unit.str.contains("|~phuong|", regex=False).astype(int).values, "4 xa trung tâm": ba(O.loc[D.listing_id, "kc_trung_tam_m"].values),
                  "5 điểm tiện ích": ba(O.loc[D.listing_id, "n_poi_500m"].values), "6 giá dự đoán": ba(np.exp(D["(B,U)"].values)),
                  "7 diện tích": ba(S.loc[D.listing_id, "Area"].values), "8 số tin đơn vị": np.where(sv <= 2, 0, np.where(sv <= 9, 1, 2))})
print({c: G[c].value_counts().sort_index().tolist() for c in G})
def V(a, b):
    t = pd.crosstab(a, b).values.astype(float); n = t.sum(); e = t.sum(1, keepdims=True) @ t.sum(0, keepdims=True) / n
    return np.sqrt(((t - e) ** 2 / e).sum() / n / (min(t.shape) - 1))
M = pd.DataFrame([[V(G[a], G[b]) for b in G] for a in G], index=G.columns, columns=G.columns)
M.to_csv("results/geo/u_chong_lan.csv", encoding="utf-8-sig")
pd.set_option("display.width", 250)
log("Cramér V giữa các cách chia (CV; 0 = độc lập, 1 = trùng):\n" + M.round(2).to_string())
tl = lambda m, c: f"{100 * c[m].mean():.0f}%"
dat, ngoai, ph = G["1 loại"] == 0, G["2 vùng"] == 1, G["3 loại đơn vị"] == 1
log("Thành phần: tỉ lệ Đất | ngoài TP. HCM cũ | đơn vị = cả phường trong từng nhóm")
for c in ["4 xa trung tâm", "5 điểm tiện ích", "6 giá dự đoán", "7 diện tích", "8 số tin đơn vị"]:
    log(f"  {c}: " + "; ".join(f"nhóm {j + 1}: {tl(G[c] == j, dat)} | {tl(G[c] == j, ngoai)} | {tl(G[c] == j, ph)}" for j in range(3)))
log(f"  Đất: ngoài TP. HCM cũ {tl(dat, ngoai)}; Nhà riêng: {tl(~dat, ngoai)}. Đơn vị = cả phường: Đất {tl(ph, dat)}, ngoài TP. HCM cũ {tl(ph, ngoai)}")
