# PoC: phép kiểm khớp cho cả 3 thành phố (decision_log điểm 401). Các hàm theo lô; poc/chay_dem.py gọi và lưu điểm.
#   K1  mô hình nạp từ file × ma trận đã lưu → dự đoán đã lưu (≤ 1e-6)
#   K2  (TP. HCM, Hà Nội) từng khối cột từ dữ liệu thô: tập khóa (so ma trận đã lưu) + 20.000 tin CV (so bảng đặc trưng, vị trí của df_scope)
#   K4  (TP. HCM, Hà Nội) bộ mã hóa học lại × bản đã lưu (2.000 tin CV, lệch 0)
#   K0a 50 tin, đường một tin, vector câu đã lưu (≤ 1e-6);  TB: TOÀN BỘ tập khóa qua đường một tin (≤ 1e-6)
#   K0b n tin nhúng lại từng tin (≤ 0,001 ở ≥ 99% và ≤ 0,01 mọi tin)
# Không đọc y tập khóa. Kết quả chỉ có số.
import sys, gc
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd, pyarrow.parquet as pq
import lib_poc as L
from kiem_khop import kq, lech, say, RAW_COLS
from eval_lib import LocationEncoder, SEED, ROOT
import w6_7e_lib as E7

TK = ROOT / "cache/w4/tap_khoa"
CF = {"dn": dict(X="nd_v8_dac_trung.parquet", DD="nd_du_doan.parquet", cot="du_doan_v8", scope="data/processed/df_scope_p1.parquet",
                 vec="cache/w4/dn/vec_che.npy", vec_ids="cache/w4/dn/van_ban_che.parquet"),
      "hcm": dict(X="hcm_h8s_dac_trung.parquet", DD="hcm_du_doan.parquet", cot="du_doan_h8s", scope="data/processed/df_scope_hcm.parquet",
                  vec="cache/w4/hcm/vec_che.npy", vec_ids="cache/w4/hcm/van_ban_che.parquet", vb="cache/w4/hcm/van_ban_che.parquet",
                  folds="results/w4/hcm_folds.parquet", tab="data/interim/hcm_tab_features.parquet"),
      "hn": dict(X="hn_7e_dac_trung.parquet", DD="hn_du_doan.parquet", cot="du_doan_hn_7e", scope="data/processed/df_scope_hn.parquet",
                 vb="cache/w4/hn_khoa/van_ban_che.parquet", folds="results/w4/hn/hn_folds.parquet", tab="data/interim/hn_tab_features.parquet")}
_CTX = {}

def ctx(tp):
    """Tập khóa của thành phố: ma trận, dự đoán đã lưu, dòng thô (theo thứ tự ma trận), vector câu đã lưu (nếu có)."""
    if tp in _CTX: return _CTX[tp]
    c = CF[tp]; XK = pd.read_parquet(TK / c["X"]); DD = pd.read_parquet(TK / c["DD"]); assert (DD.id.values == XK.id.values).all()
    t = pq.read_table(ROOT / c["scope"], columns=RAW_COLS + ["id"]); ids = t.column("id").to_numpy(zero_copy_only=False)
    pos = pd.Series(np.arange(len(ids)), index=ids).loc[XK.id.values].values
    S = t.take(pos).to_pandas(); del t; assert (S.id.values == XK.id.values).all()
    VK = None
    if "vec" in c:
        vi = pd.read_parquet(ROOT / c["vec_ids"], columns=["id"]).id.values
        VK = np.load(ROOT / c["vec"])[pd.Series(np.arange(len(vi)), index=vi).loc[XK.id.values].values]
    _CTX[tp] = dict(XK=XK, y_luu=DD[c["cot"]].values, S=S, VK=VK, FE=L.nap(tp)["feats"]); return _CTX[tp]

def bo(tp):
    _CTX.pop(tp, None); gc.collect()

def ban_ghi(S, j):
    return {k: S[k].iat[j] for k in RAW_COLS}

# ---------------------------------------------------------------- K1
def k1(tp):
    C = ctx(tp); p = L.du_doan(L.rap({c: C["XK"][c].tolist() for c in C["FE"]}, tp), tp); d = lech(p, C["y_luu"])
    return [kq(f"{tp} K1", "mô hình từ file × ma trận đã lưu", len(p), d, "≤ 1e-6", d <= 1e-6)]

# ---------------------------------------------------------------- đường một tin, theo lô (K0a, TB, K0b)
def chon(tp, n):
    nk = len(ctx(tp)["XK"]); return np.sort(np.random.default_rng(SEED).choice(nk, min(n, nk), replace=False))

def mot_tin_lo(tp, js, nhung=None, shap=False):
    """Mỗi j: |Δ dự đoán| so với đã lưu; lệch lớn nhất theo nhóm cột; lệch vector câu (K0b); từ chối (nếu có)."""
    C = ctx(tp); XK, out = C["XK"], []
    for j in js:
        vec = None if (nhung is not None or C["VK"] is None) else C["VK"][j]
        r = L.du_doan_mot_tin(ban_ghi(C["S"], j), vec=vec, nhung=nhung, tp=tp, shap=shap)
        if r["tu_choi"]:
            out.append(dict(dy=np.inf, tu_choi=r["tu_choi"], nhom={}, dv=0.0)); continue
        nhom = {}
        for c in C["FE"]:
            dd = (0.0 if str(r["X"][c].iloc[0]) == str(XK[c].iat[j]) else np.inf) if c in ("loai", "huong") else lech([r["X"][c].iloc[0]], [XK[c].iat[j]])
            g = L.COT_NHOM[c]; nhom[g] = max(nhom.get(g, 0.0), dd)
        out.append(dict(dy=abs(r["y"] - float(C["y_luu"][j])), tu_choi=None, nhom=nhom,
                        dv=float(np.abs(r["vec"] - C["VK"][j]).max()) if (nhung is not None and C["VK"] is not None) else 0.0))
    return out

def tong_mot_tin(tp, ds, phep, nguong="1e-6"):
    d = np.array([x["dy"] for x in ds]); tc = sum(x["tu_choi"] is not None for x in ds); nhom = {}
    for x in ds:
        for g, v in x["nhom"].items(): nhom[g] = max(nhom.get(g, 0.0), v)
    for g, v in nhom.items():
        if v > 0: say(f"    {tp} {phep} nhóm cột '{g}': lệch lớn nhất {v:.3e}")
    if nguong == "1e-6":
        return [kq(f"{tp} {phep}", "dự đoán một tin (vector câu đã lưu)" if ctx(tp)["VK"] is not None else "dự đoán một tin", len(d), d.max(), "≤ 1e-6 mọi tin",
                   (d <= 1e-6).all(), f"{int((d <= 1e-6).sum()):,}/{len(d):,} tin đạt; từ chối {tc}")]
    dv = max(x["dv"] for x in ds)
    return [kq(f"{tp} {phep}", "tỉ lệ tin |Δ| ≤ 0,001", len(d), d.max(), "≥ 99% tin", (d <= 0.001).mean() >= 0.99, f"{int((d <= 0.001).sum()):,}/{len(d):,} tin"),
            kq(f"{tp} {phep}", "mọi tin |Δ| ≤ 0,01", len(d), d.max(), "≤ 0,01", (d <= 0.01).all(), f"từ chối {tc}"),
            kq(f"{tp} {phep}", "(tham khảo) lệch vector câu lớn nhất; số tin |Δ| ≤ 1e-6", len(d), dv, "—", True, f"{int((d <= 1e-6).sum()):,}/{len(d):,} tin")]

# ---------------------------------------------------------------- K2 (TP. HCM, Hà Nội)
def k2_dong(tp):
    """Dòng kiểm: (nguồn, chỉ số). Tập khóa: chỉ số trong ma trận; 20.000 tin CV ngẫu nhiên (seed 42): chỉ số trong df_scope."""
    F = pd.read_parquet(ROOT / CF[tp]["folds"], columns=["tap"]); cv = np.flatnonzero((F.tap == "cv").values)
    s = np.sort(np.random.default_rng(SEED).choice(cv, 20000, replace=False))
    return [("khoa", j) for j in range(len(ctx(tp)["XK"]))] + [("cv", int(i)) for i in s]

def k2_lo(tp, rows):
    C = ctx(tp); ik = [j for n, j in rows if n == "cv"]; Scv = None
    if ik:
        t = pq.read_table(ROOT / CF[tp]["scope"], columns=RAW_COLS + ["id", "quan", "phuong", "don_vi"]); Scv = t.take(ik).to_pandas(); del t
    out, m = [], {i: k for k, i in enumerate(ik)}
    for n, j in rows:
        r = ban_ghi(C["S"], j) if n == "khoa" else ban_ghi(Scv, m[j])
        o, ng = L.dac_trung_bang(r); dv = L.dinh_vi(r, tp)
        rec = {"nguon_dong": n, "j": j, "id": (C["S"].id.iat[j] if n == "khoa" else Scv.id.iat[m[j]]), **o, **{f"nguon_{k}": v for k, v in ng.items()},
               **{f"dv_{k}": dv[k] for k in ("quan", "phuong", "unit_cv", "tu_choi")}}
        if n == "cv": rec.update(sc_quan=Scv.quan.iat[m[j]], sc_phuong=Scv.phuong.iat[m[j]], sc_don_vi=Scv.don_vi.iat[m[j]])
        out.append(rec)
    return pd.DataFrame(out)

def k2_tong(tp, P):
    C = ctx(tp); XK, FE, R = C["XK"], C["FE"], []
    tf = pd.read_parquet(ROOT / CF[tp]["tab"]).set_index("id").loc[P.id.values].reset_index()
    for c in L.COT_SO:
        R.append(kq(f"{tp} K2", f"đặc trưng bảng: {c} (hợp nhất)", len(P), lech(P[c], tf[c]), "bằng nhau", lech(P[c], tf[c]) == 0))
        n_ng = int((P[f"nguon_{c}"].values != tf[f"{c}_nguon"].values).sum()); R.append(kq(f"{tp} K2", f"nguồn của {c}", len(P), n_ng, "0 tin khác", n_ng == 0))
    l_f = max(lech(P[c], tf[c]) for c in list(L.rex.FLAGS) + ["co_toa_can_ho"]); R.append(kq(f"{tp} K2", "14 cờ", len(P), l_f, "bằng nhau", l_f == 0))
    tc = int(P.dv_tu_choi.notna().sum()); R.append(kq(f"{tp} K2", "định vị: số tin bị từ chối", len(P), tc, "0", tc == 0))
    cvp = P[P.nguon_dong == "cv"]
    n_v = int((cvp.dv_quan.values != cvp.sc_quan.values).sum() + (cvp.dv_phuong.values != cvp.sc_phuong.values).sum() + (cvp.dv_unit_cv.values != cvp.sc_don_vi.values).sum())
    R.append(kq(f"{tp} K2", "quận, phường, đơn vị (tin CV) so với df_scope", len(cvp), n_v, "0 ô khác", n_v == 0))
    kp = P[P.nguon_dong == "khoa"].sort_values("j").reset_index(drop=True); assert (kp.j.values == np.arange(len(XK))).all()
    for c in ["ln_area", "la_dat", "mt_tren_can_dt", "ln_road", "floor_count", "bedroom_count", "bathroom_count", "thang_idx"] + [c for c in L.rex.FLAGS if c in FE] + ["co_toa_can_ho"]:
        if lech(kp[c], XK[c]) != 0: R.append(kq(f"{tp} K2", f"cột {c} (tập khóa) so với ma trận", len(kp), lech(kp[c], XK[c]), "bằng nhau", False))
    l_t = max(lech(kp[c], XK[c]) for c in ["ln_area", "la_dat", "mt_tren_can_dt", "ln_road", "floor_count", "bedroom_count", "bathroom_count", "thang_idx"] + [c for c in L.rex.FLAGS if c in FE] + ["co_toa_can_ho"])
    R.append(kq(f"{tp} K2", "cột bảng và cờ (tập khóa) so với ma trận", len(kp), l_t, "bằng nhau", l_t == 0))
    n_c = sum(int((kp[c].astype(str).values != XK[c].astype(str).values).sum()) for c in ("loai", "huong"))
    R.append(kq(f"{tp} K2", "loai, huong (tập khóa)", len(kp), n_c, "0 ô khác", n_c == 0))
    TE = L.muc_gia([{"quan": a, "phuong": b, "unit_cv": u} for a, b, u in zip(kp.dv_quan, kp.dv_phuong, kp.dv_unit_cv)], tp)
    l_te = max(lech(TE[c], XK[c]) for c in TE.columns); R.append(kq(f"{tp} K2", "mức giá khu vực (4 cột, tập khóa)", len(kp), l_te, "≤ 1e-9", l_te <= 1e-9))
    vb = pd.read_parquet(ROOT / CF[tp]["vb"]).set_index("id").loc[XK.id.values].van_ban.values
    VB = [L.van_ban(C["S"]["name"].iat[j], C["S"]["description"].iat[j]) for j in range(len(XK))]
    n_che = int(sum(a[0] != t for a, t in zip(VB, vb))); del vb
    R.append(kq(f"{tp} K2", "văn bản đã che (so chuỗi)", len(kp), n_che, "0 chuỗi khác", n_che == 0))
    sR, _ = L.diem_ridge([a[1] for a in VB], tp); R.append(kq(f"{tp} K2", "txt_ridge", len(kp), lech(sR, XK.txt_ridge), "≤ 1e-9", lech(sR, XK.txt_ridge) <= 1e-9))
    DC = E7.dieu_che(kp[["ln_area", "mt_tren_can_dt", "floor_count"]], [a[1] for a in VB]); l_dc = max(lech(DC[c], XK[c]) for c in E7.DC_COLS)
    R.append(kq(f"{tp} K2", "15 cột điều chế", len(kp), l_dc, "bằng nhau", l_dc == 0))
    cot = {c: kp[c].tolist() for c in FE if c in kp.columns}; cot.update({c: TE[c].tolist() for c in TE.columns})
    if C["VK"] is not None:
        TP_ = L.pca_van_ban(C["VK"], tp); l_p = max(lech(TP_[:, k], XK[c]) for k, c in enumerate(L.TXT))
        R.append(kq(f"{tp} K2", "PCA văn bản (vector đã lưu)", len(kp), l_p, "≤ 1e-6", l_p <= 1e-6)); cot.update({c: TP_[:, k].tolist() for k, c in enumerate(L.TXT)})
    cot["txt_ridge"] = list(sR); cot.update({c: DC[c].tolist() for c in E7.DC_COLS})
    Xb = L.rap(cot, tp); d = lech(L.du_doan(Xb, tp), C["y_luu"])
    R.append(kq(f"{tp} K2", "dự đoán từ ma trận ráp theo lô", len(kp), d, "≤ 1e-6", d <= 1e-6))
    return R

# ---------------------------------------------------------------- K4 (TP. HCM, Hà Nội)
def k4(tp):
    t = pq.read_table(ROOT / CF[tp]["scope"], columns=["quan", "phuong", "don_vi", "y"]).to_pandas()
    F = pd.read_parquet(ROOT / CF[tp]["folds"], columns=["tap"]); cvm = (F.tap == "cv").values
    b = pd.DataFrame({"quan": t.quan.values, "phuong": t.phuong.values, "unit_cv": t.don_vi.values})
    enc = LocationEncoder().fit(b.iloc[np.flatnonzero(cvm)], t.y.values[cvm])
    s = np.random.default_rng(SEED).choice(np.flatnonzero(cvm), 2000, replace=False)
    A = enc.transform(b.iloc[s]); B = L.nap(tp)["enc"].transform(b.iloc[s]); l4 = max(lech(A[c], B[c]) for c in A.columns)
    return [kq(f"{tp} K4", "bộ mã hóa học lại × bản đã lưu (tin CV)", 2000, l4, "0", l4 == 0, f"{int((A.n_unit_train > 0).sum())} tin có đơn vị đã thấy")]
