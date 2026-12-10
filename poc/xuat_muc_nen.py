# PoC (decision_log điểm 423): bảng "mức nền khu vực" cho khối so sánh trên màn Định giá. Không học lại, không đổi lõi (lib_poc.py) hay mô hình.
#   - Khoảng giá phổ biến: p10 / trung vị / p90 giá rao thật (triệu/m²) của PHẦN CV, theo khu vực.
#   - Mức điển hình của mô hình: trung bình ln(giá đoán) và trung bình SHAP theo nhóm (lib_poc.NHOM) trên tin TẬP KHÓA của khu vực
#     (dự đoán đã lưu lúc chấm; tổng SHAP = dự đoán đã lưu ≤ 1e-6). Không đọc file id tập khóa; tập khóa = cột tap.
#   - Khu vực, ba cấp: phuong_loai (phường × loại hình), phuong_nhom (phường × Đất/nhà ở), quan_nhom (quận × Đất/nhà ở).
#   - Lịch sử giá: trung vị giá rao theo tháng (phần CV), mọi cấp, kèm số tin.
# Chạy từ thư mục gốc: C:\Users\ADMIN\miniconda3\python.exe poc/xuat_muc_nen.py [dn,hcm,hn]
#   → poc/data*/muc_nen_khu_vuc.parquet, poc/data*/muc_nen_thang.parquet (ngoài git); log results/w4/poc/log_xuat_muc_nen.txt
import sys, time, unicodedata
sys.path.insert(0, "poc")
import numpy as np, pandas as pd, pyarrow.parquet as pq, lightgbm as lgb
import lib_poc as L
from eval_lib import ROOT, NFC

PHAN = sys.argv[1].split(",") if len(sys.argv) > 1 else ["dn", "hcm", "hn"]
LOG = open(ROOT / "results/w4/poc/log_xuat_muc_nen.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, file=LOG, flush=True)
    try: print(s, flush=True)
    except Exception: pass
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} | xuất mức nền khu vực (điểm 423) | {PHAN} =====")
TK = ROOT / "cache/w4/tap_khoa"
NHOM_LOAI = lambda loai: np.where(pd.Series(loai).values == "Đất", "Đất", "nhà ở")
CAP = {"phuong_loai": ("phuong", "loai"), "phuong_nhom": ("phuong", "nhom"), "quan_nhom": ("quan", "nhom")}
GROUPS = list(L.NHOM)


def bang_cv(cv):
    """cv: DataFrame quan, phuong, loai, nhom, y (ln triệu/m²), thang 'MM/YYYY' → (bảng khoảng giá theo cấp, bảng theo tháng)."""
    rows, rows_t = [], []
    for cap, (k1, k2) in CAP.items():
        g = cv.groupby([k1, k2]).y
        q = g.quantile([0.1, 0.5, 0.9]).unstack()
        t = pd.DataFrame({"cap": cap, "khoa": q.index.get_level_values(0), "loai_nhom": q.index.get_level_values(1), "n_cv": g.size().loc[q.index].values,
                          "p10": np.exp(q[0.1].values), "p50": np.exp(q[0.5].values), "p90": np.exp(q[0.9].values)})
        rows.append(t)
        gt = cv.groupby([k1, k2, "thang"]).y
        tt = pd.DataFrame({"n": gt.size(), "trung_vi": np.exp(gt.median())}).reset_index()
        tt.columns = ["khoa", "loai_nhom", "thang", "n", "trung_vi"]; tt.insert(0, "cap", cap); rows_t.append(tt)
    return pd.concat(rows, ignore_index=True), pd.concat(rows_t, ignore_index=True)


def bang_khoa(kh):
    """kh: DataFrame quan, phuong, loai, nhom, du_doan (ln), shap|<nhóm> → f̄, φ̄ theo cấp."""
    sc = [f"shap|{g}" for g in GROUPS]
    rows = []
    for cap, (k1, k2) in CAP.items():
        g = kh.groupby([k1, k2])
        m = g[["du_doan"] + sc].mean(); m.columns = ["f_tb"] + [f"phi_tb|{x}" for x in GROUPS]
        m["n_khoa"] = g.size(); m = m.reset_index().rename(columns={k1: "khoa", k2: "loai_nhom"}); m.insert(0, "cap", cap); rows.append(m)
    return pd.concat(rows, ignore_index=True)


for tp in PHAN:
    D = L.TP_DIR[tp]; t0 = time.time(); say(f"\n--- {tp} ({D.name}) ---")
    if tp == "dn":
        from eval_lib import load_p1
        b = load_p1(with_osm=False)
        S = pd.read_parquet(ROOT / "data/processed/df_scope_p1.parquet", columns=["district_name", "ward_name", "property_type_name", "published_at"])
        assert (S.index.values == b.scope_row.values).all()
        cvm = (b.tap == "cv").values
        ph = S.ward_name.map(NFC).values; assert (ph == b.phuong.values).all(), "phường df_scope_p1 khác load_p1"
        cv = pd.DataFrame({"quan": S.district_name.map(NFC).values[cvm], "phuong": ph[cvm], "loai": S.property_type_name.values[cvm],
                           "y": b.y.values[cvm], "thang": S.published_at.dt.strftime("%m/%Y").values[cvm]})
        T = pd.read_parquet(D / "tap_khoa_tra.parquet")
        man = pd.read_csv(D / "MANIFEST_POC.csv", encoding="utf-8-sig").set_index("file")
        assert L.md5_file(D / "tap_khoa_tra.parquet") == man.loc["tap_khoa_tra.parquet", "md5"], "md5 tap_khoa_tra lệch: dừng"
        phi_sum = T.hang_so.values + T[[f"shap|{g}" for g in GROUPS]].sum(axis=1).values
        lech = np.abs(phi_sum - T.du_doan_v8.values).max(); say(f"tap_khoa_tra: {len(T):,} tin; |hằng số + Σ SHAP − dự đoán| lớn nhất {lech:.1e}"); assert lech <= 1e-6
        kh = pd.DataFrame({"quan": T.quan.values, "phuong": T.phuong.values, "loai": T.loai.values, "du_doan": T.du_doan_v8.values})
        for g in GROUPS: kh[f"shap|{g}"] = T[f"shap|{g}"].values
        hang_so = T.hang_so.values
    else:
        C = {"hcm": dict(mo="hcm_h8s", dd="du_doan_h8s", folds="results/w4/hcm_folds.parquet"),
             "hn": dict(mo="hn_7e", dd="du_doan_hn_7e", folds="results/w4/hn/hn_folds.parquet")}[tp]
        mn = pd.read_csv(TK / f"manifest_{tp}.csv", encoding="utf-8-sig").set_index("file")
        F_MO, F_X, F_DD = f"{C['mo']}_lightgbm.txt", f"{C['mo']}_dac_trung.parquet", f"{tp}_du_doan.parquet"
        for f in (F_MO, F_X, F_DD): assert L.md5_file(TK / f) == mn.loc[f, "md5"], f"md5 {f} lệch: dừng"
        assert L.md5_file(TK / F_MO) == L.md5_file(D / "mo_hinh.txt"), "mô hình của demo khác mô hình đã chấm"
        d = pq.read_table(ROOT / f"data/processed/df_scope_{tp}.parquet", columns=["id", "quan", "phuong", "property_type_name", "published_at", "y"]).to_pandas()
        Fd = pd.read_parquet(ROOT / C["folds"], columns=["id", "tap"]); assert (Fd.id.values == d.id.values).all()
        cvm = (Fd.tap == "cv").values; khm = (Fd.tap == "khoa").values; del Fd
        cv = pd.DataFrame({"quan": d.quan.astype(str).values[cvm], "phuong": d.phuong.astype(str).values[cvm], "loai": d.property_type_name.values[cvm],
                           "y": d.y.values[cvm], "thang": pd.to_datetime(d.published_at.values[cvm]).strftime("%m/%Y")})
        XK = pd.read_parquet(TK / F_X); DD = pd.read_parquet(TK / F_DD)
        assert (XK.id.values == d.id.values[khm]).all() and (DD.id.values == XK.id.values).all()
        bst = lgb.Booster(model_file=str(D / "mo_hinh.txt")); FE = bst.feature_name(); Xm = XK[FE].copy()
        for i, c in enumerate(["loai", "huong"]): Xm[c] = pd.Categorical(Xm[c].astype(str), categories=bst.pandas_categorical[i])
        phi = bst.predict(Xm, pred_contrib=True, num_threads=4)
        lech = np.abs(phi.sum(1) - DD[C["dd"]].values).max(); say(f"SHAP tập khóa: {len(XK):,} tin; |tổng SHAP − dự đoán đã lưu| lớn nhất {lech:.1e}"); assert lech <= 1e-6
        P = pd.DataFrame(phi[:, :-1], columns=FE)
        kh = pd.DataFrame({"quan": d.quan.astype(str).values[khm], "phuong": d.phuong.astype(str).values[khm], "loai": d.property_type_name.values[khm],
                           "du_doan": DD[C["dd"]].values})
        for g in GROUPS: kh[f"shap|{g}"] = P[[c for c in L.NHOM[g] if c in P]].sum(axis=1).values
        hang_so = phi[:, -1]; del XK, Xm, P, phi
    assert np.ptp(hang_so) <= 1e-12, "hằng số SHAP không như nhau ở mọi tin"
    for t in (cv, kh): t["nhom"] = NHOM_LOAI(t.loai)
    say(f"phần CV {len(cv):,} tin; tập khóa {len(kh):,} tin; hằng số SHAP {hang_so[0]:.6f}")
    K, TH = bang_cv(cv)
    M = bang_khoa(kh)
    K = K.merge(M, on=["cap", "khoa", "loai_nhom"], how="outer")
    K["n_cv"] = K.n_cv.fillna(0).astype(int); K["n_khoa"] = K.n_khoa.fillna(0).astype(int); K["hang_so"] = float(hang_so[0])
    # kiểm: f̄ = hằng số + Σ φ̄ (phép tách đúng tuyệt đối)
    ok = K.f_tb.notna(); lech = np.abs(K.f_tb[ok] - K.hang_so[ok] - K.loc[ok, [f"phi_tb|{g}" for g in GROUPS]].sum(axis=1)).max()
    say(f"|f̄ − hằng số − Σ φ̄| lớn nhất: {lech:.1e}"); assert lech <= 1e-9
    K.to_parquet(D / "muc_nen_khu_vuc.parquet", index=False); TH.to_parquet(D / "muc_nen_thang.parquet", index=False)
    say(f"đã ghi {D.name}/muc_nen_khu_vuc.parquet ({len(K):,} dòng; md5 {L.md5_file(D / 'muc_nen_khu_vuc.parquet')}), "
        f"{D.name}/muc_nen_thang.parquet ({len(TH):,} dòng; md5 {L.md5_file(D / 'muc_nen_thang.parquet')})")
    # mô tả: mỗi tin phần CV, nếu đem định giá, rơi vào cấp nào (cấp đầu tiên có n_cv ≥ 30 và n_khoa ≥ 30)
    Ki = K.set_index(["cap", "khoa", "loai_nhom"])
    def cap_cua(r):
        for cap, (k1, k2) in CAP.items():
            key = (cap, r[k1], r[k2])
            if key in Ki.index and Ki.loc[key, "n_cv"] >= 30 and Ki.loc[key, "n_khoa"] >= 30: return cap
        return "không đủ"
    u = cv.drop_duplicates(["quan", "phuong", "loai"]).copy(); u["cap"] = u.apply(cap_cua, axis=1)
    w = cv.groupby(["quan", "phuong", "loai"]).size().rename("n").reset_index().merge(u[["quan", "phuong", "loai", "cap"]], on=["quan", "phuong", "loai"])
    say("cấp dùng khi định giá (theo tin phần CV): " + "; ".join(f"{c} {v / w.n.sum():.1%}" for c, v in w.groupby("cap").n.sum().items()))
    say(f"thời gian {time.time() - t0:.0f} giây")
LOG.close()
