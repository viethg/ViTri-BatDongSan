"""geo_f F2 — tổng hợp: ΔR², Δ MdAPE [KTC 95%] bootstrap 1.000 lần theo nhóm của kịch bản (S1: nhóm đơn vị; S2: phường), seed 42,
so theo cặp trên cùng bộ trọng số; trên toàn bộ tin và tin khớp bảng giá. p = 2·Φ(−|Δ|/sd bootstrap) (như a_lib); Holm cho phép 2 ở S2
trên các thành phố có bảng (họ ΔR², họ ΔMdAPE, mỗi họ = số thành phố).
Phép: 1 = L0nn − L0 (HCM, HN); 2 = K1nn − K1 (phép chính); 3 = L0nn − K1 (đối đầu, chỉ mô tả).
Chạy: python src/geo/f2_tong_hop.py [_duoi] [--thu]
Ra:  results/geo/f2_bang.csv (bước chính) | f2_bang_s43.csv, f2_bang_s44.csv (đuôi)
"""
import sys, os
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from scipy.stats import norm
import d_lib as D


def holm(p):
    """Chép từ src/geo/a_lib.py (không import để khỏi chạm thư mục của luồng a)."""
    p = np.asarray(p, float); m = len(p); o = np.argsort(p); adj = np.empty(m); cur = 0.0
    for i, j in enumerate(o):
        cur = max(cur, min(1.0, (m - i) * p[j])); adj[j] = cur
    return adj

THU = "--thu" in sys.argv
DUOI = "_duoi" in sys.argv
OO = "results/geo/f_thu/f_oof/" if THU else "results/geo/f_oof/"
RA = "results/geo/f_thu/" if THU else "results/geo/"
PHEP = {1: ("L0nn", "L0", "L0 + giá NN − L0"), 2: ("K1nn", "K1", "K1 + giá NN − K1"), 3: ("L0nn", "K1", "L0 + giá NN so với K1")}
TEN_TP = {"dn": "Đà Nẵng", "hcm": "TP. HCM", "hn": "Hà Nội"}


def doc(tp, m, kb):
    f = OO + f"{tp}_{m}__{kb}.parquet"
    return pd.read_parquet(f) if os.path.exists(f) else None


def mot_phep(khung, nen, moi, kb, mask):
    y = khung.y.values[mask]; pn = nen.pred.values[mask]; pm = moi.pred.values[mask]
    ok = np.isfinite(pn) & np.isfinite(pm)
    y, pn, pm = y[ok], pn[ok], pm[ok]
    grp = (khung.phuong if kb == "S2" else khung.nhom).values[mask][ok]
    cl, W = D.trong_so(grp)
    rn, rm = D.r2_boot(y, pn, cl, W), D.r2_boot(y, pm, cl, W)
    an, am = np.abs(np.exp(pn - y) - 1) * 100, np.abs(np.exp(pm - y) - 1) * 100
    mn, mmo = D.tv_boot(an, cl, W), D.tv_boot(am, cl, W)
    c0n, c0m = D.chi_so(y, pn), D.chi_so(y, pm)
    dr, dm = rm - rn, mmo - mn
    d_r2 = c0m["R2"] - c0n["R2"]; d_md = c0m["MdAPE"] - c0n["MdAPE"]
    p = lambda d, bs: float(2 * norm.sf(abs(d) / bs.std(ddof=1))) if bs.std(ddof=1) > 0 else 1.0
    return dict(n_tin=int(len(y)), n_nhom=int(W.shape[1]), R2_nen=c0n["R2"], R2_moi=c0m["R2"], dR2=d_r2,
                dR2_lo=np.percentile(dr, 2.5), dR2_hi=np.percentile(dr, 97.5), p_R2=p(d_r2, dr),
                MdAPE_nen=c0n["MdAPE"], MdAPE_moi=c0m["MdAPE"], dMdAPE=d_md,
                dMdAPE_lo=np.percentile(dm, 2.5), dMdAPE_hi=np.percentile(dm, 97.5), p_MdAPE=p(d_md, dm))


def bang(kbs, phep_theo_kb):
    rows = []
    for tp in ["dn", "hcm", "hn"]:
        fk = OO + f"{tp}_khung.parquet"
        if not os.path.exists(fk):
            continue
        khung = pd.read_parquet(fk)
        for kb in kbs:
            for ph in phep_theo_kb(tp, kb):
                a, b_, ten = PHEP[ph]
                moi, nen = doc(tp, a, kb), doc(tp, b_, kb)
                if moi is None or nen is None:
                    print(f"thiếu OOF {tp} {kb} phép {ph}"); continue
                assert (moi.id.values == khung.id.values).all() and (nen.id.values == khung.id.values).all()
                for tap, mask in [("toan_bo", np.ones(len(khung), bool)), ("tin_khop", khung.ln_gia_nn.notna().values)]:
                    r = mot_phep(khung, nen, moi, kb, mask)
                    rows.append(dict(thanh_pho=tp, kich_ban=kb, phep=ph, so_sanh=ten, tap_tin=tap, **r))
    return pd.DataFrame(rows)


def in_gon(T):
    for r in T.itertuples():
        print(f"{TEN_TP[r.thanh_pho]:8s} {r.kich_ban:7s} phép {r.phep} {r.tap_tin:8s} n={r.n_tin:>7,} nhóm={r.n_nhom:>5}: "
              f"R² {r.R2_nen:.4f}→{r.R2_moi:.4f} Δ {r.dR2:+.4f} [{r.dR2_lo:+.4f}; {r.dR2_hi:+.4f}] | "
              f"MdAPE {r.MdAPE_nen:.2f}→{r.MdAPE_moi:.2f} Δ {r.dMdAPE:+.2f} [{r.dMdAPE_lo:+.2f}; {r.dMdAPE_hi:+.2f}]"
              + (f" | Holm R² {r.p_R2_holm:.3g} MdAPE {r.p_MdAPE_holm:.3g}" if "p_R2_holm" in T.columns and pd.notna(r.p_R2_holm) else ""))


def ghi(T, f):
    T.to_csv(f + ".tmp", index=False, encoding="utf-8-sig"); os.replace(f + ".tmp", f)


if __name__ == "__main__":
    if not DUOI:
        T = bang(["S1", "S2"], lambda tp, kb: [2, 3] if tp == "dn" else [1, 2, 3])
        # Holm: phép 2, S2, toàn bộ tin, qua các thành phố có mặt
        T["p_R2_holm"] = np.nan; T["p_MdAPE_holm"] = np.nan
        h = (T.phep == 2) & (T.kich_ban == "S2") & (T.tap_tin == "toan_bo")
        for m in ["R2", "MdAPE"]:
            T.loc[h, f"p_{m}_holm"] = holm(T.loc[h, f"p_{m}"].values)
        T["ho_holm"] = np.where(h, f"phép 2, S2, toàn bộ tin, {int(h.sum())} thành phố", "")
        ghi(T, RA + "f2_bang.csv"); in_gon(T)
    else:
        for s in (43, 44):
            T = bang([f"S1_s{s}"], lambda tp, kb: [2])
            if len(T):
                ghi(T, RA + f"f2_bang_s{s}.csv"); in_gon(T)
