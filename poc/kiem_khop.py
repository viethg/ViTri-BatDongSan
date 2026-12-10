# PoC: phép kiểm khớp (decision_log điểm 400; docs/app/SPEC_POC.md mục 3 + "Quyết định khi duyệt" 3). Phép ĐO cơ học; không học lại mô hình.
# Thư viện các bước, chia lô để poc/chay_dem.py chạy có điểm lưu. Chạy tay (không điểm lưu), từ thư mục gốc:
#   C:\Users\ADMIN\miniconda3\python.exe poc/kiem_khop.py nhe     → K1, K2, K4, K0a
#   C:\Users\ADMIN\miniconda3\python.exe poc/kiem_khop.py nhung   → K0b
# Đáp án: ma trận đặc trưng và dự đoán tập khóa đã lưu lúc chấm (cache/w4/tap_khoa/). Không đọc y tập khóa.
# Văn bản thô tập khóa chỉ đọc trong bộ nhớ; kết quả chỉ có số (không id, không văn bản).
import sys, time
from functools import lru_cache
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import lib_poc as L
from eval_lib import load_p1, LocationEncoder, SEED, ROOT
from features import OSM_P1
import w6_7e_lib as E7

OUT = ROOT / "results/w4/poc"; OUT.mkdir(parents=True, exist_ok=True)
_LOG = [open(OUT / "log_kiem_khop.txt", "a", encoding="utf-8")]
def say(*a):
    s = " ".join(str(x) for x in a)
    try: print(s, flush=True)
    except Exception: pass
    print(s, file=_LOG[0], flush=True)

def kq(phep, khoi, n, lech, nguong, dat, ghi_chu=""):
    say(f"  [{'ĐẠT' if dat else 'KHÔNG ĐẠT'}] {phep} | {khoi} | n {n:,} | lệch lớn nhất {lech:.3e} | ngưỡng {nguong}" + (f" | {ghi_chu}" if ghi_chu else ""))
    return dict(phep=phep, khoi=khoi, n=int(n), lech_lon_nhat=float(lech), nguong=nguong, dat=bool(dat), ghi_chu=ghi_chu)

def lech(a, b):
    """Lệch tuyệt đối lớn nhất; NaN ở cùng chỗ coi là bằng; NaN lệch chỗ = vô cùng."""
    a, b = np.asarray(a, float), np.asarray(b, float); na, nb = np.isnan(a), np.isnan(b)
    if (na != nb).any(): return np.inf
    return float(np.abs(a[~na] - b[~na]).max()) if (~na).any() else 0.0

RAW_COLS = ["name", "description", "property_type_name", "district_name", "ward_name", "street_name", "area", "frontage_width", "road_width",
            "floor_count", "bedroom_count", "bathroom_count", "house_direction", "published_at"]


@lru_cache(maxsize=1)
def ctx():
    """Dữ liệu dùng chung (nạp một lần mỗi tiến trình)."""
    N = L.nap()                                                # md5 poc/data, md5 đoạn mã, phiên bản thư viện (dừng nếu lệch)
    say("Nạp poc/data: md5 file, md5 đoạn mã lấy nguyên văn, phiên bản sklearn/lightgbm đều khớp MANIFEST_POC.csv")
    TK = ROOT / "cache/w4/tap_khoa"
    XK = pd.read_parquet(TK / "nd_v8_dac_trung.parquet"); DD = pd.read_parquet(TK / "nd_du_doan.parquet")
    b = load_p1(with_osm=True, with_sat=False); khm = (b.tap == "khoa").values; cvm = (b.tap == "cv").values
    ik = np.flatnonzero(khm); assert (b.id.values[ik] == XK.id.values).all() and (DD.id.values == XK.id.values).all()
    S = pd.read_parquet(ROOT / "data/processed/df_scope_p1.parquet", columns=RAW_COLS); assert (S.index.values == b.scope_row.values).all()
    VK = np.load(ROOT / "cache/w4/dn/vec_che.npy"); vkr = pd.read_parquet(ROOT / "cache/w4/dn/van_ban_che.parquet", columns=["scope_row", "id"])
    pos_k = pd.Series(np.arange(len(vkr)), index=vkr.scope_row.values).loc[b.scope_row.values[ik]].values
    assert (vkr.id.values[pos_k] == XK.id.values).all()
    return dict(N=N, XK=XK, DD=DD, FE=N["feats"], b=b, khm=khm, cvm=cvm, ik=ik, S=S, VK=VK[pos_k])

def ban_ghi(i):
    S = ctx()["S"]; return {c: S[c].iat[i] for c in RAW_COLS}


# ---------------------------------------------------------------- K1
def k1():
    C = ctx(); XK, FE = C["XK"], C["FE"]
    p = L.du_doan(L.rap({c: XK[c].tolist() for c in FE})); d = lech(p, C["DD"].du_doan_v8)
    return [kq("K1", "mô hình từ file × ma trận đã lưu", len(XK), d, "≤ 1e-6", d <= 1e-6)]


# ---------------------------------------------------------------- K2 (lô: đặc trưng bảng + định vị từ thô; tổng: so sánh)
def k2_lo(i0, i1):
    rows = []
    for i in range(i0, i1):
        r = ban_ghi(i); o, ng = L.dac_trung_bang(r); dv = L.dinh_vi(r)
        rows.append({"i": i, **o, **{f"nguon_{k}": v for k, v in ng.items()}, **{f"dv_{k}": v for k, v in dv.items()}})
    return pd.DataFrame(rows)

def k2_tong(P):
    C = ctx(); b, XK, DD, ik, FE, S = C["b"], C["XK"], C["DD"], C["ik"], C["FE"], C["S"]
    P = P.sort_values("i").reset_index(drop=True); assert (P.i.values == np.arange(len(b))).all(), "thiếu lô K2"
    R = []; tf = pd.read_parquet(ROOT / "data/interim/tab_features_p1.parquet").sort_values("scope_row").reset_index(drop=True)
    for c in L.COT_SO:
        R.append(kq("K2", f"đặc trưng bảng: {c} (hợp nhất)", len(b), lech(P[c], tf[c]), "bằng nhau", lech(P[c], tf[c]) == 0))
        n_ng = int((P[f"nguon_{c}"].values != tf[f"{c}_nguon"].values).sum()); R.append(kq("K2", f"nguồn của {c}", len(b), n_ng, "0 tin khác", n_ng == 0))
    for c in list(L.rex.FLAGS) + ["co_toa_can_ho"]:
        R.append(kq("K2", f"cờ {c}", len(b), lech(P[c], tf[c]), "bằng nhau", lech(P[c], tf[c]) == 0))
    for c in ["ln_area", "la_dat", "mt_tren_can_dt", "ln_road", "thang_idx"]:
        R.append(kq("K2", f"cột {c} (như load_p1)", len(b), lech(P[c], b[c]), "bằng nhau", lech(P[c], b[c]) == 0))
    for c in ["loai", "huong"]:
        n_k = int((P[c].astype(str).values != b[c].astype(str).values).sum()); R.append(kq("K2", f"cột {c}", len(b), n_k, "0 tin khác", n_k == 0))
    tu_choi = int(P.dv_tu_choi.notna().sum()); R.append(kq("K2", "định vị: số tin bị từ chối", len(b), tu_choi, "0", tu_choi == 0))
    if tu_choi:
        return R
    n_u = int((P.dv_unit_id.fillna("∅").astype(str).values != b.unit_id.fillna("∅").astype(str).values).sum()) + int((P.dv_muc_vi_tri.values != b.muc_vi_tri.values).sum())
    R.append(kq("K2", "định vị: unit_id và mức vị trí", len(b), n_u, "0 tin khác", n_u == 0))
    n_ucv = int((P.dv_unit_cv.values != b.unit_cv.values).sum()); R.append(kq("K2", "định vị: unit_cv", len(b), n_ucv, "0 tin khác", n_ucv == 0))
    l_xy = max(lech(P.dv_x, b.x), lech(P.dv_y_utm, b.y_utm)); R.append(kq("K2", "tọa độ x, y_utm", len(b), l_xy, "bằng nhau", l_xy == 0))
    l_osm = max(lech(P[f"dv_{c}"], b[c]) for c in OSM_P1); R.append(kq("K2", "53 cột OSM", len(b), l_osm, "bằng nhau", l_osm == 0))
    DVk = [{k[3:]: P[k].iat[i] for k in ("dv_quan", "dv_phuong", "dv_unit_cv")} for i in ik]
    TE = L.muc_gia(DVk)
    for c in ["te_quan", "te_phuong", "te_unit", "n_unit_train"]:
        R.append(kq("K2", f"mức giá khu vực {c} (tập khóa)", len(ik), lech(TE[c], XK[c]), "≤ 1e-9", lech(TE[c], XK[c]) <= 1e-9))
    vb = pd.read_parquet(ROOT / "cache/w4/dn/van_ban_che.parquet", columns=["scope_row", "van_ban"]).set_index("scope_row").loc[b.scope_row.values[ik]].van_ban.values
    VBK = [L.van_ban(S["name"].iat[i], S["description"].iat[i]) for i in ik]; n_che = int(sum(a[0] != t for a, t in zip(VBK, vb))); del vb
    R.append(kq("K2", "văn bản đã che (so chuỗi)", len(ik), n_che, "0 chuỗi khác", n_che == 0))
    sR, _ = L.diem_ridge([a[1] for a in VBK])
    R.append(kq("K2", "txt_ridge", len(ik), lech(sR, XK.txt_ridge), "≤ 1e-9", lech(sR, XK.txt_ridge) <= 1e-9, f"kiểu {np.asarray(sR).dtype}"))
    tk = P.iloc[ik].reset_index(drop=True)
    DC = E7.dieu_che(tk[["ln_area", "mt_tren_can_dt", "floor_count"]], [a[1] for a in VBK])
    l_dc = max(lech(DC[c], XK[c]) for c in E7.DC_COLS); R.append(kq("K2", "15 cột điều chế dc_*", len(ik), l_dc, "bằng nhau", l_dc == 0))
    TP = L.pca_van_ban(C["VK"]); l_p = max(lech(TP[:, k], XK[c]) for k, c in enumerate(L.TXT))
    R.append(kq("K2", "PCA văn bản (vector đã lưu, theo lô)", len(ik), l_p, "≤ 1e-6", l_p <= 1e-6, f"kiểu {TP.dtype}"))
    cot = {c: tk[c].tolist() for c in tk.columns if c in FE}
    cot.update({c: tk[f"dv_{c}"].tolist() for c in list(OSM_P1) + ["x", "y_utm"]}); cot.update({c: TE[c].tolist() for c in TE.columns})
    cot.update({c: TP[:, k].tolist() for k, c in enumerate(L.TXT)}); cot["txt_ridge"] = list(sR); cot.update({c: DC[c].tolist() for c in E7.DC_COLS})
    Xb = L.rap(cot)
    l_all = max((lech(Xb[c], XK[c]) if c not in ("loai", "huong") else (0.0 if (Xb[c].astype(str).values == XK[c].astype(str).values).all() else np.inf)) for c in FE)
    R.append(kq("K2", "ma trận 131 cột ráp theo lô", len(ik), l_all, "≤ 1e-6", l_all <= 1e-6))
    d = lech(L.du_doan(Xb), DD.du_doan_v8); R.append(kq("K2", "dự đoán từ ma trận ráp theo lô", len(ik), d, "≤ 1e-6", d <= 1e-6))
    return R


# ---------------------------------------------------------------- K4
def k4():
    C = ctx(); b, cvm, N = C["b"], C["cvm"], C["N"]
    enc = LocationEncoder().fit(b.iloc[np.flatnonzero(cvm)], b.y.values[cvm])
    s = np.random.default_rng(SEED).choice(np.flatnonzero(cvm), 2000, replace=False)
    A = enc.transform(b.iloc[s]); Bt = N["enc"].transform(b.iloc[s][["quan", "phuong", "unit_cv"]])
    l4 = max(lech(A[c], Bt[c]) for c in A.columns)
    return [kq("K4", "bộ mã hóa học lại × bản đã lưu (tin CV)", 2000, l4, "0", l4 == 0, f"{int((A.n_unit_train > 0).sum())} tin có đơn vị đã thấy")]


# ---------------------------------------------------------------- K0a / K0b (50 tin; chia lô)
def chon_50():
    """seed 42, phân tầng loại hình × cách định vị × có mặt tiền (không dùng y hay dự đoán). Trả vị trí trong ma trận tập khóa."""
    XK = ctx()["XK"]
    rng = np.random.default_rng(SEED); loai = XK.loai.astype(str).values; ph = XK.dac_trung_muc_phuong.values == 1; mt = np.isnan(XK.mt_tren_can_dt.values.astype(float))
    QUOTA = {"Nhà": (18, 4, 2), "Đất": (18, 4, 2), "Biệt thự/Nhà liền kề": (9, 2, 1), "Shophouse": (5, 1, 0)}     # (tổng, chỉ biết phường, thiếu mặt tiền)
    chon = []
    for l, (n, na, nb) in QUOTA.items():
        A = np.flatnonzero((loai == l) & ph); B = np.flatnonzero((loai == l) & ~ph & mt)
        a = rng.choice(A, min(na, len(A)), replace=False); bb = rng.choice(B, min(nb, len(B)), replace=False)
        rest = np.setdiff1d(np.flatnonzero(loai == l), np.concatenate([a, bb]))
        chon += list(a) + list(bb) + list(rng.choice(rest, n - len(a) - len(bb), replace=False))
    chon = np.array(sorted(chon)); assert len(chon) == len(set(chon)) == 50
    return chon, dict(loai=pd.Series(loai[chon]).value_counts().to_dict(), chi_biet_phuong=int(ph[chon].sum()), thieu_mat_tien=int(mt[chon].sum()))

def k0_lo(js, nhung=None):
    """Mỗi tin j (vị trí trong ma trận tập khóa): đường một tin; vector đã lưu (nhung=None, K0a) hoặc nhúng lại (K0b).
    Trả danh sách dict số: |Δ dự đoán|, lệch lớn nhất theo nhóm cột, lệch vector (K0b)."""
    C = ctx(); XK, DD, ik, FE = C["XK"], C["DD"], C["ik"], C["FE"]; out = []
    for j in js:
        r = L.du_doan_mot_tin(ban_ghi(ik[j]), vec=None if nhung is not None else C["VK"][j], nhung=nhung)
        assert r["tu_choi"] is None, "tin tập khóa bị từ chối"
        nhom = {}
        for c in FE:
            d = (0.0 if str(r["X"][c].iloc[0]) == str(XK[c].iat[j]) else np.inf) if c in ("loai", "huong") else lech([r["X"][c].iloc[0]], [XK[c].iat[j]])
            g = L.COT_NHOM[c]; nhom[g] = max(nhom.get(g, 0.0), d)
        out.append(dict(dy=abs(r["y"] - float(DD.du_doan_v8.iat[j])), nhom=nhom,
                        dv=float(np.abs(r["vec"] - C["VK"][j]).max()) if nhung is not None else 0.0))
    return out

def k0_tong(ds, phep):
    d = np.array([x["dy"] for x in ds]); nhom = {}
    for x in ds:
        for g, v in x["nhom"].items(): nhom[g] = max(nhom.get(g, 0.0), v)
    for g, v in nhom.items(): say(f"    {phep} nhóm cột '{g}': lệch lớn nhất {v:.3e}")
    if phep == "K0a":
        return [kq("K0a", "dự đoán một tin (vector đã lưu)", len(d), d.max(), "≤ 1e-6 mọi tin", (d <= 1e-6).all(), f"{int((d <= 1e-6).sum())}/{len(d)} tin đạt")]
    dv = max(x["dv"] for x in ds)
    say(f"  K0b: lệch vector câu lớn nhất {dv:.3e}; phân vị |Δ| 50/90/99%: {np.percentile(d, 50):.2e} / {np.percentile(d, 90):.2e} / {np.percentile(d, 99):.2e}")
    return [kq("K0b", "tỉ lệ tin |Δ| ≤ 0,001", len(d), d.max(), "≥ 99% tin", (d <= 0.001).mean() >= 0.99, f"{int((d <= 0.001).sum())}/{len(d)} tin"),
            kq("K0b", "mọi tin |Δ| ≤ 0,01", len(d), d.max(), "≤ 0,01", (d <= 0.01).all()),
            kq("K0b", "(tham khảo) lệch vector câu lớn nhất; số tin |Δ| ≤ 1e-6", len(d), dv, "—", True, f"{int((d <= 1e-6).sum())}/{len(d)} tin")]


if __name__ == "__main__":
    CHE_DO = sys.argv[1]; assert CHE_DO in ("nhe", "nhung")
    say(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} | kiểm khớp PoC, chạy tay, chế độ {CHE_DO} =====")
    chon, mo_ta = chon_50(); say(f"  50 tin: {mo_ta}")
    if CHE_DO == "nhe":
        R = k1(); R += k2_tong(pd.concat([k2_lo(i, min(i + 5000, len(ctx()["b"]))) for i in range(0, len(ctx()["b"]), 5000)])); R += k4()
        R += k0_tong(k0_lo(chon), "K0a")
    else:
        R = k0_tong(k0_lo(chon, L.NhungCau()), "K0b")
    pd.DataFrame(R).to_csv(OUT / f"kiem_khop_tay_{CHE_DO}.csv", index=False, encoding="utf-8-sig")
    say(f"Tổng: {sum(r['dat'] for r in R)}/{len(R)} mục đạt.")
