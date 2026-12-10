# Tuần 6: CHẤM TẬP KHÓA theo danh sách đã duyệt (decision_log điểm 334; docs/w4/DANH_SACH_CHAM_TUAN6.md). Mọi so sánh ở đây là MÔ TẢ, không là phép thử.
# Hai chế độ:
#   thu : chạy thử trên PHẦN CV. Mỗi fold s42 (chung cư: fold dự án s42) đóng vai "tập khóa", học trên phần CV còn lại, đúng đường code của chế độ mo.
#         Kiểm: dự đoán gộp 5 fold khớp OOF đã lưu (v1, v3, v6, v7, v8, c3, h7; lệch ≤ 1e-9; v8 có assert); số liệu khớp số đã báo; T0 khớp phân vị B1 theo fold ngoài.
# v8 (decision_log điểm 355–356; SPEC_7E mục 7) = v7 + điểm Ridge TF-IDF văn bản đã che + 15 cột điều chế, hàm của src/w4/w6_7e_lib.py:
#   tin học (toàn phần CV) nhận điểm ngoài 5 fold trong theo nhóm đơn vị (seed 42); tin chấm nhận điểm từ TF-IDF + Ridge (alpha 3) khớp trên toàn tin học.
#   Văn bản tập khóa: cache/w4/dn/van_ban_che.parquet, do che_nhung_tap_khoa.py dn tạo lúc mở, chỉ qua cổng tự động; script này không in văn bản.
#   mo  : CHỈ chạy khi người dùng nói "mở". Học trên toàn phần CV, chấm tập khóa (tap == "khoa"). Kiểm md5 ba file tập khóa và hai file oof_g2 trước.
# #6a (điểm 336): dự đoán và sai số từng tin tập khóa CHỈ giữ trong bộ nhớ, không ghi ra file nào (kể cả cache); chỉ ghi số tổng hợp và KTC.
# #6b (điểm 336): mô tả thêm số chấm khi bỏ tin có bản gần trùng ở phần học (cos vector văn bản đã che ≥ 0,97 và diện tích ±1%; không dùng y).
# h8s (decision_log điểm 361–363) = h7 + điểm Ridge TF-IDF (từ vựng bỏ cụm lóng giá) + 15 cột điều chế; điểm Ridge tính bằng src/w4/w6_tfidf_nhanh.py
#   (kho đếm dựng trên văn bản phần CV; tin tập khóa đếm theo đúng từ vựng đó; đã kiểm lệch 0 so với TfidfVectorizer).
#   Văn bản tập khóa TP. HCM: cache/w4/hcm/van_ban_che.parquet, do che_nhung_tap_khoa.py hcm tạo lúc mở, chỉ qua cổng tự động.
# T0/U0 trên v8 (decision_log điểm 381, phép đo): như T0/U0 trên v6 nhưng mô hình trong là đủ đường v8; điểm Ridge của mô hình trong tính bằng
#   w6_tfidf_nhanh (kho đếm trên văn bản phần CV); ở mỗi lần chia, điểm Ridge v8 theo đường nhanh phải trùng w6_7e_lib.diem_mot (lệch ≤ 1e-9).
# c3_7e chung cư (decision_log điểm 385): MÔ TẢ — không thay bậc cuối (c3). c3 + điểm Ridge (từ vựng bỏ cụm lóng giá, lồng 5 fold trong theo nhóm dự án)
#   + 15 cột điều chế (giữ ở bảng riêng XD để cột của c3 không đổi). Văn bản: cache/w4/cc/ (phần CV), cache/w4/cc_khoa/ (tập khóa, che_nhung_tap_khoa.py cc).
# Lưu cho app demo (decision_log điểm 395, thay #6a): chế độ mo ghi cache/w4/tap_khoa/ (ngoài git; thu ghi cache/w4/tap_khoa_thu/ để chạy thử):
#   dự đoán từng tin của mọi mục (+ khoảng T0/U0), ma trận đặc trưng và mô hình LightGBM của bậc cuối (v8, c3, h8s, hn_7e), từ vựng TF-IDF + idf + hệ số Ridge;
#   manifest_<phần>.csv và MANIFEST.md (file, cột, đơn vị, md5). Thêm: sai số theo phường của bậc cuối, phân rã G* cho c3. Mọi khối thêm được bọc riêng (lỗi chỉ ghi log).
# Tùy chọn thứ ba "fold0" (chỉ chế độ thu): chạy thử chỉ fold 0 của s42; kết quả ghi file đuôi _fold0.
# Hà Nội (decision_log điểm 366–374): hn_nen (H2 + mức giá khu vực) và hn_7e (+ điểm Ridge TF-IDF bỏ cụm lóng giá + 15 cột điều chế); không vector, không #6b.
#   Văn bản tập khóa Hà Nội: cache/w4/hn_khoa/van_ban_che.parquet, do che_nhung_tap_khoa.py hn tạo lúc mở (chỉ che, không nhúng), chỉ qua cổng tự động.
# Chạy: python src/w4/cham_tap_khoa.py thu|mo [nd,cc,hcm,hn] [fold0] → results/w4/<chế độ>/*.csv, results/w4/<chế độ>/log_cham.txt
import sys, time, hashlib
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w2"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, lightgbm as lgb, unicodedata
from sklearn.decomposition import PCA
from sklearn.model_selection import GroupKFold
from eval_lib import SEED, ROOT, load_p1, read_oof, location_features_p1, LocationEncoder
from features import V1, V2, V3, V6, V6_PARAMS, CAT_P1
from p1_model_lib import PARAMS_V4
import g2_b1_lib as G
import w6_7e_lib as E7

MODE = sys.argv[1]; assert MODE in ("thu", "mo")
PHAN = sys.argv[2].split(",") if len(sys.argv) > 2 else ["nd", "cc", "hcm", "hn"]
FOLD0 = len(sys.argv) > 3 and sys.argv[3] == "fold0"; assert not (FOLD0 and MODE == "mo")
OUT = ROOT / "results/w4" / MODE; OUT.mkdir(parents=True, exist_ok=True)
LOG = open(OUT / "log_cham.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} | chế độ {MODE} | phần {PHAN}" + (" | CHỈ FOLD 0 (1/5 fold)" if FOLD0 else "") + " =====")
K_TXT = 32; TXT = [f"txt_{i:02d}" for i in range(K_TXT)]
md5 = lambda p: hashlib.md5((ROOT / p).read_bytes()).hexdigest()
# rà soát mục L #2 (điểm 338): md5 phạm vi, fold, nhóm của cả ba tập (giá trị lúc chạy thử trên phần CV, khớp OOF lệch 0)
MD5_PV = {"nd": {"data/processed/df_scope_p1.parquet": "0028bac9c33c79cef81b40871f2d728a", "results/w2/folds_p1.parquet": "c81f8c0cf0d4055866bb14169f6cf4e3",
                 "results/w2/groups_p1.parquet": "8913ac8b93c017431d13520e174ff9d3"},
          "cc": {"data/processed/df_scope_cc.parquet": "d5f245fd46e16d91cb11a3516282c56b", "results/w4/cc_folds.parquet": "404387c1602df4cba7b1be9718d413ee"},
          "hcm": {"data/processed/df_scope_hcm.parquet": "c18fb9113d351f5d112512bf0dfa9d46", "results/w4/hcm_folds.parquet": "f3e87eb6a0c77d306f5e0e181408b33f",
                  "results/w4/hcm_groups.parquet": "be3bb4b186dbf43f19e2c4394b5be3a8"},
          "hn": {"data/processed/df_scope_hn.parquet": "1e026cba6c3a82491495ab6cf72c039d", "results/w4/hn/hn_folds.parquet": "945c776b4ce53d9cdbace8789b3e3779",
                 "results/w4/hn/hn_groups.parquet": "ba673561c63451e72aa8c75bfb5664b0"}}
FILE_KHOA = {"nd": "W2/eval/lockbox_ids.csv", "cc": "data/lockbox/chung_cu_lockbox_ids.csv", "hcm": "data/lockbox/hcm_nha_dat_lockbox_ids.csv", "hn": "data/lockbox/hn_nha_dat_lockbox_ids.csv"}
def kiem_pham_vi(tap, id_khoa):
    """md5 phạm vi/fold/nhóm; ở chế độ mo: tập id có tap == "khoa" phải trùng tập id trong file tập khóa. Chỉ in số lượng, không in id."""
    for f, h in MD5_PV[tap].items():
        ok = md5(f) == h; say(f"md5 {f}: {'khớp' if ok else 'KHÔNG KHỚP'}"); assert ok, "md5 phạm vi/fold lệch: dừng"
    if MODE == "mo":
        L = set(pd.read_csv(ROOT / FILE_KHOA[tap], encoding="utf-8-sig", usecols=["id"]).id.astype(str)); K = set(map(str, id_khoa))
        ok = (L == K); say(f"tập khóa {tap}: file {len(L):,} id, tap == \"khoa\" {len(K):,} id; trùng nhau: {'có' if ok else 'KHÔNG'}"); assert ok, "tập id tập khóa lệch: dừng"

# ---------- kiểm md5 (chế độ mo) ----------
MD5 = {"W2/eval/lockbox_ids.csv": "de5e1804920d74a6470f12f03afe1f5c", "data/lockbox/chung_cu_lockbox_ids.csv": "0f6f647e7310f8fc46bc8e73fd4c3aae",
       "data/lockbox/hcm_nha_dat_lockbox_ids.csv": "457318288feb15a3aabc756151cf30e5", "data/lockbox/hn_nha_dat_lockbox_ids.csv": "2956f1d5a9511aff6ead8332c059e5a0",
       "results/w2/oof_g2/b1_sai_so_trong.parquet": "77872ca0e28153f9071a9888aefb6a01", "results/w2/oof_g2/b1_khoang.parquet": "bbf21d73edb4eb1b1253ac38d1ccc1ca"}
for p, h in MD5.items():
    if MODE == "mo" or p.startswith("results/"):          # chế độ thu chỉ kiểm hai file oof_g2 (không đụng file tập khóa)
        ok = md5(p) == h; say(f"md5 {p}: {'khớp' if ok else 'KHÔNG KHỚP'}"); assert ok, "md5 lệch: dừng"

# ---------- chỉ số (như src/w4/do_sai_so_thang_goc.py) ----------
def wmedian(v, w):
    o = np.argsort(v); v = v[o]; w = w[:, o]; c = np.cumsum(w, axis=1); half = c[:, -1:] / 2
    return v[np.argmax(c >= half, axis=1)]
def wb(nhom):
    cl = pd.factorize(np.asarray(nhom))[0]; K = cl.max() + 1
    return np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(float), cl
CS = ["R2", "RMSE_log", "MAE", "MdAE", "RMSE", "MdAPE", "MdPE", "duoi10", "duoi20"]
def chi_so(y, p):
    P, Ph = np.exp(y), np.exp(p); e = Ph - P; r = Ph / P - 1
    return dict(R2=1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum(), RMSE_log=np.sqrt(((y - p) ** 2).mean()), MAE=np.abs(e).mean(),
                MdAE=np.median(np.abs(e)), RMSE=np.sqrt((e ** 2).mean()), MdAPE=100 * np.median(np.abs(r)), MdPE=100 * np.median(r),
                duoi10=100 * (np.abs(r) < 0.10).mean(), duoi20=100 * (np.abs(r) < 0.20).mean())
def chi_so_bs(y, p, Wc, cl):
    P, Ph = np.exp(y), np.exp(p); e = Ph - P; r = Ph / P - 1; ae, ar = np.abs(e), np.abs(r); o = {k: [] for k in CS}
    for s in range(0, 1000, 100):
        w = Wc[s:s + 100][:, cl]; sw = w.sum(1); ym = (w @ y) / sw
        o["R2"].append(1 - (w @ (y - p) ** 2) / (w * (y[None, :] - ym[:, None]) ** 2).sum(1)); o["RMSE_log"].append(np.sqrt(w @ (y - p) ** 2 / sw))
        o["MAE"].append(w @ ae / sw); o["RMSE"].append(np.sqrt(w @ e ** 2 / sw))
        o["duoi10"].append(100 * (w @ (ar < 0.10)) / sw); o["duoi20"].append(100 * (w @ (ar < 0.20)) / sw)
        o["MdAE"].append(wmedian(ae, w)); o["MdAPE"].append(100 * wmedian(ar, w)); o["MdPE"].append(100 * wmedian(r, w))
    return {k: np.concatenate(v) for k, v in o.items()}
def bang(tap, y, P, nhom, cap=(), mask=None, ten_nhom=""):
    """Bảng chỉ số kèm KTC; cap = [(a, b)] hiệu theo cặp."""
    m = np.ones(len(y), bool) if mask is None else mask
    if mask is not None and m.sum() < 30:                               # rà soát mục L #3: nhóm con n < 30 chỉ báo n
        return pd.DataFrame([dict(tap=tap, nhom=ten_nhom, mo_hinh=k, n=int(m.sum())) for k in P])
    Wc, cl = wb(np.asarray(nhom)[m]); rows, bs = [], {}
    for k, p in P.items():
        c = chi_so(y[m], p[m]); bs[k] = chi_so_bs(y[m], p[m], Wc, cl)
        rows.append(dict(tap=tap, nhom=ten_nhom, mo_hinh=k, n=int(m.sum()), so_nhom=int(cl.max() + 1), **c,
                         **{f"{x}_lo": np.percentile(bs[k][x], 2.5) for x in CS}, **{f"{x}_hi": np.percentile(bs[k][x], 97.5) for x in CS}))
    for a, b_ in cap:
        ca, cb = chi_so(y[m], P[a][m]), chi_so(y[m], P[b_][m])
        rows.append(dict(tap=tap, nhom=ten_nhom, mo_hinh=f"{a} − {b_}", n=int(m.sum()), so_nhom=int(cl.max() + 1), **{x: ca[x] - cb[x] for x in CS},
                         **{f"{x}_lo": np.percentile(bs[a][x] - bs[b_][x], 2.5) for x in CS}, **{f"{x}_hi": np.percentile(bs[a][x] - bs[b_][x], 97.5) for x in CS}))
    return pd.DataFrame(rows)
def in_bang(T):
    for r in T.itertuples():
        if not hasattr(r, "R2") or pd.isna(r.R2):
            say(f"  {r.tap} {r.nhom} {r.mo_hinh:10s} n {r.n:6,} (dưới 30 tin: chỉ báo n)"); continue
        say(f"  {r.tap} {r.nhom} {r.mo_hinh:10s} n {r.n:6,} | R² {r.R2:+.4f} [{r.R2_lo:+.4f}; {r.R2_hi:+.4f}] | MdAPE {r.MdAPE:6.2f} [{r.MdAPE_lo:.2f}; {r.MdAPE_hi:.2f}] | "
            f"MAE {r.MAE:6.2f} | MdAE {r.MdAE:6.2f} | RMSE {r.RMSE:6.2f} | MdPE {r.MdPE:+.2f} | <10% {r.duoi10:.1f} | <20% {r.duoi20:.1f}")
def theo_nhom_gia(tap, y, P, nhom):
    Wc, cl = wb(nhom); rows = []
    for k, p in P.items():
        Ph, Pt = np.exp(p), np.exp(y); g, bien = pd.qcut(Ph, 10, labels=False, retbins=True); ape = 100 * np.abs(Ph / Pt - 1); lech = 100 * (Ph / Pt - 1)
        for q in range(10):
            m = g == q; w = Wc[:, cl[m]]
            ba = np.concatenate([wmedian(ape[m], w[s:s + 100]) for s in range(0, 1000, 100)]); bl = np.concatenate([wmedian(lech[m], w[s:s + 100]) for s in range(0, 1000, 100)])
            # #6a (điểm 336): chỉ ghi ranh giới thập phân vị trong (p10 … p90); không ghi giá đoán nhỏ nhất/lớn nhất (giá trị của một tin)
            rows.append(dict(tap=tap, mo_hinh=k, nhom_gia=q + 1, n=int(m.sum()), ranh_duoi=(bien[q] if q > 0 else np.nan), ranh_tren=(bien[q + 1] if q < 9 else np.nan),
                             MdAPE=np.median(ape[m]), MdAPE_lo=np.percentile(ba, 2.5), MdAPE_hi=np.percentile(ba, 97.5),
                             MdPE=np.median(lech[m]), MdPE_lo=np.percentile(bl, 2.5), MdPE_hi=np.percentile(bl, 97.5)))
    return pd.DataFrame(rows)
def phan_ra(tap, ten, y, p, unit, nhom):
    """G* như T11b (đơn vị = unit; lấy mẫu lại theo nhóm)."""
    g_code = pd.factorize(nhom)[0]; NG = g_code.max() + 1; Vy = y.var(); rng = np.random.default_rng(SEED)
    W = np.stack([np.bincount(rng.integers(0, NG, NG), minlength=NG) for _ in range(1000)]).astype(float)
    s = pd.DataFrame({"u": unit, "g": g_code, "r": y - p}).groupby("u").agg(n=("r", "size"), t=("r", "sum"), q=("r", lambda v: float((v ** 2).sum())), g=("g", "first"))
    n, t, q, gj = s.n.values.astype(float), s.t.values, s.q.values, s.g.values
    def tinh(c):
        N, J = (c * n).sum(), c.sum(); Gg = (c * t ** 2 / n).sum(); T = (c * (q - t ** 2 / n)).sum(); S = (c * q).sum(); s2 = T / (N - J); Gs = Gg - J * s2
        return np.array([Gs / (N * Vy), (T + J * s2) / (N * Vy), Gs / S])
    o = tinh(np.ones(len(s))); B = np.array([tinh(w[gj]) for w in W])
    r = dict(tap=tap, mo_hinh=ten, giua_NV=o[0], trong_NV=o[1], ti_le_giua=o[2], ti_le_giua_lo=np.percentile(B[:, 2], 2.5), ti_le_giua_hi=np.percentile(B[:, 2], 97.5))
    say(f"  phân rã {tap} {ten}: giữa đơn vị {o[0]:.4f} + trong đơn vị {o[1]:.4f}; phần giữa {100 * o[2]:.1f}% [{100 * r['ti_le_giua_lo']:.1f}; {100 * r['ti_le_giua_hi']:.1f}]")
    return r
def gan_trung(V, area, tr, te, nguong=0.97, lech_dt=0.01):
    """#6b (điểm 336): cờ cho từng tin te — có tin tham chiếu tr với cosine vector văn bản đã che (768 chiều) ≥ 0,97 VÀ diện tích lệch ≤ 1%.
    Không dùng y. Kết quả chỉ là mảng cờ trong bộ nhớ."""
    Vn = V / np.linalg.norm(V, axis=1, keepdims=True)
    o = np.argsort(area[tr], kind="stable"); at, Vt = area[tr][o], Vn[tr][o]
    ate = area[te]; uniq, inv = np.unique(ate, return_inverse=True); thu_tu = np.argsort(inv, kind="stable"); ranh = np.searchsorted(inv[thu_tu], np.arange(len(uniq) + 1))
    co = np.zeros(len(te), bool)
    for k, a in enumerate(uniq):
        j0, j1 = np.searchsorted(at, a * (1 - lech_dt), "left"), np.searchsorted(at, a * (1 + lech_dt), "right")
        if j1 <= j0: continue
        idx = thu_tu[ranh[k]:ranh[k + 1]]
        for s in range(0, len(idx), 2000):
            ii = idx[s:s + 2000]; co[ii] = ((Vn[te[ii]] @ Vt[j0:j1].T) >= nguong).any(1)
    return co
def hieu_hai_nhom(tap, y, p, nhom, m1, m2, ten):
    """rà soát mục L #4: hiệu MdAPE và MAE (nhóm m2 − nhóm m1) kèm KTC, cùng bộ rút mẫu theo nhóm cho cả hai."""
    Wc, cl = wb(nhom); P, Ph = np.exp(y), np.exp(p); ar, ae = np.abs(Ph / P - 1), np.abs(Ph - P); out = {"MdAPE": [], "MAE": []}
    for s in range(0, 1000, 100):
        w = Wc[s:s + 100][:, cl]
        out["MdAPE"].append(100 * (wmedian(ar[m2], w[:, m2]) - wmedian(ar[m1], w[:, m1])))
        out["MAE"].append((w[:, m2] @ ae[m2]) / w[:, m2].sum(1) - (w[:, m1] @ ae[m1]) / w[:, m1].sum(1))
    d = dict(tap=tap, phep=ten, n1=int(m1.sum()), n2=int(m2.sum()), dMdAPE=100 * (np.median(ar[m2]) - np.median(ar[m1])), dMAE=ae[m2].mean() - ae[m1].mean())
    for k in ("MdAPE", "MAE"):
        a = np.concatenate(out[k]); d[f"d{k}_lo"], d[f"d{k}_hi"] = np.percentile(a, 2.5), np.percentile(a, 97.5)
    say(f"  {tap} {ten}: hiệu MdAPE {d['dMdAPE']:+.2f} điểm [{d['dMdAPE_lo']:+.2f}; {d['dMdAPE_hi']:+.2f}]; hiệu MAE {d['dMAE']:+.2f} [{d['dMAE_lo']:+.2f}; {d['dMAE_hi']:+.2f}] triệu/m²")
    return d
def pca_txt(V, tr, te, idx_tr, idx_te):
    pca = PCA(K_TXT, random_state=SEED).fit(V[tr])
    return (pd.DataFrame(pca.transform(V[tr]), columns=TXT, index=idx_tr), pd.DataFrame(pca.transform(V[te]), columns=TXT, index=idx_te))
KET, NHOMGIA, PHANRA, KHOANG, HIEU = [], [], [], [], []
# ---------- lưu cho app demo và bảng bổ sung (điểm 395); mọi khối bọc riêng ----------
LUU = ROOT / "cache/w4" / ("tap_khoa" if MODE == "mo" else "tap_khoa_thu"); LUU.mkdir(parents=True, exist_ok=True)
MAN, THEO_PHUONG = [], []
DV_LN = "thang ln(giá/m², triệu đồng); exp() ra triệu đồng/m²"
def bao_ve(ten, fn):
    try:
        fn()
    except Exception as e:
        import traceback; say(f"  LỖI khối '{ten}': {type(e).__name__}: {e} (lỗi cơ học; số chấm không bị ảnh hưởng)"); say(traceback.format_exc())
def luu_pq(df, ten, mo_ta, don_vi):
    f = LUU / ten; df.to_parquet(f); MAN.append(dict(file=ten, mo_ta=mo_ta, cot=", ".join(map(str, df.columns)), don_vi=don_vi, so_dong=len(df), md5=md5(f.relative_to(ROOT))))
    say(f"  đã lưu {f.relative_to(ROOT)} ({len(df):,} dòng)")
def luu_lgb(model, ten, mo_ta):
    f = LUU / ten; model.booster_.save_model(str(f))
    MAN.append(dict(file=ten, mo_ta=mo_ta, cot="cột vào: " + ", ".join(model.feature_name_), don_vi="dự đoán ở " + DV_LN, so_dong=model.n_features_, md5=md5(f.relative_to(ROOT))))
    say(f"  đã lưu {f.relative_to(ROOT)} ({model.n_features_} cột vào)")
def luu_ridge(ten, kho, y_k, a_idx, giu_cot, Cc, c_idx, s_ref):
    """Khớp lại TF-IDF + Ridge trên tin học (như w6_tfidf_nhanh.kc), lưu từ vựng, idf, hệ số; so điểm tính lại với điểm đã dùng."""
    from sklearn.feature_extraction.text import TfidfTransformer
    from sklearn.linear_model import Ridge
    from sklearn.preprocessing import normalize
    if giu_cot is None:
        Xa, Xc, keep = TN.tfidf_tu_dem(kho, a_idx, c_idx, Cc=Cc); g = np.ones(len(keep), bool)
    else:
        Xa, Xc, keep = TN.tfidf_tu_dem(kho, a_idx, c_idx, norm=None, Cc=Cc); g = giu_cot[keep]; Xa, Xc = normalize(Xa[:, g]), normalize(Xc[:, g])
    rg = Ridge(alpha=3.0).fit(Xa, y_k[a_idx]); lech = float(np.abs(rg.predict(Xc) - s_ref).max())
    idf = TfidfTransformer(smooth_idf=TN.P7["smooth_idf"], sublinear_tf=TN.P7["sublinear_tf"]).fit(kho["C"][a_idx][:, keep]).idf_
    df = pd.DataFrame({"cum_tu": kho["names"][keep][g], "idf": idf[g], "he_so_ridge": rg.coef_, "he_so_chan": rg.intercept_})
    luu_pq(df, ten, "từ vựng TF-IDF (n-gram 1–3, chữ thường NFC, mẫu token <số>|<đv>|từ; tf = 1 + ln(số lần); idf trơn; nhân idf rồi chuẩn hóa l2 trên các cụm "
              "trong file) + Ridge alpha 3: điểm = Σ tf-idf × hệ số + hệ số chặn", "điểm Ridge ở " + DV_LN)
    say(f"  Ridge {ten}: {len(df):,} cụm; điểm tính lại từ phần đã lưu so với điểm đã dùng: lệch {lech:.2e}")
def theo_phuong(tap, mo, yv, pv, ph):
    r = np.exp(pv - yv) - 1; q = pd.DataFrame({"phuong": np.asarray(ph).astype(str), "ape": 100 * np.abs(r), "pe": 100 * r})
    g = q.groupby("phuong").agg(n=("ape", "size"), MdAPE=("ape", "median"), MdPE=("pe", "median")).reset_index()
    g.loc[g.n < 30, ["MdAPE", "MdPE"]] = np.nan                         # n < 30: chỉ ghi n
    THEO_PHUONG.append(g.assign(tap=tap, mo_hinh=mo)[["tap", "mo_hinh", "phuong", "n", "MdAPE", "MdPE"]])
    say(f"  theo phường {tap} {mo}: {len(g)} phường, {int((g.n >= 30).sum())} phường có n ≥ 30")

# ======================================================================= nhà đất Đà Nẵng
if "nd" in PHAN:
    t0 = time.time()
    b = load_p1(with_osm=True, with_sat=False)
    kiem_pham_vi("nd", b.id.values[(b.tap == "khoa").values])
    for c in CAT_P1: b[c] = b[c].astype("category")                      # như p1_model_lib.Data
    y = b.y.values; cvm = (b.tap == "cv").values; khm = (b.tap == "khoa").values
    V = np.full((len(b), 768), np.nan, dtype=np.float32)
    vb = pd.read_parquet(ROOT / "cache/w4/2b_van_ban_che.parquet", columns=["scope_row"]); E = np.load(ROOT / "cache/w4/2b_vec_che.npy")
    V[pd.Series(np.arange(len(b)), index=b.scope_row.values).loc[vb.scope_row.values].values] = E
    if MODE == "mo":
        vk = pd.read_parquet(ROOT / "cache/w4/dn/van_ban_che.parquet", columns=["scope_row"]); Ek = np.load(ROOT / "cache/w4/dn/vec_che.npy")
        V[pd.Series(np.arange(len(b)), index=b.scope_row.values).loc[vk.scope_row.values].values] = Ek
        assert np.isfinite(V[khm]).all()
    # v8: văn bản đã che (NFC, chữ thường, như w6_7e_phep_thu.py) và 15 cột điều chế (cùng hàm w6_7e_lib.dieu_che)
    TXT8 = np.array([None] * len(b), dtype=object); pos_sr = pd.Series(np.arange(len(b)), index=b.scope_row.values)
    for f_vb in ["cache/w4/2b_van_ban_che.parquet"] + (["cache/w4/dn/van_ban_che.parquet"] if MODE == "mo" else []):
        q = pd.read_parquet(ROOT / f_vb, columns=["scope_row", "id", "van_ban"]); ii = pos_sr.loc[q.scope_row.values].values
        assert (b.id.values[ii] == q.id.values).all(); TXT8[ii] = [unicodedata.normalize("NFC", t).lower() for t in q.van_ban.values]; del q
    co_vb = np.array([t is not None for t in TXT8]); assert co_vb[cvm].all() and (co_vb[khm].all() if MODE == "mo" else True)
    E7.kiem_trung(); DC8 = E7.dieu_che(b.iloc[np.flatnonzero(co_vb)], TXT8[co_vb])
    for c in E7.DC_COLS:
        b[c] = np.nan; b.loc[b.index[co_vb], c] = DC8[c].values
    fold = b.fold_don_vi_s42.values
    SPL = [(f, np.flatnonzero(cvm & (fold != f)), np.flatnonzero(cvm & (fold == f))) for f in range(5)] if MODE == "thu" else [(-1, np.flatnonzero(cvm), np.flatnonzero(khm))]
    import w6_tfidf_nhanh as TN                                             # T0/U0 trên v8 (điểm 381)
    cv_nd = np.flatnonzero(cvm); KHO_ND = TN.dem(TXT8[cv_nd]); y_cv, g_cv = y[cv_nd], b.nhom_don_vi.values[cv_nd]
    kk = lambda idx: np.searchsorted(cv_nd, idx)
    say(f"  kho đếm nhà đất phần CV (cho T0/U0 trên v8): {KHO_ND['C'].shape[0]:,} văn bản × {KHO_ND['C'].shape[1]:,} cụm")
    te_all = np.sort(np.concatenate([s[2] for s in SPL]));   # thứ tự gốc: bộ rút mẫu bootstrap trùng các lần trước
    P = {k: np.full(len(b), np.nan) for k in ["v1", "v3", "v6", "v7", "v8"]}
    IV = {}                                                                 # khoảng T0/U0 cho tin chấm
    DUP = np.zeros(len(b), bool); AREA = np.exp(b.ln_area.values)          # #6b: cờ gần trùng (chỉ trong bộ nhớ)
    def hoc_va_doan(tr, te, scheme):                                       # như g2_b1_sai_so_trong.hoc_va_doan (v6)
        Ltr, Lte = location_features_p1(b.iloc[tr], b.iloc[te], y[tr], scheme)
        return lgb.LGBMRegressor(**V6_PARAMS).fit(b.iloc[tr][V6].join(Ltr), y[tr]).predict(b.iloc[te][V6].join(Lte))
    def hoc_va_doan_v8(tr, te, scheme):                                    # đủ đường v8 (điểm 381); tr, te đều thuộc phần CV
        Ltr, Lte = location_features_p1(b.iloc[tr], b.iloc[te], y[tr], scheme); Ttr, Tte = pca_txt(V, tr, te, b.index[tr], b.index[te])
        s_a, s_c = TN.diem_mot(KHO_ND, y_cv, g_cv, kk(tr), kk(te))
        return lgb.LGBMRegressor(**V6_PARAMS).fit(b.iloc[tr][V6].join(Ltr).join(Ttr).assign(txt_ridge=s_a).join(b.iloc[tr][E7.DC_COLS]), y[tr]).predict(
            b.iloc[te][V6].join(Lte).join(Tte).assign(txt_ridge=s_c).join(b.iloc[te][E7.DC_COLS]))
    IV8 = {}
    pv_b1 = pd.read_csv(ROOT / "results/w2/g2_b1_phan_vi.csv", encoding="utf-8-sig")
    for f, tr, te in SPL:
        assert cvm[tr].all() and (cvm[te].all() if MODE == "thu" else khm[te].all())
        Ltr, Lte = location_features_p1(b.iloc[tr], b.iloc[te], y[tr], "don_vi")
        for k, cols, prm in [("v1", V1, PARAMS_V4), ("v3", V3, PARAMS_V4), ("v6", V6, V6_PARAMS)]:
            P[k][te] = lgb.LGBMRegressor(**prm).fit(b.iloc[tr][cols].join(Ltr), y[tr]).predict(b.iloc[te][cols].join(Lte))
        Ttr, Tte = pca_txt(V, tr, te, b.index[tr], b.index[te])
        P["v7"][te] = lgb.LGBMRegressor(**V6_PARAMS).fit(b.iloc[tr][V6].join(Ltr).join(Ttr), y[tr]).predict(b.iloc[te][V6].join(Lte).join(Tte))
        s_tr, s_te = E7.diem_mot(b, TXT8, y, tr, te)                       # v8: điểm Ridge (y chỉ đọc ở tr)
        CK_ND = None if MODE == "thu" else TN.dem(TXT8[te], vocab=KHO_ND["names"])["C"]
        n_tr, n_te = TN.diem_mot(KHO_ND, y_cv, g_cv, kk(tr), kk(te) if MODE == "thu" else None, Cc=CK_ND)
        l_n = max(np.abs(n_tr - s_tr).max(), np.abs(n_te - s_te).max()); say(f"  fold {f}: điểm Ridge v8, đường nhanh so với w6_7e_lib: lệch {l_n:.2e}")
        assert l_n <= 1e-9, "đường nhanh lệch điểm Ridge v8: dừng"
        X8tr = b.iloc[tr][V6].join(Ltr).join(Ttr).assign(txt_ridge=s_tr).join(b.iloc[tr][E7.DC_COLS])
        X8te = b.iloc[te][V6].join(Lte).join(Tte).assign(txt_ridge=s_te).join(b.iloc[te][E7.DC_COLS])
        M8 = lgb.LGBMRegressor(**V6_PARAMS).fit(X8tr, y[tr]); P["v8"][te] = M8.predict(X8te)   # giữ mô hình để lưu (điểm 395); số không đổi
        DUP[te] = gan_trung(V, AREA, tr, te)
        # T0/U0, phương án (A) (điểm 331, 338): sai số trong của tập học từ GroupKFold(4) theo nhóm. T0 trùng B1 (cùng GroupKFold(4) theo nhóm tài sản).
        # U0 KHÁC B1 về cách chia: B1 dùng cặp fold s42 (học 3 fold), ở đây GroupKFold(4) theo nhóm đơn vị; tỉ lệ học 3/4 như B1. Người dùng chấp nhận (điểm 338).
        r = {}
        for bt, nhom, scheme in [("T0", "nhom_tai_san", "ngau_nhien"), ("U0", "nhom_don_vi", "don_vi")]:
            e = np.full(len(tr), np.nan)
            for a, c in GroupKFold(4, shuffle=True, random_state=SEED).split(tr, groups=b[nhom].values[tr]):
                e[c] = y[tr[c]] - hoc_va_doan(tr[a], tr[c], scheme)
            assert np.isfinite(e).all(); r[bt] = e
        for bt in ("T0", "U0"):
            for muc in (90, 80):
                qd, qt = G.phan_vi(r[bt], 1 - muc / 100)
                IV.setdefault((bt, muc), [np.full(len(b), np.nan), np.full(len(b), np.nan), [], np.full(len(b), np.nan)])
                IV[(bt, muc)][0][te] = P["v6"][te] + qd; IV[(bt, muc)][1][te] = P["v6"][te] + qt; IV[(bt, muc)][2].append((f, qd, qt))
                IV[(bt, muc)][3][te] = G.do_rong_pct(qd, qt, 1.0)                     # độ rộng (% giá đoán), s = 1
                if MODE == "thu":
                    ref = pv_b1[(pv_b1.fold_ngoai == f) & (pv_b1.bien_the == bt) & (pv_b1.muc == muc)].iloc[0]
                    say(f"  fold {f} {bt} {muc}%: q {qd:+.4f} / {qt:+.4f} | B1 đóng băng {ref.q_duoi:+.4f} / {ref.q_tren:+.4f}"
                        + (" (khớp)" if np.isclose(qd, ref.q_duoi, atol=1e-9) and np.isclose(qt, ref.q_tren, atol=1e-9) else ""))
        r8 = {}                                                            # T0/U0 trên v8 (điểm 381): cùng cách chia trong như v6
        for bt, nhom, scheme in [("T0", "nhom_tai_san", "ngau_nhien"), ("U0", "nhom_don_vi", "don_vi")]:
            e = np.full(len(tr), np.nan)
            for a, c in GroupKFold(4, shuffle=True, random_state=SEED).split(tr, groups=b[nhom].values[tr]):
                e[c] = y[tr[c]] - hoc_va_doan_v8(tr[a], tr[c], scheme)
            assert np.isfinite(e).all(); r8[bt] = e
        for bt in ("T0", "U0"):
            for muc in (90, 80):
                qd, qt = G.phan_vi(r8[bt], 1 - muc / 100)
                IV8.setdefault((bt, muc), [np.full(len(b), np.nan), np.full(len(b), np.nan), [], np.full(len(b), np.nan)])
                IV8[(bt, muc)][0][te] = P["v8"][te] + qd; IV8[(bt, muc)][1][te] = P["v8"][te] + qt; IV8[(bt, muc)][2].append((f, qd, qt))
                IV8[(bt, muc)][3][te] = G.do_rong_pct(qd, qt, 1.0)
                say(f"  fold {f} v8 {bt} {muc}%: q {qd:+.4f} / {qt:+.4f}")
        say(f"nhà đất: xong fold {f} ({time.time() - t0:.0f} giây)")
    yt = y[te_all]; Pt = {k: v[te_all] for k, v in P.items()}; bt_ = b.iloc[te_all]
    if MODE == "thu":
        for k, tag in [("v1", "v1"), ("v3", "v3"), ("v6", "v6"), ("v7", "w4_2b_D_txt"), ("v8", "w6_7e")]:
            o = read_oof(f"results/w2/oof_p1/{tag}__fold_don_vi_s42.parquet").set_index("scope_row").loc[b.scope_row.values[te_all]]
            say(f"  kiểm {k}: lệch lớn nhất so với OOF đã lưu {np.abs(o.pred.values - Pt[k]).max():.2e}")
            if k == "v8": assert np.abs(o.pred.values - Pt[k]).max() <= 1e-9, "v8 không khớp OOF 7e: dừng"
    T = bang("nhà đất", yt, Pt, bt_.nhom_don_vi.values, cap=[("v3", "v1"), ("v6", "v3"), ("v7", "v6"), ("v8", "v7")]); in_bang(T); KET.append(T)
    NHOMGIA.append(theo_nhom_gia("nhà đất", yt, Pt, bt_.nhom_don_vi.values))
    dup_t = DUP[te_all]; say(f"  #6b nhà đất: {int(dup_t.sum()):,}/{len(dup_t):,} tin chấm ({dup_t.mean():.2%}) có bản gần trùng ở phần học (cos ≥ 0,97, diện tích ±1%)")
    T = bang("nhà đất", yt, Pt, bt_.nhom_don_vi.values, cap=[("v3", "v1"), ("v6", "v3"), ("v7", "v6"), ("v8", "v7")], mask=~dup_t, ten_nhom="bỏ tin gần trùng phần học"); in_bang(T); KET.append(T)
    for k in ("v6", "v7", "v8"): PHANRA.append(phan_ra("nhà đất", k, yt, Pt[k], bt_.unit_cv.values, bt_.nhom_don_vi.values))
    # hai số mô tả mới cho v7 (điểm 334); thêm v8 cạnh v7 (điểm 356, v8 là mô hình cuối; số của v7 không đổi vì cùng bộ trọng số)
    for ten, mm in [(f"loại: {l}", (bt_.loai.astype(str).values == l)) for l in ["Nhà", "Đất", "Biệt thự/Nhà liền kề", "Shophouse"]] + \
                   [("định vị: tới đoạn đường", bt_.dac_trung_muc_phuong.values == 0), ("định vị: chỉ biết phường", bt_.dac_trung_muc_phuong.values == 1)]:
        if mm.sum() == 0: say(f"  {ten}: 0 tin"); continue
        Tm = bang("nhà đất", yt, {"v7": Pt["v7"], "v8": Pt["v8"]}, bt_.nhom_don_vi.values, mask=mm, ten_nhom=ten); in_bang(Tm); KET.append(Tm)
    HIEU.append(hieu_hai_nhom("nhà đất", yt, Pt["v7"], bt_.nhom_don_vi.values, bt_.dac_trung_muc_phuong.values == 0, bt_.dac_trung_muc_phuong.values == 1,
                              "v7: chỉ biết phường − tới đoạn đường"))
    HIEU.append(hieu_hai_nhom("nhà đất", yt, Pt["v8"], bt_.nhom_don_vi.values, bt_.dac_trung_muc_phuong.values == 0, bt_.dac_trung_muc_phuong.values == 1,
                              "v8: chỉ biết phường − tới đoạn đường"))
    # T0/U0: chỉ số và KTC (hàm B1)
    g, W = G.ma_tran_bs(bt_.nhom_don_vi.values)
    for mo_, (bt, muc), (L, U, qs, Wd) in [("v6", k_, v_) for k_, v_ in IV.items()] + [("v8", k_, v_) for k_, v_ in IV8.items()]:
        a = 1 - muc / 100; Lt, Ut = L[te_all], U[te_all]; c = G.chi_so(yt, Lt, Ut, a)
        phu = G.bs_tb(((Lt <= yt) & (yt <= Ut)).astype(float), g, W); wk = G.bs_tb(G.winkler(Lt, Ut, yt, a), g, W)
        rong = float(np.median(Wd[te_all]))
        KHOANG.append(dict(mo_hinh=mo_, bien_the=bt, muc=muc, n=len(yt), phu=c["phu"], phu_lo=np.percentile(phu, 2.5), phu_hi=np.percentile(phu, 97.5), hut_duoi=c["hut_duoi"],
                           hut_tren=c["hut_tren"], do_rong_tv_pct=rong, winkler=c["winkler"], winkler_lo=np.percentile(wk, 2.5), winkler_hi=np.percentile(wk, 97.5),
                           q=";".join(f"{qd:+.4f}/{qt:+.4f}" for _, qd, qt in qs)))
        say(f"  {mo_} {bt} {muc}%: độ phủ {100 * c['phu']:.1f}% [{100 * np.percentile(phu, 2.5):.1f}; {100 * np.percentile(phu, 97.5):.1f}] | hụt dưới {100 * c['hut_duoi']:.1f}%, "
            f"hụt trên {100 * c['hut_tren']:.1f}% | độ rộng trung vị {rong:.1f}% giá | Winkler {c['winkler']:.4f}")
    def _luu_nd():
        D = pd.DataFrame({"id": b.id.values[te_all], "scope_row": b.scope_row.values[te_all], **{f"du_doan_{k}": Pt[k] for k in Pt}})
        for mo_, dd in [("v6", IV), ("v8", IV8)]:
            for (bt, muc), (L, U, qs, Wd) in dd.items(): D[f"{mo_}_{bt}_{muc}_duoi"] = L[te_all]; D[f"{mo_}_{bt}_{muc}_tren"] = U[te_all]
        luu_pq(D, "nd_du_doan.parquet", "Đà Nẵng nhà đất: dự đoán từng tin chấm (v1, v3, v6, v7, v8) và cận dưới/trên khoảng T0/U0 (v6, v8; 80%, 90%)", DV_LN)
        luu_pq(X8te.reset_index(drop=True).assign(id=b.id.values[te]), "nd_v8_dac_trung.parquet",
               "Đà Nẵng nhà đất v8: ma trận đặc trưng tin chấm (79 cột V6 + mức giá khu vực + 32 PCA văn bản + điểm Ridge txt_ridge + 15 cột điều chế dc_*), cùng thứ tự cột như mô hình",
               "cột theo định nghĩa trong src/lib/features.py; txt_ridge ở " + DV_LN)
        luu_lgb(M8, "nd_v8_lightgbm.txt", "Đà Nẵng nhà đất v8: LightGBM (V6_PARAMS) học trên toàn phần CV")
        luu_ridge("nd_v8_ridge.parquet", KHO_ND, y_cv, kk(tr), None, CK_ND, kk(te) if MODE == "thu" else None, s_te)
    bao_ve("lưu nhà đất", _luu_nd)
    bao_ve("theo phường nhà đất", lambda: theo_phuong("nhà đất", "v8", yt, Pt["v8"], bt_.phuong.values))
    if MODE == "thu":                                                       # tái tạo độ phủ phần CV từ file B1 đóng băng
        kb = pd.read_parquet(ROOT / "results/w2/oof_g2/b1_khoang.parquet")
        say("  tái tạo từ b1_khoang.parquet: " + "; ".join(f"{bt} {muc}% phủ {100 * G.chi_so(kb.y, kb[f'L_{bt}_{muc}'], kb[f'U_{bt}_{muc}'], 1 - muc / 100)['phu']:.1f}%"
                                                           for bt in ("T0", "U0") for muc in (90, 80)))

# ======================================================================= chung cư Đà Nẵng
if "cc" in PHAN:
    S = pd.read_parquet(ROOT / "data/processed/df_scope_cc.parquet"); F = pd.read_parquet(ROOT / "results/w4/cc_folds.parquet")
    kiem_pham_vi("cc", S.id.values[(S.tap == "khoa").values])
    VB = pd.read_parquet(ROOT / "data/interim/cc_vi_tri_b.parquet"); assert (F.id.values == S.id.values).all() and (VB.id.values == S.id.values).all()
    y = S.y.values; cvm = (S.tap == "cv").values; khm = (S.tap == "khoa").values
    X = pd.DataFrame({"ln_dien_tich": np.log(S.area.values), "so_phong_ngu": pd.to_numeric(S.bedroom_count, errors="coerce").values,
                      "so_phong_tam": pd.to_numeric(S.bathroom_count, errors="coerce").values,
                      "huong_nha": S.house_direction.fillna("(trống)").astype("category").values,
                      "huong_ban_cong": S.balcony_direction.fillna("(trống)").astype("category").values,
                      "thang_idx": ((S.published_at.dt.year - 2025) * 12 + S.published_at.dt.month - 6).values})
    # danh mục của biến phân loại lấy từ phần CV (như cc_mo_hinh_vi_tri.py, vốn dựng trên phần CV)
    for c in ["huong_nha", "huong_ban_cong"]:
        X[c] = pd.Categorical(X[c].astype(str), categories=sorted(X.loc[cvm, c].astype(str).unique()))
    X[["x", "y_utm"]] = VB[["x", "y_utm"]].values
    # c3_7e (MÔ TẢ, điểm 385): văn bản đã che, 15 cột điều chế (bảng riêng XD), kho đếm phần CV
    import w6_tfidf_nhanh as TN
    from w6_h8s_lib import loai_h8s, kiem_h8s_lib; kiem_h8s_lib()
    posc = pd.Series(np.arange(len(S)), index=S.id.values); TXC = np.array([None] * len(S), dtype=object)
    for f_vb in ["cache/w4/cc/van_ban_che.parquet"] + (["cache/w4/cc_khoa/van_ban_che.parquet"] if MODE == "mo" else []):
        q = pd.read_parquet(ROOT / f_vb, columns=["id", "van_ban"]); ii = posc.loc[q.id.values].values
        TXC[ii] = [unicodedata.normalize("NFC", t).lower() for t in q.van_ban.values]; del q
    coc = np.array([t is not None for t in TXC]); assert coc[cvm].all() and (coc[khm].all() if MODE == "mo" else True)
    ar_c = S.area.values.astype(float)
    Bc = pd.DataFrame({"ln_area": np.log(ar_c), "mt_tren_can_dt": pd.to_numeric(S.frontage_width, errors="coerce").values / np.sqrt(ar_c),
                       "floor_count": pd.to_numeric(S.floor_count, errors="coerce").values})
    E7.kiem_trung(); XD = pd.DataFrame(np.nan, index=X.index, columns=E7.DC_COLS)
    XD.loc[X.index[coc], E7.DC_COLS] = E7.dieu_che(Bc.iloc[np.flatnonzero(coc)], TXC[coc])[E7.DC_COLS].values
    cv_c = np.flatnonzero(cvm); KHOC = TN.dem(TXC[cv_c]); GIUC = ~np.array([loai_h8s(t) for t in KHOC["names"]])
    CKC = TN.dem(TXC[khm], vocab=KHOC["names"])["C"] if MODE == "mo" else None; y_c, g_c = y[cv_c], S.nhom_du_an.values[cv_c]
    say(f"  chung cư: kho đếm phần CV {KHOC['C'].shape[0]:,} văn bản × {KHOC['C'].shape[1]:,} cụm; loại {(~GIUC).sum()} cụm lóng giá")
    fold = F.fold_du_an_s42.values
    SPL = [(f, np.flatnonzero(cvm & (fold != f)), np.flatnonzero(cvm & (fold == f))) for f in range(5)] if MODE == "thu" else [(-1, np.flatnonzero(cvm), np.flatnonzero(khm))]
    te_all = np.sort(np.concatenate([s[2] for s in SPL]));   # thứ tự gốc: bộ rút mẫu bootstrap trùng các lần trước
    P = {"mốc trung bình": np.full(len(S), np.nan), "c3": np.full(len(S), np.nan), "c3_7e": np.full(len(S), np.nan)}
    for f, tr, te in SPL:
        P["mốc trung bình"][te] = y[tr].mean()
        M3 = lgb.LGBMRegressor(**PARAMS_V4).fit(X.iloc[tr], y[tr]); P["c3"][te] = M3.predict(X.iloc[te])   # giữ mô hình để lưu (điểm 395)
        s_tr, s_te = TN.diem_mot(KHOC, y_c, g_c, np.searchsorted(cv_c, tr), np.searchsorted(cv_c, te) if MODE == "thu" else None, giu_cot=GIUC, Cc=CKC)
        P["c3_7e"][te] = lgb.LGBMRegressor(**PARAMS_V4).fit(X.iloc[tr].assign(txt_ridge=s_tr).join(XD.iloc[tr]), y[tr]).predict(
            X.iloc[te].assign(txt_ridge=s_te).join(XD.iloc[te]))
    yt = y[te_all]; Pt = {k: v[te_all] for k, v in P.items()}; St = S.iloc[te_all]
    if MODE == "thu":
        o = pd.read_parquet(ROOT / "results/w4/oof_cc/c3b__fold_du_an_s42.parquet").set_index("id").loc[St.id]
        say(f"  kiểm c3: lệch lớn nhất so với OOF đã lưu {np.abs(o.pred.values - Pt['c3']).max():.2e}")
        o = pd.read_parquet(ROOT / "results/w4/cc/oof/c3_7e__fold_du_an_s42.parquet").set_index("id").loc[St.id]
        l_c = np.abs(o.pred.values - Pt["c3_7e"]).max(); say(f"  kiểm c3_7e (MÔ TẢ): lệch lớn nhất so với OOF đã lưu {l_c:.2e}")
        assert l_c <= 1e-9, "c3_7e không khớp OOF: dừng"
    say("  c3_7e: MÔ TẢ — không thay bậc cuối (c3); kết quả tập khóa không dùng để đổi bậc cuối (điểm 385)")
    T = bang("chung cư", yt, Pt, St.nhom_du_an.values, cap=[("c3_7e", "c3")]); in_bang(T); KET.append(T)
    NHOMGIA.append(theo_nhom_gia("chung cư", yt, {"c3": Pt["c3"], "c3_7e": Pt["c3_7e"]}, St.nhom_du_an.values))
    gm = np.exp(yt); mm = (gm >= 15) & (gm <= 400)
    say(f"  chung cư, số mô tả: bỏ {int((~mm).sum())} tin có giá/m² ngoài [15; 400] triệu (còn {int(mm.sum())})")
    T = bang("chung cư", yt, Pt, St.nhom_du_an.values, cap=[("c3_7e", "c3")], mask=mm, ten_nhom="giá/m² trong [15; 400]"); in_bang(T); KET.append(T)
    don_vi_cc = np.where(St.du_an.astype(str).values != "", St.du_an.astype(str).values, "(không dự án) " + St.id.astype(str).values)
    bao_ve("phân rã c3", lambda: PHANRA.append(phan_ra("chung cư", "c3", yt, Pt["c3"], don_vi_cc, St.nhom_du_an.values)))
    def _luu_cc():
        luu_pq(pd.DataFrame({"id": St.id.values, "du_doan_moc_tb": Pt["mốc trung bình"], "du_doan_c3": Pt["c3"], "du_doan_c3_7e": Pt["c3_7e"]}), "cc_du_doan.parquet",
               "Chung cư: dự đoán từng tin chấm (mốc trung bình, c3 bậc cuối, c3_7e chỉ mô tả)", DV_LN)
        luu_pq(X.iloc[te].reset_index(drop=True).assign(id=S.id.values[te]), "cc_c3_dac_trung.parquet",
               "Chung cư c3: ma trận đặc trưng tin chấm (ln diện tích, phòng ngủ, phòng tắm, hướng nhà, hướng ban công, tháng, tọa độ UTM x, y_utm)", "ln diện tích m²; tọa độ UTM mét")
        luu_lgb(M3, "cc_c3_lightgbm.txt", "Chung cư c3: LightGBM (PARAMS_V4) học trên toàn phần CV")
        if MODE == "thu":                                                   # chỉ chạy thử hàm lưu Ridge (c3_7e không phải bậc cuối)
            luu_ridge("cc_c3_7e_ridge_THU.parquet", KHOC, y_c, np.searchsorted(cv_c, tr), GIUC, CKC, np.searchsorted(cv_c, te), s_te)
    bao_ve("lưu chung cư", _luu_cc)
    bao_ve("theo phường chung cư", lambda: theo_phuong("chung cư", "c3", yt, Pt["c3"], St.phuong.values))

# ======================================================================= TP. HCM
if "hcm" in PHAN:
    t0 = time.time(); NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
    d = pd.read_parquet(ROOT / "data/processed/df_scope_hcm.parquet"); F = pd.read_parquet(ROOT / "results/w4/hcm_folds.parquet")
    Gp = pd.read_parquet(ROOT / "results/w4/hcm_groups.parquet"); Tf = pd.read_parquet(ROOT / "data/interim/hcm_tab_features.parquet")
    assert (F.id.values == d.id.values).all() and (Gp.id.values == d.id.values).all() and (Tf.id.values == d.id.values).all()
    kiem_pham_vi("hcm", d.id.values[(F.tap == "khoa").values])
    # như hcm_mo_hinh.py, nhưng giữ cả phần CV và tập khóa; danh mục biến phân loại lấy từ phần CV
    b = pd.DataFrame({"id": d.id, "y": d.y, "ln_area": np.log(d.area), "loai": d.property_type_name, "la_dat": (d.property_type_name == "Đất").astype(int),
                      "quan": d.quan, "phuong": d.phuong, "unit_cv": d.don_vi, "nhom_don_vi": Gp.nhom_don_vi,
                      "thang_idx": (d.published_at.dt.year - 2025) * 12 + d.published_at.dt.month - 6,
                      "huong": d.house_direction.astype(object).where(d.house_direction.notna(), "thieu").map(NFC)})
    for c in Tf.columns:
        if c != "id": b[c] = Tf[c].values
    fg = b.frontage_width_goc.where(b.mat_tien_goc_sau_lt3 == 0)
    for suf, f_, r_ in [("", b.frontage_width, b.road_width), ("_g", fg, b.road_width_goc)]:
        b["mt_tren_can_dt" + suf] = f_ / np.exp(b.ln_area / 2); b["ln_road" + suf] = np.log(r_)
    cvm = (F.tap == "cv").values; khm = (F.tap == "khoa").values
    for c in CAT_P1: b[c] = pd.Categorical(b[c].astype(str), categories=sorted(b.loc[cvm, c].astype(str).unique()))
    y = b.y.values; H2 = [c for c in V2 if c not in ["co_mat_tien", "co_khu_do_thi"]]
    V = np.full((len(b), 768), np.nan, dtype=np.float32)
    pos = pd.Series(np.arange(len(b)), index=b.id.values)
    V[pos.loc[pd.read_parquet(ROOT / "cache/w4/hcm/h7_van_ban_che.parquet", columns=["id"]).id.values].values] = np.load(ROOT / "cache/w4/hcm/h7_vec_che.npy")
    if MODE == "mo":
        V[pos.loc[pd.read_parquet(ROOT / "cache/w4/hcm/van_ban_che.parquet", columns=["id"]).id.values].values] = np.load(ROOT / "cache/w4/hcm/vec_che.npy")
        assert np.isfinite(V[khm]).all()
    # h8s: văn bản đã che (NFC, chữ thường), 15 cột điều chế, kho đếm TF-IDF nhanh trên phần CV (điểm 361–363)
    import w6_tfidf_nhanh as TN
    from w6_h8s_lib import loai_h8s, kiem_h8s_lib; kiem_h8s_lib()
    TXT8 = np.array([None] * len(b), dtype=object)
    for f_vb in ["cache/w4/hcm/h7_van_ban_che.parquet"] + (["cache/w4/hcm/van_ban_che.parquet"] if MODE == "mo" else []):
        q = pd.read_parquet(ROOT / f_vb, columns=["id", "van_ban"]); ii = pos.loc[q.id.values].values
        TXT8[ii] = [unicodedata.normalize("NFC", t).lower() for t in q.van_ban.values]; del q
    co_vb = np.array([t is not None for t in TXT8]); assert co_vb[cvm].all() and (co_vb[khm].all() if MODE == "mo" else True)
    E7.kiem_trung(); DC8 = E7.dieu_che(b.iloc[np.flatnonzero(co_vb)], TXT8[co_vb])
    for c in E7.DC_COLS:
        b[c] = np.nan; b.loc[b.index[co_vb], c] = DC8[c].values
    cv_idx = np.flatnonzero(cvm); t_k = time.time(); KHO = TN.dem(TXT8[cv_idx]); GIU = ~np.array([loai_h8s(t) for t in KHO["names"]])
    CK = TN.dem(TXT8[khm], vocab=KHO["names"])["C"] if MODE == "mo" else None
    say(f"  kho đếm phần CV: {KHO['C'].shape[0]:,} văn bản × {KHO['C'].shape[1]:,} cụm; h8s loại {(~GIU).sum()} cụm ({time.time() - t_k:.0f} giây)")
    def loc(tr, te):                                                        # như hcm_mo_hinh.loc(…, "nhom_don_vi")
        sp = GroupKFold(5, shuffle=True, random_state=SEED).split(np.arange(len(tr)), groups=b["nhom_don_vi"].values[tr])
        parts = [LocationEncoder().fit(b.iloc[tr[a]], y[tr[a]]).transform(b.iloc[tr[c]]) for a, c in sp]
        return pd.concat(parts).loc[b.index[tr]], LocationEncoder().fit(b.iloc[tr], y[tr]).transform(b.iloc[te])
    fold = F.fold_don_vi_s42.values
    SPL = [(f, np.flatnonzero(cvm & (fold != f)), np.flatnonzero(cvm & (fold == f))) for f in range(1 if FOLD0 else 5)] if MODE == "thu" else [(-1, np.flatnonzero(cvm), np.flatnonzero(khm))]
    te_all = np.sort(np.concatenate([s[2] for s in SPL]));   # thứ tự gốc: bộ rút mẫu bootstrap trùng các lần trước
    p7 = np.full(len(b), np.nan); p8 = np.full(len(b), np.nan); yk = y[cv_idx]; gk = b.nhom_don_vi.values[cv_idx]
    DUP = np.zeros(len(b), bool); AREA = np.exp(b.ln_area.values)          # #6b
    for f, tr, te in SPL:
        Ltr, Lte = loc(tr, te); Ttr, Tte = pca_txt(V, tr, te, b.index[tr], b.index[te])
        p7[te] = lgb.LGBMRegressor(**V6_PARAMS).fit(b.iloc[tr][H2].join(Ltr).join(Ttr), y[tr]).predict(b.iloc[te][H2].join(Lte).join(Tte))
        tr_k = np.searchsorted(cv_idx, tr); assert (cv_idx[tr_k] == tr).all()          # h8s: chỉ số trong kho đếm (y chỉ đọc ở tr)
        te_k = np.searchsorted(cv_idx, te) if MODE == "thu" else None
        s_tr, s_te = TN.diem_mot(KHO, yk, gk, tr_k, te_k, giu_cot=GIU, Cc=CK)
        XHte = b.iloc[te][H2].join(Lte).join(Tte).assign(txt_ridge=s_te).join(b.iloc[te][E7.DC_COLS])
        MH = lgb.LGBMRegressor(**V6_PARAMS).fit(b.iloc[tr][H2].join(Ltr).join(Ttr).assign(txt_ridge=s_tr).join(b.iloc[tr][E7.DC_COLS]), y[tr]); p8[te] = MH.predict(XHte)
        DUP[te] = gan_trung(V, AREA, tr, te)
        say(f"TP. HCM: xong fold {f} ({time.time() - t0:.0f} giây)")
    yt = y[te_all]; bt_ = b.iloc[te_all]
    if MODE == "thu":
        o = pd.read_parquet(ROOT / "results/w4/oof_hcm/h7__fold_don_vi_s42.parquet").set_index("id").loc[bt_.id]
        say(f"  kiểm h7: lệch lớn nhất so với OOF đã lưu {np.abs(o.pred.values - p7[te_all]).max():.2e}" + (" (chỉ fold 0)" if FOLD0 else ""))
        o = pd.read_parquet(ROOT / "results/w4/oof_hcm/h8s__fold_don_vi_s42.parquet").set_index("id").loc[bt_.id]
        l8 = np.abs(o.pred.values - p8[te_all]).max(); say(f"  kiểm h8s: lệch lớn nhất so với OOF đã lưu {l8:.2e}" + (" (chỉ fold 0)" if FOLD0 else ""))
        assert l8 <= 1e-9, "h8s không khớp OOF: dừng"
    PH = {"h7": p7[te_all], "h8s": p8[te_all]}
    T = bang("TP. HCM", yt, PH, bt_.nhom_don_vi.values, cap=[("h8s", "h7")]); in_bang(T); KET.append(T)
    NHOMGIA.append(theo_nhom_gia("TP. HCM", yt, PH, bt_.nhom_don_vi.values))
    dup_t = DUP[te_all]; say(f"  #6b TP. HCM: {int(dup_t.sum()):,}/{len(dup_t):,} tin chấm ({dup_t.mean():.2%}) có bản gần trùng ở phần học (cos ≥ 0,97, diện tích ±1%)")
    T = bang("TP. HCM", yt, PH, bt_.nhom_don_vi.values, cap=[("h8s", "h7")], mask=~dup_t, ten_nhom="bỏ tin gần trùng phần học"); in_bang(T); KET.append(T)
    for k in ("h7", "h8s"): PHANRA.append(phan_ra("TP. HCM", k, yt, PH[k], bt_.unit_cv.values, bt_.nhom_don_vi.values))
    def _luu_hcm():
        luu_pq(pd.DataFrame({"id": bt_.id.values, "du_doan_h7": PH["h7"], "du_doan_h8s": PH["h8s"]}), "hcm_du_doan.parquet", "TP. HCM: dự đoán từng tin chấm (h7, h8s bậc cuối)", DV_LN)
        luu_pq(XHte.reset_index(drop=True).assign(id=b.id.values[te]), "hcm_h8s_dac_trung.parquet",
               "TP. HCM h8s: ma trận đặc trưng tin chấm (cột H2 + mức giá khu vực + 32 PCA văn bản + txt_ridge + 15 cột dc_*), cùng thứ tự cột như mô hình", "txt_ridge ở " + DV_LN)
        luu_lgb(MH, "hcm_h8s_lightgbm.txt", "TP. HCM h8s: LightGBM (V6_PARAMS) học trên toàn phần CV")
        luu_ridge("hcm_h8s_ridge.parquet", KHO, yk, tr_k, GIU, CK, te_k, s_te)
    bao_ve("lưu TP. HCM", _luu_hcm)
    bao_ve("theo phường TP. HCM", lambda: theo_phuong("TP. HCM", "h8s", yt, PH["h8s"], bt_.quan.astype(str).values + " | " + bt_.phuong.astype(str).values))

# ======================================================================= Hà Nội (điểm 366–374)
if "hn" in PHAN:
    t0 = time.time(); NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
    import w6_tfidf_nhanh as TN
    from w6_h8s_lib import loai_h8s, kiem_h8s_lib; kiem_h8s_lib()
    d = pd.read_parquet(ROOT / "data/processed/df_scope_hn.parquet"); F = pd.read_parquet(ROOT / "results/w4/hn/hn_folds.parquet")
    Gp = pd.read_parquet(ROOT / "results/w4/hn/hn_groups.parquet"); Tf = pd.read_parquet(ROOT / "data/interim/hn_tab_features.parquet")
    assert (F.id.values == d.id.values).all() and (Gp.id.values == d.id.values).all() and (Tf.id.values == d.id.values).all()
    kiem_pham_vi("hn", d.id.values[(F.tap == "khoa").values])
    # như hcm_mo_hinh.py (qua hn_mo_hinh.py), giữ cả phần CV và tập khóa; danh mục biến phân loại lấy từ phần CV
    b = pd.DataFrame({"id": d.id, "y": d.y, "ln_area": np.log(d.area), "loai": d.property_type_name, "la_dat": (d.property_type_name == "Đất").astype(int),
                      "quan": d.quan, "phuong": d.phuong, "unit_cv": d.don_vi, "nhom_don_vi": Gp.nhom_don_vi,
                      "thang_idx": (d.published_at.dt.year - 2025) * 12 + d.published_at.dt.month - 6,
                      "huong": d.house_direction.astype(object).where(d.house_direction.notna(), "thieu").map(NFC)})
    for c in Tf.columns:
        if c != "id": b[c] = Tf[c].values
    fg = b.frontage_width_goc.where(b.mat_tien_goc_sau_lt3 == 0)
    for suf, f_, r_ in [("", b.frontage_width, b.road_width), ("_g", fg, b.road_width_goc)]:
        b["mt_tren_can_dt" + suf] = f_ / np.exp(b.ln_area / 2); b["ln_road" + suf] = np.log(r_)
    cvm = (F.tap == "cv").values; khm = (F.tap == "khoa").values
    for c in CAT_P1: b[c] = pd.Categorical(b[c].astype(str), categories=sorted(b.loc[cvm, c].astype(str).unique()))
    y = b.y.values; H2 = [c for c in V2 if c not in ["co_mat_tien", "co_khu_do_thi"]]
    pos = pd.Series(np.arange(len(b)), index=b.id.values)
    TXT8 = np.array([None] * len(b), dtype=object)
    for f_vb in ["cache/w4/hn/van_ban_che.parquet"] + (["cache/w4/hn_khoa/van_ban_che.parquet"] if MODE == "mo" else []):
        q = pd.read_parquet(ROOT / f_vb, columns=["id", "van_ban"]); ii = pos.loc[q.id.values].values
        TXT8[ii] = [unicodedata.normalize("NFC", t).lower() for t in q.van_ban.values]; del q
    co_vb = np.array([t is not None for t in TXT8]); assert co_vb[cvm].all() and (co_vb[khm].all() if MODE == "mo" else True)
    E7.kiem_trung(); DC8 = E7.dieu_che(b.iloc[np.flatnonzero(co_vb)], TXT8[co_vb])
    for c in E7.DC_COLS:
        b[c] = np.nan; b.loc[b.index[co_vb], c] = DC8[c].values
    cv_idx = np.flatnonzero(cvm); t_k = time.time(); KHO = TN.dem(TXT8[cv_idx]); GIU = ~np.array([loai_h8s(t) for t in KHO["names"]])
    CK = TN.dem(TXT8[khm], vocab=KHO["names"])["C"] if MODE == "mo" else None
    say(f"  Hà Nội: kho đếm phần CV {KHO['C'].shape[0]:,} văn bản × {KHO['C'].shape[1]:,} cụm; loại {(~GIU).sum()} cụm lóng giá ({time.time() - t_k:.0f} giây)")
    def loc(tr, te):                                                        # như hn_mo_hinh.loc (fold trong theo nhóm đơn vị)
        sp = GroupKFold(5, shuffle=True, random_state=SEED).split(np.arange(len(tr)), groups=b["nhom_don_vi"].values[tr])
        parts = [LocationEncoder().fit(b.iloc[tr[a]], y[tr[a]]).transform(b.iloc[tr[c]]) for a, c in sp]
        return pd.concat(parts).loc[b.index[tr]], LocationEncoder().fit(b.iloc[tr], y[tr]).transform(b.iloc[te])
    fold = F.fold_don_vi_s42.values
    SPL = [(f, np.flatnonzero(cvm & (fold != f)), np.flatnonzero(cvm & (fold == f))) for f in range(1 if FOLD0 else 5)] if MODE == "thu" else [(-1, np.flatnonzero(cvm), np.flatnonzero(khm))]
    te_all = np.sort(np.concatenate([s[2] for s in SPL]))
    p0 = np.full(len(b), np.nan); p7 = np.full(len(b), np.nan); yk = y[cv_idx]; gk = b.nhom_don_vi.values[cv_idx]
    for f, tr, te in SPL:
        Ltr, Lte = loc(tr, te); Xtr, Xte = b.iloc[tr][H2].join(Ltr), b.iloc[te][H2].join(Lte)
        p0[te] = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr, y[tr]).predict(Xte)
        tr_k = np.searchsorted(cv_idx, tr); assert (cv_idx[tr_k] == tr).all()
        te_k = np.searchsorted(cv_idx, te) if MODE == "thu" else None
        s_tr, s_te = TN.diem_mot(KHO, yk, gk, tr_k, te_k, giu_cot=GIU, Cc=CK)
        XNte = Xte.assign(txt_ridge=s_te).join(b.iloc[te][E7.DC_COLS])
        MN = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr.assign(txt_ridge=s_tr).join(b.iloc[tr][E7.DC_COLS]), y[tr]); p7[te] = MN.predict(XNte)
        say(f"Hà Nội: xong fold {f} ({time.time() - t0:.0f} giây)")
    yt = y[te_all]; bt_ = b.iloc[te_all]
    if MODE == "thu":
        for k, pp in [("hn_nen", p0), ("hn_7e", p7)]:
            o = pd.read_parquet(ROOT / f"results/w4/hn/oof/{k}__fold_don_vi_s42.parquet").set_index("id").loc[bt_.id]
            l_ = np.abs(o.pred.values - pp[te_all]).max(); say(f"  kiểm {k}: lệch lớn nhất so với OOF đã lưu {l_:.2e}" + (" (chỉ fold 0)" if FOLD0 else ""))
            assert l_ <= 1e-9, f"{k} không khớp OOF: dừng"
    PH = {"hn_nen": p0[te_all], "hn_7e": p7[te_all]}
    T = bang("Hà Nội", yt, PH, bt_.nhom_don_vi.values, cap=[("hn_7e", "hn_nen")]); in_bang(T); KET.append(T)
    NHOMGIA.append(theo_nhom_gia("Hà Nội", yt, PH, bt_.nhom_don_vi.values))
    for k in ("hn_nen", "hn_7e"): PHANRA.append(phan_ra("Hà Nội", k, yt, PH[k], bt_.unit_cv.values, bt_.nhom_don_vi.values))
    def _luu_hn():
        luu_pq(pd.DataFrame({"id": bt_.id.values, "du_doan_hn_nen": PH["hn_nen"], "du_doan_hn_7e": PH["hn_7e"]}), "hn_du_doan.parquet", "Hà Nội: dự đoán từng tin chấm (hn_nen, hn_7e bậc cuối)", DV_LN)
        luu_pq(XNte.reset_index(drop=True).assign(id=b.id.values[te]), "hn_7e_dac_trung.parquet",
               "Hà Nội hn_7e: ma trận đặc trưng tin chấm (cột H2 + mức giá khu vực + txt_ridge + 15 cột dc_*), cùng thứ tự cột như mô hình", "txt_ridge ở " + DV_LN)
        luu_lgb(MN, "hn_7e_lightgbm.txt", "Hà Nội hn_7e: LightGBM (V6_PARAMS) học trên toàn phần CV")
        luu_ridge("hn_7e_ridge.parquet", KHO, yk, tr_k, GIU, CK, te_k, s_te)
    bao_ve("lưu Hà Nội", _luu_hn)
    bao_ve("theo phường Hà Nội", lambda: theo_phuong("Hà Nội", "hn_7e", yt, PH["hn_7e"], bt_.quan.astype(str).values + " | " + bt_.phuong.astype(str).values))

ph = "_".join(PHAN) + ("_fold0" if FOLD0 else "")
if KET: pd.concat(KET).to_csv(OUT / f"cham_{ph}.csv", index=False, encoding="utf-8-sig")
if NHOMGIA: pd.concat(NHOMGIA).to_csv(OUT / f"cham_{ph}_nhom_gia.csv", index=False, encoding="utf-8-sig")
if PHANRA: pd.DataFrame(PHANRA).to_csv(OUT / f"cham_{ph}_phan_ra.csv", index=False, encoding="utf-8-sig")
if KHOANG: pd.DataFrame(KHOANG).to_csv(OUT / f"cham_{ph}_khoang_T0_U0.csv", index=False, encoding="utf-8-sig")
if HIEU: pd.DataFrame(HIEU).to_csv(OUT / f"cham_{ph}_hieu_dinh_vi.csv", index=False, encoding="utf-8-sig")
if THEO_PHUONG: pd.concat(THEO_PHUONG).to_csv(OUT / f"cham_{ph}_theo_phuong.csv", index=False, encoding="utf-8-sig")
def _manifest():
    if MAN: pd.DataFrame(MAN).to_csv(LUU / f"manifest_{ph}.csv", index=False, encoding="utf-8-sig")
    fs = sorted(LUU.glob("manifest_*.csv"))
    if not fs: return
    A = pd.concat([pd.read_csv(f, encoding="utf-8-sig") for f in fs])
    md = ("# MANIFEST: lưu tập khóa cho app demo chạy cục bộ (decision_log điểm 395)\n\n"
          "Ngoài git. Không dùng để chọn hay chỉnh mô hình. Tạo bởi `src/w4/cham_tap_khoa.py` chế độ " + MODE + ".\n\n"
          "Thang: y = ln(giá/m², triệu đồng); giá/m² (triệu đồng) = exp(dự đoán). Khoảng T0/U0: cận dưới/trên cùng thang ln.\n\n"
          "Chưa lưu: bộ mã hóa mức giá khu vực và PCA văn bản (giá trị của tin chấm đã có sẵn trong ma trận đặc trưng).\n\n"
          "Vector văn bản tập khóa TP. HCM: DÙNG LẠI bản nhúng ngày 25/11 (văn bản đã che trùng từng tin, cùng mô hình và cấu hình nhúng; decision_log điểm 396).\n\n")
    for r in A.itertuples():
        md += f"## {r.file}\n\n- Nội dung: {r.mo_ta}\n- Đơn vị: {r.don_vi}\n- Số dòng (mô hình: số cột vào): {r.so_dong}\n- md5: `{r.md5}`\n- Cột: {r.cot}\n\n"
    (LUU / "MANIFEST.md").write_text(md, encoding="utf-8"); say(f"  MANIFEST.md: {len(A)} file")
bao_ve("manifest", _manifest)
say(f"Xong chế độ {MODE}, phần {PHAN}.")
LOG.close()
