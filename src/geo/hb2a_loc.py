# geo_hb H2 bước 1 (điểm 512): lọc đường sắp có, đo chiều dài theo thành phố, lấy 20 đoạn kiểm tay (seed 42). Không dùng giá.
# Ra: data/interim/geo_hb/h2_sap_co.parquet (way_id, tp, cap, WKB mét), h2_hien_co.parquet; results/geo/hb_h2_dem.csv, hb_h2_kiem_tay.csv
import sys
sys.path.insert(0, "src/geo")
from hb_lib import *

log = Log(RES + "hb_h2_log.txt")
log(f"\n===== hb2a lọc đường sắp có {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
W = pd.read_parquet(GOC + "hb0_way.parquet")
C = {"motorway", "trunk", "primary", "secondary", "tertiary"}
C = C | {c + "_link" for c in C}
RW_CO = {"rail", "subway", "light_rail", "monorail", "narrow_gauge"}
bo = lambda v: v.replace("_link", "") if isinstance(v, str) else v

hc = W.highway == "construction"; hp = W.highway.isin(["proposed", "proposal"])
gia_tri = np.where(hc, W.construction, np.where(W.proposed.notna(), W.proposed, W.proposal))
sap_hw = (hc | hp) & pd.Series(gia_tri).isin(C).values
sap_rw = W.railway.isin(["construction", "proposed"]).values
log(f"highway=construction: {int(hc.sum())} way, trong đó có construction= thuộc C {int((hc & sap_hw).sum())}, không có thẻ construction= {int((hc & W.construction.isna()).sum())}; "
    f"proposed/proposal: {int(hp.sum())}, thuộc C {int((hp & sap_hw).sum())}; railway sắp có {int(sap_rw.sum())}")
S = W[sap_hw | sap_rw].copy()
S["cap"] = np.where(sap_rw[sap_hw | sap_rw], "duong_sat", pd.Series(gia_tri[sap_hw | sap_rw]).map(bo).values)
S["trang_thai"] = np.where(S.highway.eq("construction") | S.railway.eq("construction"), "đang xây", "quy hoạch")
H = W[W.highway.isin(C) | W.railway.isin(RW_CO)].copy()
H["cap"] = np.where(H.railway.isin(RW_CO), "duong_sat", H.highway.map(bo))
rows, dem = [], []
for tp in ["dn", "hcm"]:
    rg = ranh(tp); rg1 = shapely.buffer(rg, 1000)
    for ten, T in [("sap", S), ("hien", H)]:
        t = T[T.tp == tp].reset_index(drop=True)
        g = way_hinh(tp, t)
        k = shapely.intersects(g, rg1)
        t = t[k].reset_index(drop=True); g = g[k]
        t["wkb"] = shapely.to_wkb(g); t["dai_m"] = shapely.length(g); t["dai_trong_ranh_m"] = shapely.length(shapely.intersection(g, rg))
        rows.append(t.drop(columns=["lon", "lat"]).assign(loai=ten))
        if ten == "sap":
            for (cap, tt), gg in t.groupby(["cap", "trang_thai"]):
                dem.append(dict(tp=TEN_TP[tp], cap=cap, trang_thai=tt, so_way=len(gg), dai_km=gg.dai_m.sum() / 1000, dai_trong_ranh_km=gg.dai_trong_ranh_m.sum() / 1000))
            log(f"{TEN_TP[tp]}: đường sắp có giao ranh nới 1 km: {len(t)} way, {t.dai_m.sum() / 1000:.1f} km (trong ranh {t.dai_trong_ranh_m.sum() / 1000:.1f} km)")
A = pd.concat(rows, ignore_index=True)
A[A.loai == "sap"].to_parquet(GOC + "h2_sap_co.parquet"); A[A.loai == "hien"].to_parquet(GOC + "h2_hien_co.parquet")
D = pd.DataFrame(dem); ghi_csv(D, RES + "hb_h2_dem.csv")
log("Chiều dài theo cấp:\n" + D.round(1).to_string(index=False))
# kiểm tay: 20 đoạn chia theo tỉ lệ số way mỗi thành phố
Sx = A[A.loai == "sap"].reset_index(drop=True)
n_dn = max(1, round(20 * (Sx.tp == "dn").mean()))
rng = np.random.default_rng(SEED)
mau = pd.concat([Sx[Sx.tp == "dn"].sample(n_dn, random_state=SEED), Sx[Sx.tp == "hcm"].sample(20 - n_dn, random_state=SEED)])
c = ["tp", "way_id", "highway", "railway", "construction", "proposed", "proposal", "cap", "trang_thai", "name", "ref", "dai_m"]
ghi_csv(mau[c], RES + "hb_h2_kiem_tay.csv")
log(f"Mẫu kiểm tay ({n_dn} Đà Nẵng, {20 - n_dn} TP. HCM cũ) → results/geo/hb_h2_kiem_tay.csv")
