# Phép đo (decision_log điểm 380; không tính phép thử): chỉ số sai số thang gốc của v8 từ OOF s42 đã lưu. Không học mô hình.
# Hàm chỉ số lấy NGUYÊN VĂN từ src/w4/do_sai_so_thang_goc.py (ast). v7 tính lại phải khớp results/w4/sai_so_thang_goc.csv và sai_so_theo_nhom_gia.csv.
# Thang gốc P = exp(y), triệu đồng/m², không hiệu chỉnh độ lệch. Bootstrap multinomial theo nhóm đơn vị, 1.000 lần, seed 42.
# Chạy: python src/w4/w6_sai_so_v8.py → results/w4/sai_so_v8.csv, sai_so_v8_nhom_gia.csv, log_sai_so_v8.txt
import sys, ast
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import SEED, ROOT, load_p1, read_oof, cluster_p1

LOG = open(ROOT / "results/w4/log_sai_so_v8.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

src = (ROOT / "src/w4/do_sai_so_thang_goc.py").read_text(encoding="utf-8"); g = {"np": np, "pd": pd, "SEED": SEED}
for n in ast.parse(src).body:
    if isinstance(n, ast.FunctionDef) and n.name in ("wmedian", "wb", "chi_so", "chi_so_bs"):
        exec(compile(ast.Module(body=[n], type_ignores=[]), "do_sai_so_thang_goc", "exec"), g)
wmedian, wb, chi_so, chi_so_bs = g["wmedian"], g["wb"], g["chi_so"], g["chi_so_bs"]

b = load_p1(); B = b[b.tap == "cv"].reset_index(drop=True)
def oof_p1(tag):
    d = read_oof(f"results/w2/oof_p1/{tag}__fold_don_vi_s42.parquet").set_index("scope_row").loc[B.scope_row]
    assert np.allclose(d.y.values, B.y.values); return d.pred.values
y = B.y.values; P = np.exp(y); Wt, cl = wb(cluster_p1(B, "don_vi"))
PR = {"v7": oof_p1("w4_2b_D_txt"), "v8": oof_p1("w6_7e")}
say(f"Nhà đất phần CV: {len(P):,} tin, {cl.max() + 1:,} nhóm đơn vị; giá/m² rao trung vị {np.median(P):.1f} triệu")
rows, rows_n, bs = [], [], {}
for k, pr in PR.items():
    Ph = np.exp(pr); c = chi_so(P, Ph); bs[k] = chi_so_bs(P, Ph, Wt, cl)
    rows.append(dict(tap="nhà đất", mo_hinh=k, so_voi="", n=len(P), **c, **{f"{m}_lo": np.percentile(bs[k][m], 2.5) for m in c},
                     **{f"{m}_hi": np.percentile(bs[k][m], 97.5) for m in c}))
    say(f"  {k}: MAE {c['MAE']:.2f} | MdAE {c['MdAE']:.2f} | RMSE {c['RMSE']:.2f} triệu/m² | MdAPE {c['MdAPE']:.2f}% | MdPE {c['MdPE']:+.2f}% | "
        f"<10% {c['duoi10']:.1f}% | <20% {c['duoi20']:.1f}%")
    nhom = pd.qcut(Ph, 10, labels=False); ape = np.abs(Ph / P - 1) * 100; lech = (Ph / P - 1) * 100
    for q in range(10):
        m = nhom == q; w = Wt[:, cl[m]]
        ba = np.concatenate([wmedian(ape[m], w[s:s + 100]) for s in range(0, 1000, 100)])
        bl = np.concatenate([wmedian(lech[m], w[s:s + 100]) for s in range(0, 1000, 100)])
        rows_n.append(dict(tap="nhà đất", mo_hinh=k, nhom=q + 1, n=int(m.sum()), gia_du_doan_min=Ph[m].min(), gia_du_doan_max=Ph[m].max(),
                           MdAPE=np.median(ape[m]), MdAPE_lo=np.percentile(ba, 2.5), MdAPE_hi=np.percentile(ba, 97.5),
                           MdPE=np.median(lech[m]), MdPE_lo=np.percentile(bl, 2.5), MdPE_hi=np.percentile(bl, 97.5)))
ca, cb = chi_so(P, np.exp(PR["v8"])), chi_so(P, np.exp(PR["v7"]))
d = {m: ca[m] - cb[m] for m in ca}; db = {m: bs["v8"][m] - bs["v7"][m] for m in ca}
rows.append(dict(tap="nhà đất", mo_hinh="v8 − v7", so_voi="v7", n=len(P), **d, **{f"{m}_lo": np.percentile(db[m], 2.5) for m in d},
                 **{f"{m}_hi": np.percentile(db[m], 97.5) for m in d}))
say("  v8 − v7: " + " | ".join(f"{m} {d[m]:+.3f} [{np.percentile(db[m], 2.5):+.3f}; {np.percentile(db[m], 97.5):+.3f}]" for m in d))
R = pd.DataFrame(rows); N = pd.DataFrame(rows_n)
# kiểm: v7 khớp số AC13 (results/w4)
r4 = pd.read_csv(ROOT / "results/w4/sai_so_thang_goc.csv", encoding="utf-8-sig"); n4 = pd.read_csv(ROOT / "results/w4/sai_so_theo_nhom_gia.csv", encoding="utf-8-sig")
a = R[R.mo_hinh == "v7"].drop(columns=["so_voi"]).reset_index(drop=True); a4 = r4[(r4.tap == "nhà đất") & (r4.mo_hinh == "v7")][a.columns].reset_index(drop=True)
c_n = [c for c in N.columns if c not in ("tap", "mo_hinh")]
b_ = N[N.mo_hinh == "v7"][c_n].reset_index(drop=True); b4 = n4[(n4.tap == "nhà đất") & (n4.mo_hinh == "v7")][c_n].reset_index(drop=True)
l1 = np.abs(a.select_dtypes("number").values - a4.select_dtypes("number").values).max(); l2 = np.abs(b_.values - b4.values).max()
say(f"\nKiểm v7 so với AC13 (results/w4): lệch lớn nhất bảng chỉ số {l1:.2e}; theo 10 nhóm giá {l2:.2e}")
assert l1 <= 1e-9 and l2 <= 1e-9, "v7 không khớp AC13: dừng"
R.to_csv(ROOT / "results/w4/sai_so_v8.csv", index=False, encoding="utf-8-sig"); N.to_csv(ROOT / "results/w4/sai_so_v8_nhom_gia.csv", index=False, encoding="utf-8-sig")
say("\n=== MdPE (%) và MdAPE (%) theo 10 nhóm giá dự đoán (nhóm 1 = rẻ nhất) ===")
for k, gk in N.groupby("mo_hinh", sort=False):
    say(f"  {k}: MdPE " + " ".join(f"{x:+.1f}" for x in gk.MdPE) + " | MdAPE " + " ".join(f"{x:.1f}" for x in gk.MdAPE))
LOG.close()
