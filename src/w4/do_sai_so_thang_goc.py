# Phép đo (decision_log điểm 325; không tính phép thử): chỉ số sai số ngoài R² trên dự đoán ngoài fold đã lưu. Không học mô hình.
# Nhà đất v6, v7 (fold_don_vi_s42); TP. HCM h2p, h7 (fold_don_vi_s42); chung cư c3b (fold_du_an_s42).
# Thang gốc P = exp(y), P̂ = exp(ŷ), triệu đồng/m², không hiệu chỉnh độ lệch (như T10/T11). Bootstrap multinomial theo nhóm, 1.000 lần, seed 42.
# Chạy: python src/w4/do_sai_so_thang_goc.py → results/w4/sai_so_thang_goc.csv, sai_so_theo_nhom_gia.csv, log_sai_so_thang_goc.txt
import sys
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import SEED, ROOT, load_p1, read_oof, cluster_p1

LOG = open(ROOT / "results/w4/log_sai_so_thang_goc.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

def wmedian(v, w):        # chép từ src/w3/t10_thang_goc.py (qua t11_do_bao_cao.py)
    o = np.argsort(v); v = v[o]; w = w[:, o]
    c = np.cumsum(w, axis=1); half = c[:, -1:] / 2
    return v[np.argmax(c >= half, axis=1)]
def wb(cl):
    cl = pd.factorize(cl)[0]; K = cl.max() + 1
    return np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(float), cl

def chi_so(P, Ph):
    e = Ph - P; r = Ph / P - 1
    return dict(MAE=np.abs(e).mean(), MdAE=np.median(np.abs(e)), RMSE=np.sqrt((e ** 2).mean()), MdAPE=100 * np.median(np.abs(r)), MdPE=100 * np.median(r),
                duoi10=100 * (np.abs(r) < 0.10).mean(), duoi20=100 * (np.abs(r) < 0.20).mean())
def chi_so_bs(P, Ph, Wt, cl):
    """1.000 bộ chỉ số có trọng số (theo lô 100 để giữ bộ nhớ)."""
    e = Ph - P; r = Ph / P - 1; ae, ar = np.abs(e), np.abs(r); out = {k: [] for k in ["MAE", "MdAE", "RMSE", "MdAPE", "MdPE", "duoi10", "duoi20"]}
    for s in range(0, 1000, 100):
        w = Wt[s:s + 100][:, cl]; sw = w.sum(1)            # trọng số nhóm → trọng số tin
        out["MAE"].append(w @ ae / sw); out["RMSE"].append(np.sqrt(w @ e ** 2 / sw))
        out["duoi10"].append(100 * (w @ (ar < 0.10)) / sw); out["duoi20"].append(100 * (w @ (ar < 0.20)) / sw)
        out["MdAE"].append(wmedian(ae, w)); out["MdAPE"].append(100 * wmedian(ar, w)); out["MdPE"].append(100 * wmedian(r, w))
    return {k: np.concatenate(v) for k, v in out.items()}

# ---------- dữ liệu ----------
TAP = {}
b = load_p1(); B = b[b.tap == "cv"].reset_index(drop=True)
def oof_p1(tag):
    d = read_oof(f"results/w2/oof_p1/{tag}__fold_don_vi_s42.parquet").set_index("scope_row").loc[B.scope_row]
    assert np.allclose(d.y.values, B.y.values); return d.pred.values
TAP["nhà đất"] = dict(y=B.y.values, cl=cluster_p1(B, "don_vi"), P={"v6": oof_p1("v6"), "v7": oof_p1("w4_2b_D_txt")}, cap=[("v7", "v6")])
G = pd.read_parquet(ROOT / "results/w4/hcm_groups.parquet")[["id", "nhom_don_vi"]].set_index("id")
h = {k: pd.read_parquet(ROOT / f"results/w4/oof_hcm/{k}__fold_don_vi_s42.parquet") for k in ["h2p", "h7"]}
assert (h["h2p"].id.values == h["h7"].id.values).all() and np.allclose(h["h2p"].y, h["h7"].y)
TAP["TP. HCM"] = dict(y=h["h2p"].y.values, cl=G.loc[h["h2p"].id, "nhom_don_vi"].values, P={k: v.pred.values for k, v in h.items()}, cap=[("h7", "h2p")])
S = pd.read_parquet(ROOT / "data/processed/df_scope_cc.parquet"); S = S[S.tap == "cv"].reset_index(drop=True)
c3 = pd.read_parquet(ROOT / "results/w4/oof_cc/c3b__fold_du_an_s42.parquet"); assert (c3.id.values == S.id.values).all()
TAP["chung cư"] = dict(y=c3.y.values, cl=S.nhom_du_an.values, P={"c3": c3.pred.values}, cap=[])

rows, rows_n = [], []
for tap, T in TAP.items():
    P = np.exp(T["y"]); Wt, cl = wb(T["cl"]); bs = {}
    say(f"\n=== {tap}: {len(P):,} tin, {cl.max() + 1:,} nhóm; giá/m² rao trung vị {np.median(P):.1f} triệu ===")
    for k, pr in T["P"].items():
        Ph = np.exp(pr); c = chi_so(P, Ph); bs[k] = chi_so_bs(P, Ph, Wt, cl)
        rows.append(dict(tap=tap, mo_hinh=k, so_voi="", n=len(P), **{m: c[m] for m in c}, **{f"{m}_lo": np.percentile(bs[k][m], 2.5) for m in c},
                         **{f"{m}_hi": np.percentile(bs[k][m], 97.5) for m in c}))
        say(f"  {k}: MAE {c['MAE']:.2f} | MdAE {c['MdAE']:.2f} | RMSE {c['RMSE']:.2f} triệu/m² | MdAPE {c['MdAPE']:.2f}% | MdPE {c['MdPE']:+.2f}% | "
            f"<10% {c['duoi10']:.1f}% | <20% {c['duoi20']:.1f}%")
        # 10 nhóm giá dự đoán
        nhom = pd.qcut(Ph, 10, labels=False); ape = np.abs(Ph / P - 1) * 100; lech = (Ph / P - 1) * 100
        for g in range(10):
            m = nhom == g; w = Wt[:, cl[m]]
            ba = np.concatenate([wmedian(ape[m], w[s:s + 100]) for s in range(0, 1000, 100)])
            bl = np.concatenate([wmedian(lech[m], w[s:s + 100]) for s in range(0, 1000, 100)])
            rows_n.append(dict(tap=tap, mo_hinh=k, nhom=g + 1, n=int(m.sum()), gia_du_doan_min=Ph[m].min(), gia_du_doan_max=Ph[m].max(),
                               MdAPE=np.median(ape[m]), MdAPE_lo=np.percentile(ba, 2.5), MdAPE_hi=np.percentile(ba, 97.5),
                               MdPE=np.median(lech[m]), MdPE_lo=np.percentile(bl, 2.5), MdPE_hi=np.percentile(bl, 97.5)))
    for a, c0 in T["cap"]:
        ca, cb = chi_so(P, np.exp(T["P"][a])), chi_so(P, np.exp(T["P"][c0]))
        d = {m: ca[m] - cb[m] for m in ca}; db = {m: bs[a][m] - bs[c0][m] for m in ca}
        rows.append(dict(tap=tap, mo_hinh=f"{a} − {c0}", so_voi=c0, n=len(P), **d, **{f"{m}_lo": np.percentile(db[m], 2.5) for m in d},
                         **{f"{m}_hi": np.percentile(db[m], 97.5) for m in d}))
        say(f"  {a} − {c0}: " + " | ".join(f"{m} {d[m]:+.3f} [{np.percentile(db[m], 2.5):+.3f}; {np.percentile(db[m], 97.5):+.3f}]" for m in d))
R = pd.DataFrame(rows); R.to_csv(ROOT / "results/w4/sai_so_thang_goc.csv", index=False, encoding="utf-8-sig")
N = pd.DataFrame(rows_n); N.to_csv(ROOT / "results/w4/sai_so_theo_nhom_gia.csv", index=False, encoding="utf-8-sig")
# kiểm: v6 theo 10 nhóm giá dự đoán khớp T11
t11 = pd.read_csv(ROOT / "results/w3/t11_theo_gia_du_doan.csv", encoding="utf-8-sig")
t11 = t11[t11.theo == "du_doan"].reset_index(drop=True) if "theo" in t11 else t11
n6 = N[(N.tap == "nhà đất") & (N.mo_hinh == "v6")].reset_index(drop=True)
say(f"\nKiểm v6 theo 10 nhóm giá dự đoán so với results/w3/t11_theo_gia_du_doan.csv: lệch MdAPE lớn nhất {np.abs(n6.MdAPE.values - t11.MdAPE.values).max():.2e}, "
    f"MdPE {np.abs(n6.MdPE.values - t11.lech_tv.values).max():.2e}, KTC MdPE {np.abs(n6.MdPE_lo.values - t11.lech_lo.values).max():.2e}")
say("\n=== MdPE (%) theo 10 nhóm giá dự đoán (nhóm 1 = rẻ nhất) ===")
for (tap, k), g in N.groupby(["tap", "mo_hinh"], sort=False):
    say(f"  {tap} {k}: " + " ".join(f"{x:+.1f}" for x in g.MdPE) + " | MdAPE: " + " ".join(f"{x:.1f}" for x in g.MdAPE))
LOG.close()
