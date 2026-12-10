# W4 2a (decision_log điểm 212–214; docs/w4/SPEC_TUAN4.md mục 2a): bậc thang vị trí. 12 PHÉP PHÂN TÍCH (6 phép so × 2 kịch bản).
# L0 = V2 − {co_gan_bien, co_khu_do_thi}, không mức giá khu vực. K1 mức giá khu vực; K2 tọa độ; K3 OSM; K4 ảnh; K6 hai cờ vị trí đọc từ mô tả;
# K5 = v5 (dùng lại dự đoán ngoài fold nếu md5 khớp registry). Tham số PARAMS_V4. Chỉ phần CV. Kịch bản fold_don_vi_s42 và fold_phuong.
# Chạy: python src/w4/w4_2a_thang_vi_tri.py → results/w4/w4_2a.csv, log_w4_2a.txt; dự đoán ngoài fold results/w2/oof_p1/w4_2a_*; dòng mới trong registry.
import sys, time
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, lightgbm as lgb
from eval_lib import load_p1, read_oof, iter_folds_p1, bootstrap_p1, cluster_p1, metrics, md5_inputs, SEED, ROOT
from features import V2, V5, XY, OSM_P1, SAT_P1, CAT_P1
import p1_model_lib as M

LOG = open(ROOT / "results/w4/log_w4_2a.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

VT = ["co_gan_bien", "co_khu_do_thi"]
L0 = [c for c in V2 if c not in VT]
assert len(L0) == len(V2) - 2
MO_HINH = {"L0": (L0, False), "K1": (L0, True), "K2": (L0 + XY, False), "K3": (L0 + OSM_P1, False), "K4": (L0 + SAT_P1, False), "K6": (L0 + VT, False)}
TEN = {"K1": "mức giá khu vực", "K2": "tọa độ", "K3": "OSM", "K4": "ảnh (55 cột)", "K5": "cả năm dạng (= v5)", "K6": "vị trí đọc từ mô tả"}
CANH = {"fold_don_vi_s42": "don_vi", "fold_phuong": "phuong"}


class D2a(M.Data):
    def __init__(self):
        b = load_p1(with_osm=True, with_sat=True)
        for c in CAT_P1:
            b[c] = b[c].astype("category")
        self.b, self.y = b, b.y.values
        self.cv = (b.tap == "cv").values
        assert self.cv.sum() == 43187
        self._loc = {}

    def run(self, cols, col, use_loc):
        b, y = self.b, self.y
        p = np.full(len(b), np.nan)
        for f, tr, te in iter_folds_p1(b, col):
            Xtr, Xte = b.iloc[tr][cols], b.iloc[te][cols]
            if use_loc:
                Ltr, Lte = self.loc_feats(col, f, tr, te)
                Xtr, Xte = Xtr.join(Ltr), Xte.join(Lte)
            p[te] = lgb.LGBMRegressor(**M.PARAMS_V4).fit(Xtr, y[tr]).predict(Xte)
        return p


D = D2a()
say(f"L0: {len(L0)} cột (V2 bỏ {VT}); K2 +{len(XY)}, K3 +{len(OSM_P1)}, K4 +{len(SAT_P1)}, K6 +{len(VT)}; tham số PARAMS_V4")
# K5: md5 của 7 file đầu vào so với dòng v5 trong registry
reg = pd.read_csv(ROOT / "results/w2/registry.csv", encoding="utf-8-sig")
hien = md5_inputs()
cot = {"md5_df_scope_p1": "df_scope_p1", "md5_groups_p1": "groups_p1", "md5_folds_p1": "folds_p1", "md5_tab_features_p1": "tab_features_p1",
       "md5_osm_p1": "osm_p1", "md5_sat_p1": "sat_p1", "md5_unit_xy_p1": "unit_xy_p1"}
cvm = D.cv
y = D.y[cvm]; bcv = D.b[cvm].reset_index(drop=True)
rows = []
for col, scheme in CANH.items():
    pred = {}
    for ma, (cols, loc) in MO_HINH.items():
        t0 = time.time()
        p = D.run(cols, col, loc)
        r = D.save_run(f"w4_2a_{ma}", col, p, f"W4 2a (điểm 212–214): {ma} {'L0' if ma == 'L0' else '= L0 + ' + TEN[ma]}, PARAMS_V4")
        pred[ma] = p[cvm]
        say(f"{col:16s} {ma}: R² {r['R2']:.4f} ({time.time() - t0:.0f} giây)")
    dong = reg[(reg.bac == "v5") & (reg.lan_chia == col)].iloc[-1]
    khop = all(dong[c] == hien[k] for c, k in cot.items())
    if khop:
        d = read_oof(f"results/w2/oof_p1/v5__{col}.parquet").set_index("scope_row").loc[bcv.scope_row]
        assert np.allclose(d.y.values, y) and d.pred.notna().all()
        pred["K5"] = d.pred.values
        say(f"{col:16s} K5: dùng lại dự đoán của v5 (md5 7 file khớp registry); R² {metrics(y, pred['K5'])['R2']:.4f}")
    else:
        p = D.run(V5, col, True); D.save_run("w4_2a_K5", col, p, "W4 2a: K5 = V5 chạy lại (md5 không khớp)"); pred["K5"] = p[cvm]
        say(f"{col:16s} K5: md5 KHÔNG khớp registry → chạy lại V5")
    # bootstrap theo cặp với L0 (theo nhóm đơn vị; phường ở kịch bản phường chưa thấy)
    bs = bootstrap_p1(y, pred, bcv, scheme, base="L0").set_index("mô_hình")
    # ΔMAE thang gốc (triệu đồng/m²), cùng bộ trọng số
    cl = pd.factorize(cluster_p1(bcv, scheme))[0]; K = cl.max() + 1
    Wb = np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(float)
    n = np.bincount(cl, minlength=K)
    ae = {k: np.bincount(cl, np.abs(np.exp(v) - np.exp(y)), K) for k, v in pred.items()}
    mae_b = {k: (Wb @ a) / (Wb @ n) for k, a in ae.items()}
    r2 = {k: metrics(y, v)["R2"] for k, v in pred.items()}
    mae = {k: np.abs(np.exp(v) - np.exp(y)).mean() for k, v in pred.items()}
    for ma in ["K1", "K2", "K3", "K4", "K6", "K5"]:
        dm = mae_b[ma] - mae_b["L0"]
        rows.append(dict(kich_ban=col, ma=ma, dang=TEN[ma], R2_L0=r2["L0"], R2=r2[ma], dR2=r2[ma] - r2["L0"], lo=bs.loc[ma, "dR2_lo"], hi=bs.loc[ma, "dR2_hi"],
                         dMAE=mae[ma] - mae["L0"], dMAE_lo=np.percentile(dm, 2.5), dMAE_hi=np.percentile(dm, 97.5)))
T = pd.DataFrame(rows)
T["ti_le_tren_K5"] = T.dR2 / T.kich_ban.map(T[T.ma == "K5"].set_index("kich_ban").dR2)
T["ket_luan"] = np.where(T.lo > 0, "có đóng góp khi đứng riêng", np.where(T.hi < 0, "làm kém", "không phân biệt được với 0"))
T.to_csv(ROOT / "results/w4/w4_2a.csv", index=False, encoding="utf-8-sig")
say("\n=== ΔR² so với L0 (KTC 95%), ΔMAE triệu đồng/m² ===")
for r in T.itertuples():
    say(f"  {r.kich_ban:16s} {r.ma} {r.dang:22s} R² {r.R2:.4f} | ΔR² {r.dR2:+.4f} [{r.lo:+.4f}; {r.hi:+.4f}] | ΔMAE {r.dMAE:+.2f} [{r.dMAE_lo:+.2f}; {r.dMAE_hi:+.2f}] | "
        f"{r.ti_le_tren_K5:.0%} của K5 | {r.ket_luan}")
for col in CANH:
    t = T[T.kich_ban == col].set_index("ma")
    say(f"{col}: R² L0 {t.R2_L0.iloc[0]:.4f}; tổng đứng riêng (K1+K2+K3+K4+K6) {t.loc[['K1','K2','K3','K4','K6'], 'dR2'].sum():+.4f}; "
        f"K5 {t.loc['K5', 'dR2']:+.4f}; mức trùng (mô tả) {t.loc[['K1','K2','K3','K4','K6'], 'dR2'].sum() - t.loc['K5', 'dR2']:+.4f}")
LOG.close()
