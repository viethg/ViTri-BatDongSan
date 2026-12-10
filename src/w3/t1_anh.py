# T1 (sổ việc tuần 3): tách đóng góp của ảnh. Khai báo: decision_log.md điểm 109–115 (commit ac52505).
# Phép MÔ TẢ, không dùng để đổi mô hình cuối. Chỉ PHẦN CV, kịch bản chính, lần chia s42, seed 42, tham số bậc thang PARAMS_V4.
# Chế độ:
#   buoc0 : chạy lại v4, v5 (PARAMS_V4), so với OOF đã lưu của tuần 2; lệch > 1e-9 thì dừng. Không ghi registry. (điểm dừng 1)
#   chay  : 5 lượt mới (w3_t1_*), ghi OOF + registry qua save_run; tính M1–M6, bảng, hình. (điểm dừng 2)
# Chạy từ thư mục gốc: PYTHONIOENCODING=utf-8 C:\Users\ADMIN\miniconda3\python.exe src/w3/t1_anh.py <chế độ>
import sys, time
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import load_p1, read_oof, bootstrap_p1, cluster_p1, metrics, git_commit, SEED, ROOT
from features import V2, V3, V4, V5, SAT_PCA, SAT_IDX, SAT_P1, CAT_P1
from p1_model_lib import Data, PARAMS_V4

MODE = sys.argv[1]
COL = "fold_don_vi_s42"
OUT = ROOT / "results/w3"
OUT.mkdir(parents=True, exist_ok=True)
LOG = open(OUT / "log_t1_anh.txt", "a", encoding="utf-8")
TRAN = 0.036   # trần cấp đơn vị (decision_log điểm 40, 97); tính từ sai số v6, chỉ là khung tham chiếu (điểm 112)


def say(s=""):
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


class DataSat(Data):
    """Như p1_model_lib.Data nhưng nạp thêm cột ảnh (with_sat=True). Không sửa file W2."""
    def __init__(self):
        b = load_p1(with_osm=True, with_sat=True)
        for c in CAT_P1:
            b[c] = b[c].astype("category")
        self.b, self.y = b, b.y.values
        self.cv = (b.tap == "cv").values
        assert self.cv.sum() == 43187
        self._loc = {}


# nhóm cột ảnh (điểm 110)
PHO, DH = SAT_IDX[:19], SAT_IDX[19:]
assert len(SAT_PCA) == 32 and len(PHO) == 19 and len(DH) == 4 and PHO[-1] == "s2_ndvi_dolech_500m"
assert DH == ["do_cao_m", "do_cao_tb_500m", "do_cao_so_voi_1500m", "do_doc_tb_500m"]
assert SAT_P1 == SAT_IDX + SAT_PCA and V5 == V4 + SAT_P1

say(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} | T1 chế độ {MODE} | commit {git_commit()} =====")
say(f"Tham số: {PARAMS_V4}")
D = DataSat()


def saved(tag):
    t = read_oof(f"results/w2/oof_p1/{tag}__{COL}.parquet")
    p = np.full(len(D.b), np.nan); p[t.scope_row.values] = t.pred.values
    return p


if MODE == "buoc0":
    for tag, cols in [("v4", V4), ("v5", V5)]:
        t0 = time.time()
        p = D.run_gbm(cols, COL, PARAMS_V4)
        q = saved(tag)
        m = ~np.isnan(q)
        assert (~np.isnan(p) == m).all(), f"{tag}: tập tin có dự đoán khác"
        d = np.abs(p[m] - q[m]).max()
        r = metrics(D.y[m], p[m])
        say(f"Bước 0 {tag} ({len(cols)} cột, {time.time() - t0:.0f} giây): n {m.sum()}, R² chạy lại {r['R2']:.10f}, "
            f"R² từ OOF đã lưu {metrics(D.y[m], q[m])['R2']:.10f}, lệch tuyệt đối lớn nhất {d:.3e} → {'khớp' if d <= 1e-9 else 'LỆCH'}")
        assert d <= 1e-9, f"{tag}: tái lập lệch {d:.3e} > 1e-9, DỪNG"
    say("Bước 0 đạt. Điểm dừng 1.")
    sys.exit()

if MODE == "chay":
    RUNS = {"w3_t1_v4_pca": V4 + SAT_PCA, "w3_t1_v4_pho": V4 + PHO, "w3_t1_v4_dh": V4 + DH,
            "w3_t1_v3_anh": V3 + SAT_P1, "w3_t1_v2_anh": V2 + SAT_P1}
    P = {}
    for tag, cols in RUNS.items():
        t0 = time.time()
        p = D.run_gbm(cols, COL, PARAMS_V4)
        r = D.save_run(tag, COL, p, f"T1 (decision_log điểm 111): {len(cols)} cột, PARAMS_V4")
        P[tag] = p
        say(f"{tag}: {len(cols)} cột, R² {r['R2']:.4f}, MdAPE {r['MdAPE_pct']:.2f}% ({time.time() - t0:.0f} giây)")
    for tag in ["v2", "v3", "v4", "v5"]:
        P[tag] = saved(tag)
    m = D.cv
    assert all((~np.isnan(p) == m).all() for p in P.values())
    y, b = D.y[m], D.b[m]
    preds = {k: v[m] for k, v in P.items()}

    # một bộ lấy mẫu lại chung cho mọi phép (như eval_lib.bootstrap_r2: multinomial theo nhóm đơn vị, seed 42, 1.000 lần)
    cl = pd.factorize(cluster_p1(b, "don_vi"))[0]
    K = cl.max() + 1
    W = np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(float)
    n_, sy, syy = np.bincount(cl, minlength=K), np.bincount(cl, y, K), np.bincount(cl, y * y, K)
    N, SY, SYY = W @ n_, W @ sy, W @ syy
    sst = SYY - SY ** 2 / N
    RB = {k: 1 - (W @ np.bincount(cl, (y - p) ** 2, K)) / sst for k, p in preds.items()}
    R = {k: metrics(y, p) for k, p in preds.items()}
    # kiểm: cùng kết quả với bootstrap_p1 của W2 cho một cặp
    chk = bootstrap_p1(y, {"v4": preds["v4"], "x": preds["w3_t1_v4_pca"]}, b, "don_vi", base="v4").set_index("mô_hình").loc["x"]
    dd = RB["w3_t1_v4_pca"] - RB["v4"]
    assert np.isclose(np.percentile(dd, 2.5), chk.dR2_lo) and np.isclose(np.percentile(dd, 97.5), chk.dR2_hi)

    def delta(a, c):
        return R[a]["R2"] - R[c]["R2"], RB[a] - RB[c]

    def doc_thuong(lo, hi):
        return "có đóng góp riêng" if lo > 0 else ("làm kém" if hi < 0 else "không phân biệt được với 0")

    def doc_m5(lo, hi):
        if lo >= -0.005 and hi <= 0.005: return "tương đương"
        if hi < -0.005: return "ảnh kém tọa độ"
        if lo > 0.005: return "ảnh hơn tọa độ"
        return "chưa xác định"

    rows = []
    for ten, a, c, mo_ta in [("M1", "w3_t1_v4_pca", "v4", "(v4 + PCA ResNet, 32 cột) − v4"),
                             ("M2", "w3_t1_v4_pho", "v4", "(v4 + chỉ số phổ, 19 cột) − v4"),
                             ("M3", "w3_t1_v4_dh", "v4", "(v4 + địa hình, 4 cột) − v4"),
                             ("M4", "w3_t1_v3_anh", "v3", "(v3 + ảnh đủ, 55 cột) − v3"),
                             ("v5 − v4 (tuần 2)", "v5", "v4", "(v4 + ảnh đủ) − v4, OOF tuần 2"),
                             ("M5", "w3_t1_v2_anh", "v3", "S4 − S1 = (v2 + ảnh đủ) − v3"),
                             ("M6", "w3_t1_v2_anh", "v2", "(v2 + ảnh đủ) − v2")]:
        d, bs = delta(a, c)
        lo, hi = np.percentile(bs, 2.5), np.percentile(bs, 97.5)
        doc = doc_m5(lo, hi) if ten == "M5" else ("chỉ báo số (đặt cạnh M4)" if ten.startswith("v5") else
                                                  ("xem hiệu M4 − (v5 − v4)" if ten == "M4" else doc_thuong(lo, hi)))
        rows.append(dict(phep=ten, mo_ta=mo_ta, R2_mo_hinh=R[a]["R2"], R2_moc=R[c]["R2"], dR2=d, lo=lo, hi=hi,
                         ti_le_tran_pct=d / TRAN * 100, MdAPE_mo_hinh=R[a]["MdAPE_pct"], MdAPE_moc=R[c]["MdAPE_pct"], doc_theo_luat=doc))
    # hiệu M4 − (v5 − v4), cùng bộ lấy mẫu lại
    dd = (RB["w3_t1_v3_anh"] - RB["v3"]) - (RB["v5"] - RB["v4"])
    d0 = (R["w3_t1_v3_anh"]["R2"] - R["v3"]["R2"]) - (R["v5"]["R2"] - R["v4"]["R2"])
    lo, hi = np.percentile(dd, 2.5), np.percentile(dd, 97.5)
    rows.append(dict(phep="M4 − (v5 − v4)", mo_ta="mức tăng của ảnh trên nền v3 trừ mức tăng trên nền v4", dR2=d0, lo=lo, hi=hi,
                     ti_le_tran_pct=d0 / TRAN * 100,
                     doc_theo_luat="phần ảnh thêm được trên nền tọa độ đã nằm trong OSM" if lo > 0 else "chỉ báo số, không kết luận"))
    T = pd.DataFrame(rows)
    T.to_csv(OUT / "t1_anh.csv", index=False, encoding="utf-8-sig")
    say("Kết quả (n = 43.187, kịch bản chính, s42; KTC 95% bootstrap 1.000 lần theo nhóm đơn vị, seed 42):")
    for r in T.itertuples():
        say(f"  {r.phep}: {r.mo_ta}: ΔR² {r.dR2:+.4f} [{r.lo:+.4f}; {r.hi:+.4f}] ({r.ti_le_tran_pct:+.1f}% của 0,036) → {r.doc_theo_luat}")

if MODE == "hinh":     # chỉ vẽ lại hình từ bảng đã có, không chạy mô hình, không ghi registry
    T = pd.read_csv(OUT / "t1_anh.csv", encoding="utf-8-sig")
if MODE in ("chay", "hinh"):
    # hình
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    nhan = {"M1": "M1: thêm vector ảnh (ResNet, 32 cột)\nvào mô hình đã có OSM",
            "M2": "M2: thêm chỉ số phổ (19 cột)\nvào mô hình đã có OSM",
            "M3": "M3: thêm địa hình (4 cột)\nvào mô hình đã có OSM",
            "v5 − v4 (tuần 2)": "Tuần 2: thêm cả 55 cột ảnh\nvào mô hình đã có OSM",
            "M4": "M4: thêm cả 55 cột ảnh vào mô hình\nđã có tọa độ, chưa có OSM",
            "M4 − (v5 − v4)": "Hiệu: M4 trừ mức tăng tuần 2",
            "M5": "M5: ảnh thay cho tọa độ\n(so với mô hình có tọa độ)",
            "M6": "M6: thêm cả 55 cột ảnh vào mô hình\nchưa có tọa độ, chưa có OSM"}
    order = ["M1", "M2", "M3", "v5 − v4 (tuần 2)", "M4", "M4 − (v5 − v4)", "M5", "M6"]
    S = T.set_index("phep").loc[order]
    fig, ax = plt.subplots(figsize=(9, 6.2))
    yy = np.arange(len(order))[::-1]
    ax.axvspan(-0.005, 0.005, color="#dddddd", zorder=0, label="Biên tương đương ±0,005")
    ax.axvline(0, color="black", lw=0.8)
    ax.errorbar(S.dR2, yy, xerr=[S.dR2 - S.lo, S.hi - S.dR2], fmt="o", color="#1f5f99", ecolor="#1f5f99", capsize=4)
    for yv, r in zip(yy, S.itertuples()):
        ax.text(r.hi + 0.002, yv, f"{r.dR2:+.4f}".replace(".", ","), va="center", fontsize=9)
    ax.set_yticks(yy); ax.set_yticklabels([nhan[k] for k in order], fontsize=9)
    ax.set_xlabel("Mức thay đổi R² của ln(giá/m²) (khoảng tin cậy 95%)")
    ax.set_title("Đóng góp của ảnh vệ tinh Sentinel-2 theo nhóm cột và theo nền so sánh\n"
                 "(đơn vị chưa thấy, 43.187 tin, tham số bậc thang)", fontsize=10)
    ax.set_xlim(min(S.lo.min(), -0.005) - 0.003, S.hi.max() + 0.009)
    ax.legend(loc="upper right", fontsize=8)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.3f}".replace(".", ",")))
    fig.tight_layout()
    fig.savefig(ROOT / "figures/fig_w3_t1_anh.png", dpi=200)
    say("Hình: figures/fig_w3_t1_anh.png. Điểm dừng 2.")
