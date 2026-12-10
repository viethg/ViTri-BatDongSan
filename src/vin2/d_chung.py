# vin2_d: thư viện chung (giao việc docs/giao_viec/20261205_vin2_d.md). Không ghi file nào khi import.
#   - nạp dữ liệu + đặc trưng c3 bằng cách chạy nguyên đoạn đầu src/vin/vin_mo_hinh.py (như vin2_a)
#   - tập đo: (ii) theo thời gian, (i) sửa (fold gộp nhóm tài sản ∪ cùng căn, dựng lại y hệt vin2_a)
#   - chỉ số, bootstrap theo cụm phân khu (không giữ ma trận 1.000 × n), so theo cặp, Holm
import json, sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/vin2"); sys.path.insert(0, "src/w4")
SEED = 42; NJ = 6
OUT = Path("results/vin2")
FOLD_FILE = OUT / "d_fold_ts_sua.parquet"

class Log:
    def __init__(self, ten):
        self.f = open(OUT / ten, "a", encoding="utf-8")
    def __call__(self, *a):
        s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=self.f, flush=True)

def nap(log_file):
    """chạy đoạn đầu vin_mo_hinh.py (tới trước 'KBS = ['), đổi file log; trả về namespace"""
    src = open("src/vin/vin_mo_hinh.py", encoding="utf-8").read()
    doan = src[:src.index("KBS = [")]
    cu = 'LOG = open("results/vin/log_vin_mo_hinh.txt", "a", encoding="utf-8")'
    assert doan.count(cu) == 1
    G = {"__name__": "vin_mo_hinh_doan_dau", "_LOG": log_file}; exec(doan.replace(cu, "LOG = _LOG"), G)
    TT = json.load(open("results/vin/vin_trang_thai.json", encoding="utf-8"))
    assert TT["nen_c3"] == "c0" and not TT["xy_on"] and not TT["te_on"] and TT["bac_cuoi"] == "c3"
    G["COLS"] = list(G["C0"]) + list(G["OSM"])
    G["PARAMS"] = dict(G["PARAMS_V4"], n_jobs=NJ)
    S = G["S"]; cv = G["cv"]
    khoa_id = set(pd.read_csv("data/lockbox/vin_lockbox_ids.csv", usecols=["id"], encoding="utf-8-sig").id)
    assert (S.id.isin(khoa_id).values == ~cv).all()
    pub = S.published_at.values
    tr2 = cv & (pub < np.datetime64("2026-02-01"))
    te0 = cv & (pub >= np.datetime64("2026-02-01")) & (pub < np.datetime64("2026-04-01"))
    pk_hoc = set(S.phan_khu.values[tr2 & (S.ro_pk.values == 1)])
    te2 = te0 & (S.ro_pk.values == 1) & S.phan_khu.isin(pk_hoc).values
    assert te2.sum() == 2318 and tr2.sum() == 12580
    G["tr2"], G["te2"] = tr2, te2
    if FOLD_FILE.exists():
        F = pd.read_parquet(FOLD_FILE); assert (F.id.values == S.id.values[cv]).all()
        S["fold_ts_sua"] = -1; S.loc[S.index[cv], "fold_ts_sua"] = F.fold.values
        S["gop"] = -1; S.loc[S.index[cv], "gop"] = F.gop.values
    G["ngay"] = ((S.published_at - pd.Timestamp("2025-01-01")).dt.total_seconds() / 86400).values
    return G

def tach(G, ten):
    """→ list (chỉ số tin học, chỉ số tin kiểm tra) theo vị trí trong S"""
    S, cv = G["S"], G["cv"]
    if ten == "ii": return [(np.flatnonzero(G["tr2"]), np.flatnonzero(G["te2"]))]
    if ten == "i_sua":
        f = S.fold_ts_sua.values
        return [(np.flatnonzero(cv & (f != k)), np.flatnonzero(cv & (f == k))) for k in range(5)]
    raise ValueError(ten)

# ---------- chỉ số ----------
def _wmed(a_sorted, w_sorted):
    c = np.cumsum(w_sorted); return a_sorted[min(int((c < 0.5 * c[-1]).sum()), len(a_sorted) - 1)]

def ban_bootstrap(cum, B=1000):
    """sinh dần trọng số tin cho từng lần bootstrap theo cụm (giống cách vin2_a: multinomial K cụm, seed 42)"""
    c = pd.factorize(cum)[0]; K = c.max() + 1
    rng = np.random.default_rng(SEED)
    for _ in range(B):
        yield rng.multinomial(K, np.ones(K) / K).astype(float)[c]

def chi_so(yy, pp, cum, B=1000):
    e = np.exp(pp - yy) - 1; a = np.abs(e); o = np.argsort(a); ao = a[o]
    md = np.array([_wmed(ao, w[o]) for w in ban_bootstrap(cum, B)]) * 100
    return dict(n=len(yy), so_phan_khu=len(set(cum)), MdAPE=np.median(a) * 100, MdAPE_lo=np.percentile(md, 2.5), MdAPE_hi=np.percentile(md, 97.5),
                MdPE=np.median(e) * 100, PPE5=(a < 0.05).mean() * 100, PPE10=(a < 0.10).mean() * 100, PPE20=(a < 0.20).mean() * 100,
                MAPE=a.mean() * 100, R2_log=1 - ((yy - pp) ** 2).sum() / ((yy - yy.mean()) ** 2).sum())

def so_cap(yy, pa, pb, cum, B=1000):
    """Δ MdAPE (a − b), điểm %; KTC 95% bootstrap theo cặp (cùng trọng số cho hai mô hình); p hai phía từ phân phối bootstrap"""
    aa = np.abs(np.exp(pa - yy) - 1); ab = np.abs(np.exp(pb - yy) - 1); oa, ob = np.argsort(aa), np.argsort(ab)
    d = np.array([_wmed(aa[oa], w[oa]) - _wmed(ab[ob], w[ob]) for w in ban_bootstrap(cum, B)]) * 100
    dd = (np.median(aa) - np.median(ab)) * 100
    p = min(1.0, 2 * min((d >= 0).mean(), (d <= 0).mean()))
    return dict(dMdAPE=dd, d_lo=np.percentile(d, 2.5), d_hi=np.percentile(d, 97.5), p=p)

def holm(ps):
    ps = np.asarray(ps, float); m = len(ps); o = np.argsort(ps); adj = np.empty(m); run = 0
    for r, i in enumerate(o):
        run = max(run, (m - r) * ps[i]); adj[i] = min(1.0, run)
    return adj

def fmt(r):
    return (f"n {r['n']:6,} ({r['so_phan_khu']} pk) | MdAPE {r['MdAPE']:.2f}% [{r['MdAPE_lo']:.2f}; {r['MdAPE_hi']:.2f}] | MdPE {r['MdPE']:+.2f}% | "
            f"PPE5 {r['PPE5']:.1f}% | PPE10 {r['PPE10']:.1f}% | PPE20 {r['PPE20']:.1f}% | MAPE {r['MAPE']:.2f}%")
