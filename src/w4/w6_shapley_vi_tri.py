# A2 (decision_log điểm 390; mô tả, tính 1 phép thử): giá trị Shapley của 4 dạng vị trí trên nền L0 của 2a (src/w4/w4_2a_thang_vi_tri.py).
# K1 mức giá khu vực; K2 tọa độ (2 cột); K3 OSM (53 cột); K4 ảnh (55 cột). Đủ 16 tổ hợp; cộng K5 (= v5 = K1234 + hai cờ đọc từ mô tả) để kiểm chiều.
# CẤU HÌNH RẺ cho mọi tổ hợp: V6_PARAMS với n_estimators=400, learning_rate=0.05, n_jobs=4. Chỉ phần CV.
# Kịch bản fold_don_vi_s42 (bootstrap theo nhóm đơn vị) và fold_phuong (bootstrap theo phường). v(S) = R²(L0 + S) − R²(L0).
# KTC: bootstrap 1.000 lần theo cụm (seed 42, như eval_lib.bootstrap_r2); mỗi lần lấy mẫu tính lại cả 16 R² rồi tính Shapley.
# Chạy: python src/w4/w6_shapley_vi_tri.py → results/w4/shapley/*.csv, log_shapley.txt
import sys, time, itertools, math
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w2")
import numpy as np, pandas as pd, lightgbm as lgb
from eval_lib import SEED, ROOT, load_p1, iter_folds_p1, location_features_p1, cluster_p1, git_commit
from features import V2, V5, XY, OSM_P1, SAT_P1, V6_PARAMS, CAT_P1

OUT = ROOT / "results/w4/shapley"; OUT.mkdir(parents=True, exist_ok=True)
LOG = open(OUT / "log_shapley.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | A2 Shapley 4 dạng vị trí, CẤU HÌNH RẺ | điểm 390 | commit {git_commit()} =====")
PRM = dict(V6_PARAMS, n_estimators=400, learning_rate=0.05, n_jobs=4)
VT = ["co_gan_bien", "co_khu_do_thi"]; L0 = [c for c in V2 if c not in VT]; assert len(L0) == len(V2) - 2
DANG = {"K1": [], "K2": XY, "K3": OSM_P1, "K4": SAT_P1}; TEN = {"K1": "mức giá khu vực", "K2": "tọa độ", "K3": "OSM (53 cột)", "K4": "ảnh (55 cột)"}
assert len(OSM_P1) == 53 and len(SAT_P1) == 55 and len(XY) == 2
TO_HOP = [tuple(k for k, z in zip(DANG, bits) if z) for bits in itertools.product([0, 1], repeat=4)]   # 16 tổ hợp
ten_th = lambda S: "L0" if not S else "L0+" + "+".join(S)
CANH = {"fold_don_vi_s42": "don_vi", "fold_phuong": "phuong"}

b = load_p1(with_osm=True, with_sat=True)
for c in CAT_P1: b[c] = b[c].astype("category")
y = b.y.values; cvm = (b.tap == "cv").values; assert cvm.sum() == 43187
say(f"L0 {len(L0)} cột; tham số rẻ: n_estimators {PRM['n_estimators']}, learning_rate {PRM['learning_rate']}, num_leaves {PRM['num_leaves']}")
ref = pd.read_csv(ROOT / "results/w4/w4_2a.csv", encoding="utf-8-sig")
rows_v, rows_s = [], []
for col, scheme in CANH.items():
    t0 = time.time(); pred = {}; folds = list(iter_folds_p1(b, col))
    LOC = {f: location_features_p1(b.iloc[tr], b.iloc[te], y[tr], scheme) for f, tr, te in folds}
    def chay(cols, loc):
        p = np.full(len(b), np.nan)
        for f, tr, te in folds:
            Xtr, Xte = b.iloc[tr][cols], b.iloc[te][cols]
            if loc: Xtr, Xte = Xtr.join(LOC[f][0]), Xte.join(LOC[f][1])
            p[te] = lgb.LGBMRegressor(**PRM).fit(Xtr, y[tr]).predict(Xte)
        return p[cvm]
    for S in TO_HOP:
        pred[S] = chay(L0 + [c for k in S for c in DANG[k]], "K1" in S)
        say(f"  {col} {ten_th(S):18s} xong ({time.time() - t0:.0f} giây)")
    pred["K5"] = chay(V5, True)
    yc = y[cvm]; bcv = b[cvm].reset_index(drop=True)
    cl = pd.factorize(cluster_p1(bcv, scheme))[0]; K = cl.max() + 1; n = np.bincount(cl, minlength=K)
    W = np.vstack([np.ones(K), np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(float)])   # dòng 0 = mẫu gốc
    N, SY, SYY = W @ n, W @ np.bincount(cl, yc, K), W @ np.bincount(cl, yc * yc, K); sst = SYY - SY ** 2 / N
    R2 = {k: 1 - (W @ np.bincount(cl, (yc - p) ** 2, K)) / sst for k, p in pred.items()}
    v = {S: R2[S] - R2[()] for S in TO_HOP}; full = tuple(DANG)
    # kiểm chiều: K5 − L0 bản rẻ so với 2a đủ chuẩn
    d5 = v_k5 = R2["K5"][0] - R2[()][0]; r5 = ref[(ref.kich_ban == col) & (ref.ma == "K5")].iloc[0]
    say(f"  KIỂM {col}: L0 rẻ R² {R2[()][0]:.4f} (2a đủ chuẩn {r5.R2_L0:.4f}); K5 − L0 rẻ {d5:+.4f} (2a đủ chuẩn {r5.dR2:+.4f}) → "
        + ("cùng chiều" if np.sign(d5) == np.sign(r5.dR2) else "KHÔNG cùng chiều"))
    assert np.sign(d5) == np.sign(r5.dR2), "K5 − L0 bản rẻ không cùng chiều 2a: dừng"
    for S in TO_HOP:
        rows_v.append(dict(kich_ban=col, to_hop=ten_th(S), R2=R2[S][0], v=v[S][0], v_lo=np.percentile(v[S][1:], 2.5), v_hi=np.percentile(v[S][1:], 97.5)))
    rows_v.append(dict(kich_ban=col, to_hop="K5 (= v5, rẻ)", R2=R2["K5"][0], v=v_k5, v_lo=np.percentile((R2["K5"] - R2[()])[1:], 2.5),
                       v_hi=np.percentile((R2["K5"] - R2[()])[1:], 97.5)))
    # Shapley (vector theo từng lần bootstrap)
    phi = {}
    for i in DANG:
        khac = [k for k in DANG if k != i]; phi[i] = 0
        for r in range(4):
            for S in itertools.combinations(khac, r):
                wgt = math.factorial(r) * math.factorial(4 - r - 1) / math.factorial(4)
                Si = tuple(k for k in DANG if k in S or k == i)
                phi[i] = phi[i] + wgt * (v[Si] - v[tuple(S)])
    tong = v[full]; assert np.allclose(sum(phi.values()), tong)
    trung = sum(v[(i,)] for i in DANG) - tong; trung5 = sum(v[(i,)] for i in DANG) - (R2["K5"] - R2[()])
    for i in DANG:
        tl = phi[i] / tong * 100
        rows_s.append(dict(kich_ban=col, dang=i, ten=TEN[i], dung_rieng=v[(i,)][0], shapley=phi[i][0], shapley_lo=np.percentile(phi[i][1:], 2.5),
                           shapley_hi=np.percentile(phi[i][1:], 97.5), ti_le_pct=tl[0], ti_le_lo=np.percentile(tl[1:], 2.5), ti_le_hi=np.percentile(tl[1:], 97.5)))
    for ten, arr in [("tổng vị trí v(K1234)", tong), ("phần trùng = Σ đứng riêng − v(K1234)", trung), ("phần trùng so với K5 = Σ đứng riêng − (K5 − L0)", trung5)]:
        rows_s.append(dict(kich_ban=col, dang="", ten=ten, shapley=arr[0], shapley_lo=np.percentile(arr[1:], 2.5), shapley_hi=np.percentile(arr[1:], 97.5)))
    say(f"  {col}: tổng vị trí v(K1234) {tong[0]:+.4f}; phần trùng {trung[0]:+.4f} [{np.percentile(trung[1:], 2.5):+.4f}; {np.percentile(trung[1:], 97.5):+.4f}]")
    for i in DANG:
        r = [x for x in rows_s if x["kich_ban"] == col and x["dang"] == i][0]
        say(f"    {i} {TEN[i]:16s}: đứng riêng {r['dung_rieng']:+.4f} | Shapley {r['shapley']:+.4f} [{r['shapley_lo']:+.4f}; {r['shapley_hi']:+.4f}] | "
            f"{r['ti_le_pct']:.1f}% [{r['ti_le_lo']:.1f}; {r['ti_le_hi']:.1f}] tổng vị trí")
pd.DataFrame(rows_v).to_csv(OUT / "shapley_to_hop.csv", index=False, encoding="utf-8-sig")
pd.DataFrame(rows_s).to_csv(OUT / "shapley_vi_tri.csv", index=False, encoding="utf-8-sig")
say(f"Kết thúc {time.strftime('%H:%M')} (CẤU HÌNH RẺ; phép mô tả)")
LOG.close()
