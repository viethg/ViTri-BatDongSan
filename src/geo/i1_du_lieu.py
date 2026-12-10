# geo_i bước 1: ghép khung đặc trưng chung của ba thành phố (chỉ phần CV), chỉ đọc cột đã tính ở geo_d/e/f/g — không tính lại.
#   L0 chung = giao cột L0 của Đà Nẵng (V2 bỏ co_gan_bien, co_khu_do_thi; như e1_cham.py) và L0 bộ HF (V2 bỏ co_mat_tien, co_khu_do_thi, co_gan_bien; như geo_d).
#   OSM chung = giao cột OSM của ba thành phố (Đà Nẵng OSM_P1; TP. HCM, Hà Nội geo_g). Không dùng x, y_utm (tuyệt đối).
#   Giá nhà nước: ln_gia_nn, nn_nhieu_doan.
# Ra: results/geo/i_dl_<tp>.parquet (id, y, nhom, phuong, quan, cột chung), results/geo/i_cot.json (danh sách cột chung + cột bị bỏ).
# Chạy: python src/geo/i1_du_lieu.py
import sys, os, json, time
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from i_lib import DL, OUT, NN, CAT, TAM, ghi_pq, Log
from features import V2, OSM_P1
import d_lib as D

log = Log(OUT + "i_log.txt")
log(f"\n===== i1_du_lieu {time.strftime('%Y-%m-%d %H:%M:%S')}, pid {os.getpid()} =====")
L0_DN = [c for c in V2 if c not in ("co_gan_bien", "co_khu_do_thi")]; assert len(L0_DN) == 22

# ---------- Đà Nẵng ----------
from eval_lib import load_p1
b = load_p1(with_osm=True)
e = pd.read_parquet("results/geo/e_dac_trung.parquet")
assert (e.scope_row.values == b.scope_row.values).all() and (e.id.values == b.id.values).all()
for c in NN: b[c] = e[c].values
cv = (b.tap == "cv").values
dn = b[cv].reset_index(drop=True); assert len(dn) == 43187
OSM = {"dn": [c for c in OSM_P1]}
L0 = {"dn": L0_DN}
khung = {"dn": dn.assign(nhom="dn:" + dn.nhom_don_vi.astype(str))}
log(f"Đà Nẵng: {len(dn):,} tin phần CV (loại {int((~cv).sum()):,} tin tập kiểm tra cuối theo cột tap)")

# ---------- TP. HCM, Hà Nội ----------
for tp in ["hcm", "hn"]:
    bb, y, _, MH = D.nap_hf(tp)
    O = pd.read_parquet(f"data/interim/geo_g/{tp}_tin_osm.parquet").set_index("id").loc[bb.id.values]
    F = pd.read_parquet(f"results/geo/f1_dac_trung_{tp}.parquet").set_index("id").loc[bb.id.values]
    assert (O.index.values == bb.id.values).all() and (F.index.values == bb.id.values).all()
    for c in O.columns: bb[c] = O[c].values.astype(float)
    for c in NN: bb[c] = F[c].values
    bb["y"] = y
    OSM[tp] = list(O.columns); L0[tp] = MH["L0"][0]
    khung[tp] = bb.assign(nhom=f"{tp}:" + bb.nhom_don_vi.astype(str))
    log(f"{D.NFC(tp)}: {len(bb):,} tin phần CV; L0 {len(L0[tp])} cột; OSM {len(OSM[tp])} cột")

# ---------- cột chung ----------
L0c = [c for c in L0_DN if all(c in L0[t] for t in L0)]
OSMc = [c for c in OSM_P1 if all(c in OSM[t] for t in OSM)]
bo_L0 = {t: [c for c in L0[t] if c not in L0c] for t in L0}
bo_OSM = {t: [c for c in OSM[t] if c not in OSMc] for t in OSM}
log(f"L0 chung {len(L0c)} cột; bỏ (chỉ có ở một phần thành phố): {bo_L0}")
log(f"OSM chung {len(OSMc)} cột; bỏ: {bo_OSM}")
log("Tâm thành phố cho kc_trung_tam_m: " + "; ".join(f"{t}: {v}" for t, v in TAM.items()))
json.dump(dict(L0=L0c, OSM=OSMc, NN=NN, bo_L0=bo_L0, bo_OSM=bo_OSM, tam=TAM, khong_dung=["x", "y_utm"]),
          open(OUT + "i_cot.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

keep = ["id", "y", "nhom", "phuong", "quan"] + L0c + OSMc + NN
for tp, d in khung.items():
    d = d[keep].copy()
    for c in CAT: d[c] = d[c].astype(str)
    for c in L0c + OSMc + NN:
        if c not in CAT: d[c] = d[c].astype(float)
    d["phuong"] = d.phuong.astype(str); d["quan"] = d.quan.astype(str); d["id"] = d.id.astype(str)
    ghi_pq(d, DL.format(tp))
    log(f"  {tp}: ghi {len(d):,} dòng × {d.shape[1]} cột; y trung bình {d.y.mean():.3f} (exp {np.exp(d.y.median()):.1f} triệu/m² trung vị); "
        f"có ln_gia_nn {d.ln_gia_nn.notna().mean() * 100:.1f}% (trung vị exp {np.exp(d.ln_gia_nn.median()):.1f}); "
        f"OSM trống {d[OSMc[0]].isna().mean() * 100:.1f}%; nhóm đơn vị {d.nhom.nunique():,}; "
        f"loai {sorted(d.loai.unique())}")
log("i1_du_lieu xong")
