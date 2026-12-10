# T11b (decision_log điểm 195–200, commit e8c4ffd): tính lại số của Hình 4 (fig_w3_tran_don_vi.png) theo định nghĩa G, G*.
# Phép đo, KHÔNG phải phép thử. Không học mô hình; chỉ phần CV (43.187 tin); OOF s42 đã lưu của v3, v4, v6.
#   r = y − ŷ; r̄_j = trung bình r trong đơn vị j (unit_cv); V = phương sai y (chia N).
#   G = Σ n_j r̄_j² (không trừ r̄ chung); T = Σ (r_i − r̄_j)²; s² = T/(N − J); G* = G − J s².
# Bootstrap: cùng bộ lấy mẫu lại với src/w2/g2_do_re.py (nhóm đơn vị, default_rng(42), 1.000 lần); V giữ phương sai toàn mẫu.
# Chạy từ thư mục gốc: PYTHONIOENCODING=utf-8 C:\Users\ADMIN\miniconda3\python.exe src/w3/t11b_phan_ra.py
import sys
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import load_p1, read_oof, SEED, ROOT

COL, NB = "fold_don_vi_s42", 1000
LOG = open(ROOT / "results/w3/log_t11b.txt", "w", encoding="utf-8")


def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)


b_all = load_p1(with_osm=True)
B = b_all[b_all.tap == "cv"].reset_index(drop=True)
assert len(B) == 43187
y = B.y.values
V = y.var()                                                       # chia N
N_all = len(y)

# bộ lấy mẫu lại: chép g2_do_re.py dòng 58–61
g_code, g_uni = pd.factorize(B.nhom_don_vi); NG = len(g_uni)
rng = np.random.default_rng(SEED)
W = np.stack([np.bincount(rng.integers(0, NG, NG), minlength=NG) for _ in range(NB)]).astype(float)
say(f"Phần CV {N_all:,} tin; V = {V:.6f}; bootstrap {NB} lần, {NG:,} nhóm đơn vị, seed {SEED}")

cu = pd.read_csv(ROOT / "results/w3/hinh_w3_3.csv", encoding="utf-8-sig").set_index("mo_hinh")


def oof(tag):
    d = read_oof(f"results/w2/oof_p1/{tag}__{COL}.parquet").set_index("scope_row").loc[B.scope_row]
    assert np.allclose(d.y.values, y) and d.pred.notna().all(), tag
    return d.pred.values


rows = []
for t in ["v3", "v4", "v6"]:
    r = y - oof(t)
    d = pd.DataFrame({"u": B.unit_cv.values, "g": g_code, "r": r})
    s = d.groupby("u").agg(n=("r", "size"), tong=("r", "sum"), tong_bp=("r", lambda v: float((v ** 2).sum())), g=("g", "first"))
    assert (d.groupby("u").g.nunique() == 1).all()
    n_j, t_j, q_j, g_j = s.n.values.astype(float), s.tong.values, s.tong_bp.values, s.g.values

    def tinh(c):
        N, J = (c * n_j).sum(), c.sum()
        G = (c * t_j ** 2 / n_j).sum()                            # Σ n_j r̄_j²
        T = (c * (q_j - t_j ** 2 / n_j)).sum()                    # Σ (r_i − r̄_j)²
        S = (c * q_j).sum()                                       # Σ r²
        s2 = T / (N - J)
        Gs = G - J * s2
        return dict(N=N, J=J, rbar=(c * t_j).sum() / N, G=G, T=T, S=S, s2=s2, Gs=Gs,
                    G_NV=G / (N * V), Gs_NV=Gs / (N * V), trong_NV=(T + J * s2) / (N * V), G_S=G / S, Gs_S=Gs / S)

    o = tinh(np.ones(len(s)))
    # kiểm: G + T = Σr²; G*/(NV) + (T + J s²)/(NV) = 1 − R²; Σr²/(NV) = 1 − R²
    mot_tru_r2 = ((r ** 2).sum()) / ((y - y.mean()) ** 2).sum()
    assert int(o["N"]) == N_all
    assert np.isclose(o["G"] + o["T"], o["S"], rtol=1e-10), t
    assert np.isclose(o["S"], (r ** 2).sum(), rtol=1e-10), t
    assert np.isclose(o["Gs_NV"] + o["trong_NV"], mot_tru_r2, rtol=1e-10), t
    assert np.isclose(o["S"] / (o["N"] * V), mot_tru_r2, rtol=1e-10), t
    bs = pd.DataFrame([tinh(w[g_j]) for w in W])
    q = lambda c: np.percentile(bs[c], [2.5, 97.5])
    (a_lo, a_hi), (b_lo, b_hi) = q("Gs_NV"), q("Gs_S")
    c_ = cu.loc[t]
    rows.append(dict(mo_hinh=t, N=int(o["N"]), J=int(o["J"]), r_tb=o["rbar"], mot_tru_r2=mot_tru_r2,
                     G_NV=o["G_NV"], Gs_NV=o["Gs_NV"], Gs_NV_lo=a_lo, Gs_NV_hi=a_hi, trong_NV=o["trong_NV"],
                     G_S_pct=o["G_S"] * 100, Gs_S_pct=o["Gs_S"] * 100, Gs_S_lo=b_lo * 100, Gs_S_hi=b_hi * 100,
                     cu_giua_NV=c_.giua_tren_ps, cu_giua_NV_lo=c_.giua_lo_tren_ps, cu_giua_NV_hi=c_.giua_hi_tren_ps,
                     cu_ti_le_pct=c_.ti_le * 100, cu_ti_le_lo=c_.ti_le_lo * 100, cu_ti_le_hi=c_.ti_le_hi * 100,
                     s2=o["s2"], G=o["G"], T=o["T"], tong_r2=o["S"]))

R = pd.DataFrame(rows)
for a, b in [("Gs_NV", "cu_giua_NV"), ("Gs_NV_lo", "cu_giua_NV_lo"), ("Gs_NV_hi", "cu_giua_NV_hi"),
             ("Gs_S_pct", "cu_ti_le_pct"), ("Gs_S_lo", "cu_ti_le_lo"), ("Gs_S_hi", "cu_ti_le_hi")]:
    R["hieu_" + a] = R[a] - R[b]
R.to_csv(ROOT / "results/w3/t11b_phan_ra.csv", index=False, encoding="utf-8-sig")

say("\n=== Số mới (định nghĩa G, G*) ===")
for x in R.itertuples():
    say(f"{x.mo_hinh}: N {x.N:,} | J {x.J:,} | r̄ {x.r_tb:+.6f} | 1 − R² {x.mot_tru_r2:.6f} | G/(NV) {x.G_NV:.6f} | "
        f"G*/(NV) {x.Gs_NV:.6f} [{x.Gs_NV_lo:.6f}; {x.Gs_NV_hi:.6f}] | (T + J s²)/(NV) {x.trong_NV:.6f} | "
        f"G/Σr² {x.G_S_pct:.3f}% | G*/Σr² {x.Gs_S_pct:.3f}% [{x.Gs_S_lo:.3f}; {x.Gs_S_hi:.3f}]")
say("\n=== Đặt cạnh số cũ (hinh_w3_3.csv) ===")
for x in R.itertuples():
    say(f"{x.mo_hinh}: thang 1 − R²: mới {x.Gs_NV:.4f} [{x.Gs_NV_lo:.4f}; {x.Gs_NV_hi:.4f}] | cũ {x.cu_giua_NV:.4f} [{x.cu_giua_NV_lo:.4f}; {x.cu_giua_NV_hi:.4f}] | "
        f"hiệu {x.hieu_Gs_NV:+.6f} [{x.hieu_Gs_NV_lo:+.6f}; {x.hieu_Gs_NV_hi:+.6f}]")
    say(f"     tỉ lệ %: mới {x.Gs_S_pct:.2f} [{x.Gs_S_lo:.2f}; {x.Gs_S_hi:.2f}] | cũ {x.cu_ti_le_pct:.2f} [{x.cu_ti_le_lo:.2f}; {x.cu_ti_le_hi:.2f}] | "
        f"hiệu {x.hieu_Gs_S_pct:+.4f} [{x.hieu_Gs_S_lo:+.4f}; {x.hieu_Gs_S_hi:+.4f}] điểm %")

# luật vẽ lại (điểm 200): lệch ở chữ số báo cáo
lech = []
for x in R.itertuples():
    for a, b in [("Gs_NV", "cu_giua_NV"), ("Gs_NV_lo", "cu_giua_NV_lo"), ("Gs_NV_hi", "cu_giua_NV_hi")]:
        if round(getattr(x, a), 3) != round(getattr(x, b), 3):
            lech.append(f"{x.mo_hinh} {a}: {getattr(x, a):.4f} so với {getattr(x, b):.4f}")
    for a, b in [("Gs_S_pct", "cu_ti_le_pct"), ("Gs_S_lo", "cu_ti_le_lo"), ("Gs_S_hi", "cu_ti_le_hi")]:
        if round(getattr(x, a), 1) != round(getattr(x, b), 1):
            lech.append(f"{x.mo_hinh} {a}: {getattr(x, a):.2f}% so với {getattr(x, b):.2f}%")
say("\nLuật vẽ lại (điểm 200): " + ("VẼ LẠI. Lệch ở chữ số báo cáo: " + "; ".join(lech) if lech else "KHÔNG vẽ lại: mọi số khớp ở chữ số báo cáo."))
LOG.close()
