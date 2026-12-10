# W4 2c (decision_log điểm 205–210, sửa ở điểm 219–220; docs/w4/SPEC_TUAN4.md mục 2c): tin rao lệch giá và việc người bán đổi giá. PHÉP ĐO, không tính phép thử.
# Chỉ phần CV, s42; chỉ đọc dự đoán ngoài fold đã lưu (v6, v1); B0 = trung bình y theo tháng trên tin học của từng fold. Không học mô hình.
# Chạy từ thư mục gốc:
#   python src/w4/w4_2c_rao_lech.py doc    → cache/w4/2c_doc_30.txt (30 nhóm để đọc tay; KHÔNG in sai số)
#   python src/w4/w4_2c_rao_lech.py tinh   → results/w4/w4_2c_chi_so.csv, w4_2c_do_nhay.csv, log_w4_2c.txt
import sys
sys.path.insert(0, "src/lib")
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata
from eval_lib import load_p1, read_oof, iter_folds_p1, SEED, ROOT

CHE_DO = sys.argv[1] if len(sys.argv) > 1 else "tinh"
COL, NB = "fold_don_vi_s42", 1000
NGUONG = 0.005
OUT, CACHE = ROOT / "results/w4", ROOT / "cache/w4"
OUT.mkdir(parents=True, exist_ok=True); CACHE.mkdir(parents=True, exist_ok=True)

b_all = load_p1(with_osm=False)
cv = (b_all.tap == "cv").values
B = b_all[cv].reset_index(drop=True)
assert len(B) == 43187
S = pd.read_parquet(ROOT / "data/processed/df_scope_p1.parquet", columns=["name", "description", "price_vnd", "area", "published_at", "raw_row", "street_name", "ward_name"])
S = S.iloc[B.scope_row.values].reset_index(drop=True)
B["t"] = pd.to_datetime(S.published_at.values, format="ISO8601")
B["raw_row_"] = S.raw_row.values

# ---------- nhóm: f = sớm nhất, l = muộn nhất ----------
sz = B.groupby("nhom_tai_san").id.transform("size")
G = B[sz >= 2].sort_values(["nhom_tai_san", "t", "raw_row_"])
F, Lst = G.groupby("nhom_tai_san").head(1).set_index("nhom_tai_san"), G.groupby("nhom_tai_san").tail(1).set_index("nhom_tai_san")
ia = np.log(G.groupby("nhom_tai_san").apply(lambda x: S.area.values[x.index].max() / S.area.values[x.index].min(), include_groups=False))
assert (ia <= 0.01).all(), "có nhóm lệch diện tích > 1%"
dthô = (Lst.y - F.y).rename("d_tho")
grp = pd.DataFrame({"i_f": F.index.map(lambda g: F.loc[g].name) if False else None}, index=F.index)
grp = pd.DataFrame(index=F.index)
grp["i_f"] = G.groupby("nhom_tai_san").head(1).index.values     # vị trí dòng trong B
grp["i_l"] = G.groupby("nhom_tai_san").tail(1).index.values
grp["d_tho"] = dthô.values
grp["ngay"] = (Lst.t - F.t).dt.days.values
grp["nhom_don_vi"] = F.nhom_don_vi.values
grp["unit_cv"] = F.unit_cv.values
grp["C"] = grp.d_tho.abs() > NGUONG
print(f"Nhóm ≥ 2 tin: {len(grp):,}; C (đổi giá): {int(grp.C.sum()):,} (giảm {int((grp.d_tho < -NGUONG).sum())}, tăng {int((grp.d_tho > NGUONG).sum())}); K: {int((~grp.C).sum()):,}")

if CHE_DO == "doc":
    rng = np.random.default_rng(SEED)
    chon = rng.choice(grp.index[grp.C].to_numpy(), size=30, replace=False)
    with open(CACHE / "2c_doc_30.txt", "w", encoding="utf-8") as fh:
        for k, g in enumerate(chon, 1):
            rows = G[G.nhom_tai_san == g]
            print(f"===== Nhóm {k}/30 (nhom_tai_san {g}) =====", file=fh)
            for i in rows.index:
                s = S.iloc[i]
                print(f"  [{B.t[i]:%Y-%m-%d}] {B.id[i]} | {s.street_name} / {s.ward_name} | giá {s.price_vnd / 1e9:.3f} tỷ | {s.area:g} m²", file=fh)
                print(f"     tiêu đề: {' '.join(str(s['name']).split())[:160]}", file=fh)
                print(f"     mô tả  : {' '.join(str(s.description).split())[:400]}", file=fh)
    print(f"Đã ghi {CACHE / '2c_doc_30.txt'} (30 nhóm; không có sai số)")
    sys.exit(0)

# ====================== tính ======================
LOG = open(OUT / "log_w4_2c.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

def oof(tag):
    d = read_oof(f"results/w2/oof_p1/{tag}__{COL}.parquet").set_index("scope_row").loc[B.scope_row]
    assert np.allclose(d.y.values, B.y.values) and d.pred.notna().all(), tag
    return d.pred.values

P = {"v6": oof("v6"), "v1": oof("v1")}
p0 = np.full(len(B), np.nan)                                       # B0: trung bình y theo tháng trên tin học của fold
MU, fold_cua = {}, np.full(len(B), -1)
for f, tr, te in iter_folds_p1(B, COL):
    m = pd.Series(B.y.values[tr]).groupby(B.thang_idx.values[tr]).mean()
    MU[f] = (m, B.y.values[tr].mean()); fold_cua[te] = f
    p0[te] = pd.Series(B.thang_idx.values[te]).map(m).fillna(B.y.values[tr].mean()).values
P["B0"] = p0
# Điểm 220: τ = μ(tháng l) − μ(tháng f), μ = bảng trung bình tháng của B0 ở fold chứa tin lần đầu f. Không phụ thuộc mô hình; dùng như nhau cho v6, v1, B0.
def mu(f, thang):
    m, tb = MU[f]; return m.get(thang, tb)
grp["tau"] = [mu(fold_cua[i], B.thang_idx.values[j]) - mu(fold_cua[i], B.thang_idx.values[i]) for i, j in zip(grp.i_f, grp.i_l)]
grp["d"] = grp.d_tho - grp.tau                                     # Δ_mới (chính)
y6 = P["v6"]
grp["d_v6"] = grp.d_tho - (y6[grp.i_l] - y6[grp.i_f])              # bản cũ khử bằng v6 (= r6_l − r6_f): chỉ in trong log, bỏ khỏi kết luận
R = {k: B.y.values - p for k, p in P.items()}
for k in P:
    grp[f"r_{k}"] = R[k][grp.i_f]
# độ nhạy 2: sai số trừ trung bình r của tin khác cùng đơn vị (không kể tin của nhóm)
trong_nhom = set(G.index)
for k in P:
    r = pd.Series(R[k])
    u = B.unit_cv.values
    tong = r.groupby(u).sum(); dem = r.groupby(u).size()
    tn = pd.Series(R[k][G.index], index=G.index).groupby(G.nhom_tai_san.values).sum()
    nn = G.groupby("nhom_tai_san").size()
    # tin của nhóm có thể nằm ở nhiều đơn vị; trừ phần của nhóm thuộc đúng đơn vị của tin lần đầu
    tn_u = pd.Series(R[k][G.index], index=G.index)[B.unit_cv.values[G.index] == np.repeat(grp.unit_cv.values, nn.values)].groupby(
        G.nhom_tai_san.values[B.unit_cv.values[G.index] == np.repeat(grp.unit_cv.values, nn.values)]).agg(["sum", "size"]).reindex(grp.index).fillna(0)
    con_lai = dem.reindex(grp.unit_cv).values - tn_u["size"].values
    tb = (tong.reindex(grp.unit_cv).values - tn_u["sum"].values) / np.where(con_lai > 0, con_lai, np.nan)
    grp[f"rw_{k}"] = grp[f"r_{k}"] - tb
grp.drop(columns="d_v6").to_csv(OUT / "w4_2c_nhom.csv", encoding="utf-8-sig")

# ---------- chỉ số ----------
def chi_so(g, rcol, dcol, w=None):
    """P1 (Spearman có trọng số = số lần rút), P2, E0, E2 trên tập g (các nhóm C)."""
    r, d = g[rcol].values, g[dcol].values
    w = np.ones(len(g)) if w is None else w
    ok = ~np.isnan(r)
    r, d, w = r[ok], d[ok], w[ok]
    rr, rd = rankdata(np.repeat(r, w.astype(int))), rankdata(np.repeat(d, w.astype(int)))
    p1 = np.corrcoef(rr, rd)[0, 1]
    W = w.sum()
    p2 = (w * (np.sign(d) == -np.sign(r))).sum() / W
    e0 = (w * (d > 0)).sum() / W * (w * (r < 0)).sum() / W + (w * (d < 0)).sum() / W * (w * (r > 0)).sum() / W
    return p1, p2, e0, p2 - e0

def bang(g, dcol, nhan, boots=True):
    rows = {}
    for k in ["v6", "v1", "B0"]:
        p1, p2, e0, e2 = chi_so(g, f"{k}", dcol) if False else chi_so(g, f"r_{k}" if not nhan.startswith("ĐN2") else f"rw_{k}", dcol)
        rows[k] = dict(P1=p1, P2=p2, E0=e0, E2=e2)
    # bootstrap theo nhóm đơn vị của tin lần đầu
    cl, _ = pd.factorize(g.nhom_don_vi)
    K = cl.max() + 1
    Wb = np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=NB)
    bs = {k: [] for k in ["v6", "v1", "B0"]}
    for wv in Wb:
        w = wv[cl]
        for k in bs:
            bs[k].append(chi_so(g, f"r_{k}" if not nhan.startswith("ĐN2") else f"rw_{k}", dcol, w))
    bs = {k: np.array(v) for k, v in bs.items()}
    q = lambda a: (np.nanpercentile(a, 2.5), np.nanpercentile(a, 97.5))
    out = []
    for k in ["v6", "v1", "B0"]:
        out.append(dict(tap=nhan, delta=dcol, chi_so="P1", mo_hinh=k, gia_tri=rows[k]["P1"], lo=q(bs[k][:, 0])[0], hi=q(bs[k][:, 0])[1]))
        out.append(dict(tap=nhan, delta=dcol, chi_so="P2", mo_hinh=k, gia_tri=rows[k]["P2"], lo=q(bs[k][:, 1])[0], hi=q(bs[k][:, 1])[1]))
        out.append(dict(tap=nhan, delta=dcol, chi_so="E0 (mốc xáo trộn, kỳ vọng)", mo_hinh=k, gia_tri=rows[k]["E0"], lo=np.nan, hi=np.nan))
        out.append(dict(tap=nhan, delta=dcol, chi_so="E2 = P2 − E0", mo_hinh=k, gia_tri=rows[k]["E2"], lo=q(bs[k][:, 3])[0], hi=q(bs[k][:, 3])[1]))
    for ten, a, c, j in [("dP1 = P1(v6) − P1(B0)", "v6", "B0", 0), ("dE2 = E2(v6) − E2(B0)", "v6", "B0", 3), ("P3 = P1(v6) − P1(v1)", "v6", "v1", 0)]:
        d0 = rows[a]["P1" if j == 0 else "E2"] - rows[c]["P1" if j == 0 else "E2"]
        lo, hi = q(bs[a][:, j] - bs[c][:, j])
        out.append(dict(tap=nhan, delta=dcol, chi_so=ten, mo_hinh=f"{a} − {c}", gia_tri=d0, lo=lo, hi=hi))
    return out

C = grp[grp.C]
say(f"2c. Phần CV, s42. Nhóm ≥ 2 tin {len(grp):,}; C {len(C):,} (giảm {int((C.d_tho < 0).sum())}, tăng {int((C.d_tho > 0).sum())}); K {int((~grp.C).sum()):,}; "
    f"{C.nhom_don_vi.nunique():,} nhóm đơn vị trong C")
say(f"Δ_mới (khử bằng bảng tháng của B0): trung vị {np.median(C.d):+.4f}; Δ thô: trung vị {np.median(C.d_tho):+.4f}; τ: trung vị {np.median(C.tau):+.4f}, "
    f"p5 {np.percentile(C.tau, 5):+.4f}, p95 {np.percentile(C.tau, 95):+.4f}; tỉ lệ nhóm τ = 0 (cùng tháng): {(C.tau == 0).mean():.1%}")
rows = bang(C, "d", "chính") + bang(C, "d_tho", "chính (Δ thô)")
cu = pd.DataFrame(bang(C, "d_v6", "ĐỐI CHIẾU"))                     # Δ khử bằng v6 (điểm 219): chỉ in log, không ghi csv
# xáo trộn (điểm ước lượng, Δ chính)
rng = np.random.default_rng(SEED)
for k in ["v6", "v1", "B0"]:
    r, d = C[f"r_{k}"].values, C.d.values
    perm = np.array([(np.sign(rng.permutation(d)) == -np.sign(r)).mean() for _ in range(NB)])
    rows.append(dict(tap="chính", delta="d", chi_so="P2 xáo trộn (trung bình; 2,5–97,5%)", mo_hinh=k, gia_tri=perm.mean(), lo=np.percentile(perm, 2.5), hi=np.percentile(perm, 97.5)))
# P4
def p4(g_all, k, w=None):
    a = g_all[f"r_{k}"].abs().values; c = g_all.C.values
    w = np.ones(len(g_all)) if w is None else w
    med = lambda v, ww: np.median(np.repeat(v, ww.astype(int))) if ww.sum() else np.nan
    return med(a[c], w[c]) - med(a[~c], w[~c])
cl, _ = pd.factorize(grp.nhom_don_vi); K = cl.max() + 1
Wb = np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=NB)
for k in ["v6", "B0"]:
    bs = np.array([p4(grp, k, wv[cl]) for wv in Wb])
    rows.append(dict(tap="C so với K", delta="", chi_so="P4 = trung vị |r_f| (C) − (K)", mo_hinh=k, gia_tri=p4(grp, k), lo=np.nanpercentile(bs, 2.5), hi=np.nanpercentile(bs, 97.5)))
T = pd.DataFrame(rows)
T.to_csv(OUT / "w4_2c_chi_so.csv", index=False, encoding="utf-8-sig")

# độ nhạy
dn = []
for nhan, g in [("ĐN1: bỏ |Δ thô| > ln 2", C[C.d_tho.abs() <= np.log(2)]), ("ĐN2: r trừ trung bình đơn vị", C[C.rw_v6.notna()]),
                ("ĐN3: cách ≥ 14 ngày", C[C.ngay >= 14])]:
    say(f"{nhan}: {len(g):,} nhóm")
    dn += [r_ for r_ in bang(g, "d", nhan) if r_["chi_so"] in ("P1", "E2 = P2 − E0", "dP1 = P1(v6) − P1(B0)", "dE2 = E2(v6) − E2(B0)", "P3 = P1(v6) − P1(v1)")]
D = pd.DataFrame(dn); D.to_csv(OUT / "w4_2c_do_nhay.csv", index=False, encoding="utf-8-sig")

fmt = lambda r: f"{r.gia_tri:+.4f}" + ("" if pd.isna(r.lo) else f" [{r.lo:+.4f}; {r.hi:+.4f}]")
say("\n=== Chỉ số (Δ_mới là chính; Δ thô báo song song) ===")
for r in T.itertuples(): say(f"  {r.tap:16s} | {r.chi_so:38s} | {r.mo_hinh:8s} | {fmt(r)}")
say("\n=== Chỉ để đối chiếu, không dùng cho kết luận: Δ khử bằng v6 (bản cũ, điểm 219) ===")
for r in cu.itertuples(): say(f"  {r.chi_so:38s} | {r.mo_hinh:8s} | {fmt(r)}")
say("\n=== Độ nhạy ===")
for r in D.itertuples(): say(f"  {r.tap:30s} | {r.chi_so:24s} | {r.mo_hinh:8s} | {fmt(r)}")
g_ = lambda ten: T[(T.tap == "chính") & (T.delta == "d") & (T.chi_so == ten)].iloc[0]
a, e, p3 = g_("dP1 = P1(v6) − P1(B0)"), g_("dE2 = E2(v6) − E2(B0)"), g_("P3 = P1(v6) − P1(v1)")
dat = (a.hi < 0) and (e.lo > 0)
say("\nQuy tắc (điểm 208, áp cho Δ_mới theo điểm 220): " + ("sai số của v6 chứa phần rao lệch giá mà người bán tự sửa, rõ hơn mô hình không biết gì"
                             + ("; rõ hơn cả v1" if p3.hi < 0 else "; chưa rõ hơn v1 (KTC của P3 không nằm hẳn dưới 0)")
                             if dat else "chưa thấy v6 khác mô hình không biết gì"))
LOG.close()
