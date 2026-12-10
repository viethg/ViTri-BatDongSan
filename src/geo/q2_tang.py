# geo_q Q2: khai phá 45 ý theo 3 tầng (điểm 473–474). Chỉ phần phát triển (KHÔNG nạp tập kiểm tra cuối mới).
# Tầng 1 (fold seed 42): mỗi ý = (B, E+) + ý − (B, E+); qua nếu Δ MdAPE ≤ −0,05 điểm % và ΔR² > 0. Kèm 5 ý giả.
# Tầng 2 (fold seed 43): mỗi nhóm gộp ý qua tầng 1 thành khối; KTC bootstrap 1.000 lần theo đơn vị; Holm; đạt → E++.
# Seed 44: E++ − E+ (chỉ mô tả). Thứ tự G → D → E → F → A → B → C; tầng 2 của nhóm chạy ngay sau tầng 1 của nhóm đó.
# Hạn 09:00 07/12: nhóm chưa xong tầng 2 → "chưa kịp", loại khỏi E++.
# Nhóm F (giá lân cận): chỉ giá tin thuộc phần học của fold và thuộc đơn vị khác; hàng huấn luyện tính lồng (bỏ chính tin và tin cùng đơn vị);
#   F5 dùng phần dư ngoài fold lồng (GroupKFold 5 bên trong phần học).
# Chạy: python src/geo/q2_tang.py → results/geo/q_tang1.csv, q_tang2.csv, q_khai_pha.csv, q_epp.json; trạng thái từng ý: results/geo/q_t1/, q_t2/
import sys, os, json, time, datetime as dt, traceback
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/kaggle")
import numpy as np, pandas as pd, psutil
from scipy.spatial import cKDTree
from sklearn.model_selection import GroupKFold
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
from q_lib import GOC_DL, Log, SEED, ram_cho
import q_mo_hinh as M
from q_f import NguCanh, f_dac_trung as _fdt

HAN = dt.datetime(2026, 12, 7, 9, 0)
log = Log("results/geo/q2_tang_log.txt")
T1, T2 = "results/geo/q_t1/", "results/geo/q_t2/"
os.makedirs(T1, exist_ok=True); os.makedirs(T2, exist_ok=True)
t0 = time.time()
log(f"\n===== q2 tầng {time.strftime('%Y-%m-%d %H:%M:%S')} =====")

Y_DS = {"A": ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"], "B": ["B1", "B2", "B3", "B4", "B5", "B6"], "C": ["C1", "C2", "C3", "C4", "C5"],
        "D": ["D1", "D2", "D3", "D4", "D5", "D6"], "E": ["E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8"],
        "F": ["F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8"], "G": ["G1", "G2", "G3", "G4"]}
THU_TU = ["G", "D", "E", "F", "A", "B", "C"]
GIA = {"G": ["R1", "R2", "G2x"], "F": ["F3x"], "A": ["A1x"]}       # ý giả chạy sau nhóm tương ứng
assert sum(len(v) for v in Y_DS.values()) == 45

b = M.nap()
X, y = M.khung(b)
n = len(b)
O = M.nap_dt(b, "q1_osm_E.parquet"); V = M.nap_dt(b, "q1_vimo_E.parquet")
OSMC = [c for c in O.columns if c != "listing_id"]
EP = ["vung"] + M.gan(X, O, "E", OSMC) + M.gan(X, V, "E", M.VIMO)
BASE = M.BASE["B"] + EP
XY = b[["X", "Y"]].values
UC = pd.factorize(b.unit)[0]
DAT = (b["Property Type"] == "Đất").values
CTX = NguCanh(XY, UC, DAT)
f_dac_trung = lambda A, B, yB, can, resB=None: _fdt(CTX, A, B, yB, can, resB)
log(f"Phần phát triển {n:,} tin, {b.unit.nunique():,} đơn vị; cột E+ (họ B) {len(BASE)}")
CHIA = {}


def chia(seed):
    if seed not in CHIA:
        CHIA[seed] = M.chia(b, y, seed)
    return CHIA[seed]


# ---------------- nhóm F: tính trong fold ----------------
def du_long(tr, etr, cols_ep, seed):
    """Phần dư ngoài fold lồng của mô hình (B, E+) trên phần học tr (GroupKFold 5 bên trong, mức giá phường dùng etr đã lồng)."""
    r = np.full(len(tr), np.nan)
    for a, c in GroupKFold(5, shuffle=True, random_state=seed).split(tr, groups=UC[tr]):
        Xa = X.iloc[tr[a]][cols_ep].assign(te_phuong=etr[a]); Xc = X.iloc[tr[c]][cols_ep].assign(te_phuong=etr[c])
        r[c] = y[tr[c]] - M.fit_pred(Xa, y[tr[a]], Xc)
    return r


def lam_F(can, seed, xao=None):
    """Hàm them(k, tr, te) cho M.oof: cột F của ý trong `can`; xao: danh sách cột cần xáo giữa các tin (seed 42)."""
    FOLDS, TE = chia(seed)
    def them(k, tr, te):
        resB = du_long(tr, TE[k][0], BASE, seed) if "F5" in can else None
        a = f_dac_trung(tr, tr, y[tr], can, resB)
        c = f_dac_trung(te, tr, y[tr], can, resB)
        if xao:
            rng = np.random.default_rng(SEED + k)
            for col in xao:
                a[col] = a[col].values[rng.permutation(len(a))]; c[col] = c[col].values[rng.permutation(len(c))]
        return a, c
    return them


# ---------------- đặc trưng tĩnh ----------------
TINH = {}


def nap_nhom(nh):
    """Trả (dict mã ý → danh sách cột, trạng thái). Chờ file đặc trưng của nhóm nếu chưa có."""
    if nh == "F":
        return {m: None for m in Y_DS["F"]}, {}
    f, fj = f"{GOC_DL}q2_{nh}.parquet", f"results/geo/q2_dt_{nh}.json"
    while not os.path.exists(fj):
        if dt.datetime.now() >= HAN:
            return None, {"trang_thai": "chua_kip"}
        log(f"  chờ đặc trưng nhóm {nh} ({time.strftime('%H:%M')})"); time.sleep(120)
    st = json.load(open(fj, encoding="utf-8"))
    if st.get("trang_thai") != "xong":
        return None, st
    F = M.nap_dt(b, f"q2_{nh}.parquet")
    out = {}
    for m in Y_DS[nh]:
        cs = [c for c in F.columns if c.startswith(m + "__")]
        for c in cs:
            X[c] = pd.Categorical(F[c].astype(str)) if not pd.api.types.is_numeric_dtype(F[c]) else F[c].values
        out[m] = cs
    return out, st


def qua_nang(st, m):
    q = " ".join(st.get("qua_nang", []))
    nh = m[0]
    return (f"{nh} (" in q) or (f"{m}," in q) or (f"{m} (" in q)


# ---------------- tầng 1 ----------------
def chay_y(ma, cols, them=None, seed=42):
    f = f"{T1}{ma}.json"
    if os.path.exists(f):
        return json.load(open(f, encoding="utf-8"))
    ram_cho(log)
    FOLDS, TE = chia(seed)
    ts = time.time()
    p = M.oof(X, y, BASE + cols, FOLDS, TE, them)
    np.save(f"{T1}{ma}_oof.npy", p)
    cs = M.chi_so(y, p)
    r = {"ma": ma, "trang_thai": "xong", "n_cot": (len(cols) if cols else 0), **cs, "giay": round(time.time() - ts)}
    json.dump(r, open(f, "w", encoding="utf-8"), ensure_ascii=False)
    return r


def goc(seed):
    f = f"{T1 if seed == 42 else T2}goc_s{seed}.npy"
    if os.path.exists(f):
        return np.load(f)
    FOLDS, TE = chia(seed)
    p = M.oof(X, y, BASE, FOLDS, TE)
    np.save(f, p)
    return p


P0 = goc(42); C0 = M.chi_so(y, P0)
log(f"Gốc (B, E+) seed 42: MdAPE {C0['MdAPE']:.3f}, R² {C0['R2']:.4f} ({time.time() - t0:.0f} s)")
X["R1__ngau_nhien"] = np.random.default_rng(42).normal(size=n)
X["R2__ngau_nhien"] = np.random.default_rng(43).normal(size=n)
T1ROWS, NHOM_COT, T2ROWS, CHUA_KIP_T1 = [], {}, {}, []


def ghi_t1():
    t = pd.DataFrame(T1ROWS)
    if "MdAPE" in t:
        t["dMdAPE"] = t.MdAPE - C0["MdAPE"]; t["dR2"] = t.R2 - C0["R2"]
        t["qua"] = (t.dMdAPE <= -0.05) & (t.dR2 > 0) & (t.trang_thai == "xong")
    t.to_csv("results/geo/q_tang1.csv", index=False, encoding="utf-8-sig")
    return t


def tang2(nh, cols):
    f = f"{T2}{nh}.json"
    if os.path.exists(f):
        return json.load(open(f, encoding="utf-8"))
    if dt.datetime.now() >= HAN:
        return {"nhom": nh, "trang_thai": "chua_kip"}
    ts = time.time()
    p0 = goc(43)
    st_c = [c for c in cols if not c.startswith("F")]
    fc = sorted({c.split("__")[0] for c in cols if c.startswith("F")})
    FOLDS, TE = chia(43)
    p = M.oof(X, y, BASE + st_c, FOLDS, TE, lam_F(set(fc), 43) if fc else None)
    np.save(f"{T2}{nh}_oof.npy", p)
    bt = M.Boot(b.unit.values, y)
    h = M.hieu(y, p, p0, bt, f"(B,E+ +{nh}) − (B,E+)")
    np.save(f"{T2}{nh}_boot.npy", h.pop("_dd"))
    r = {"nhom": nh, "trang_thai": "xong", "y": fc + sorted({c.split("__")[0] for c in st_c}), "cot": cols, **h,
         "giay": round(time.time() - ts), "luc": time.strftime("%Y-%m-%d %H:%M:%S")}
    if dt.datetime.now() > HAN:
        r["trang_thai"] = "chua_kip"; r["ghi_chu"] = "xong sau 09:00"
    json.dump(r, open(f, "w", encoding="utf-8"), ensure_ascii=False, default=float)
    return r


for nh in THU_TU:
    if dt.datetime.now() >= HAN:
        log(f"Nhóm {nh}: quá hạn 09:00 trước tầng 1 → chưa kịp"); CHUA_KIP_T1.append(nh)
        for m in Y_DS[nh]:
            T1ROWS.append({"ma": m, "nhom": nh, "trang_thai": "chua_kip"})
        continue
    ts = time.time()
    cols_y, st = nap_nhom(nh)
    if cols_y is None:
        tt = st.get("trang_thai", "loi")
        log(f"Nhóm {nh}: đặc trưng {tt} → mọi ý ghi '{tt}'")
        if tt == "chua_kip":
            CHUA_KIP_T1.append(nh)
        for m in Y_DS[nh]:
            T1ROWS.append({"ma": m, "nhom": nh, "trang_thai": tt})
        ghi_t1(); continue
    qua = []
    for m in Y_DS[nh]:
        if dt.datetime.now() >= HAN:
            T1ROWS.append({"ma": m, "nhom": nh, "trang_thai": "chua_kip"}); continue
        try:
            if nh != "F" and qua_nang(st, m):
                T1ROWS.append({"ma": m, "nhom": nh, "trang_thai": "qua_nang"}); continue
            if nh != "F" and len(cols_y[m]) == 0:
                T1ROWS.append({"ma": m, "nhom": nh, "trang_thai": "loi", "ghi_chu": "không có cột"}); continue
            r = chay_y(m, [] if nh == "F" else cols_y[m], lam_F({m}, 42) if nh == "F" else None)
            T1ROWS.append({**r, "nhom": nh})
            d_ = r["MdAPE"] - C0["MdAPE"]; d2 = r["R2"] - C0["R2"]
            log(f"  tầng 1 {m}: Δ MdAPE {d_:+.3f}, ΔR² {d2:+.4f} {'QUA' if (d_ <= -0.05 and d2 > 0) else ''} ({r['giay']} s)")
            if d_ <= -0.05 and d2 > 0:
                qua.append(m)
        except Exception:
            tb = traceback.format_exc(); log(f"LỖI ý {m}:\n{tb[-2000:]}")
            T1ROWS.append({"ma": m, "nhom": nh, "trang_thai": "loi", "ghi_chu": tb[-300:]})
    # ý giả của nhóm
    for g in GIA.get(nh, []):
        try:
            if g in ("R1", "R2"):
                r = chay_y(g, [f"{g}__ngau_nhien"])
            elif g == "G2x":
                X["G2x__xao"] = X["G2__n_poi_100m"].values[np.random.default_rng(42).permutation(n)]
                r = chay_y(g, ["G2x__xao"])
            elif g == "A1x":
                if "A1__di_khong_hem_m" not in X:
                    T1ROWS.append({"ma": g, "nhom": "giả", "trang_thai": "loi", "ghi_chu": "A1 không có"}); continue
                X["A1x__xao"] = X["A1__di_khong_hem_m"].values[np.random.default_rng(42).permutation(n)]
                r = chay_y(g, ["A1x__xao"])
            elif g == "F3x":
                r = chay_y(g, [], lam_F({"F3x"}, 42, xao=["F3__trung_vi_300m", "F3__so_tin_300m"]))
            T1ROWS.append({**r, "nhom": "giả"})
            log(f"  ý giả {g}: Δ MdAPE {r['MdAPE'] - C0['MdAPE']:+.3f}, ΔR² {r['R2'] - C0['R2']:+.4f}")
        except Exception:
            tb = traceback.format_exc(); log(f"LỖI ý giả {g}:\n{tb[-2000:]}")
            T1ROWS.append({"ma": g, "nhom": "giả", "trang_thai": "loi"})
    ghi_t1()
    log(f"Nhóm {nh}: tầng 1 qua {qua} ({time.time() - ts:.0f} s; tổng {time.time() - t0:.0f} s)")
    if qua:
        cols = []
        for m in qua:
            cols += (cols_y[m] if nh != "F" else [f"{m}__"])
        if nh == "F":
            cols = [f"{m}__" for m in qua]
        try:
            r = tang2(nh, cols)
            T2ROWS[nh] = r
            log(f"  tầng 2 {nh} (seed 43): {r.get('trang_thai')} Δ MdAPE {r.get('dMdAPE', np.nan):+.3f} [{r.get('dMdAPE_lo', np.nan):+.3f}; "
                f"{r.get('dMdAPE_hi', np.nan):+.3f}], ΔR² {r.get('dR2', np.nan):+.4f} [{r.get('dR2_lo', np.nan):+.4f}; {r.get('dR2_hi', np.nan):+.4f}]")
        except Exception:
            tb = traceback.format_exc(); log(f"LỖI tầng 2 {nh}:\n{tb[-2000:]}")
            T2ROWS[nh] = {"nhom": nh, "trang_thai": "loi"}
    else:
        T2ROWS[nh] = {"nhom": nh, "trang_thai": "khong_co_y_qua"}

t1 = ghi_t1()
gia = t1[t1.nhom == "giả"]
log(f"Tầng 1: {int(t1[t1.nhom != 'giả'].qua.sum())}/45 ý qua; ý giả qua {int(gia.qua.sum())}/{len(gia)}; "
    f"Δ MdAPE nhỏ nhất của ý giả {gia.dMdAPE.min():+.3f}")

# ---------------- Holm ----------------
xet = [k for k, r in T2ROWS.items() if r.get("trang_thai") in ("xong", "chua_kip")]
m_holm = len(xet) + len(CHUA_KIP_T1)
log(f"Holm: m = {m_holm} (nhóm có ý qua tầng 1: {xet}; nhóm chưa kịp tầng 1 tính thêm cho thận trọng: {CHUA_KIP_T1})")
rows = []
for k in THU_TU:
    r = T2ROWS.get(k, {"nhom": k, "trang_thai": "chua_kip" if k in CHUA_KIP_T1 else "khong_co_y_qua"})
    rows.append({kk: vv for kk, vv in r.items() if kk not in ("cot",)})
T2D = pd.DataFrame(rows)
T2D["p_nhom"] = np.nan; T2D["muc_holm"] = np.nan; T2D["dat"] = False
ok = T2D.trang_thai.eq("xong")
if ok.any():
    T2D.loc[ok, "p_nhom"] = T2D.loc[ok, ["p_MdAPE", "p_R2"]].max(1)       # thận trọng: cả KTC ΔMdAPE và ΔR² cùng phải không chứa 0
    o = T2D[ok].sort_values("p_nhom").index
    dung = False
    for i, ix in enumerate(o):
        a = 0.05 / (m_holm - i)
        T2D.loc[ix, "muc_holm"] = a
        if not dung and T2D.loc[ix, "p_nhom"] <= a and T2D.loc[ix, "dMdAPE"] < 0 and T2D.loc[ix, "dR2"] > 0:
            T2D.loc[ix, "dat"] = True
        else:
            dung = True
    for ix in o:
        dd = np.load(f"results/geo/q_t2/{T2D.loc[ix, 'nhom']}_boot.npy"); a = T2D.loc[ix, "muc_holm"]
        T2D.loc[ix, "dMdAPE_lo_holm"] = np.percentile(dd[:, 1], 100 * a / 2); T2D.loc[ix, "dMdAPE_hi_holm"] = np.percentile(dd[:, 1], 100 * (1 - a / 2))
        T2D.loc[ix, "dR2_lo_holm"] = np.percentile(dd[:, 0], 100 * a / 2); T2D.loc[ix, "dR2_hi_holm"] = np.percentile(dd[:, 0], 100 * (1 - a / 2))
T2D.to_csv("results/geo/q_tang2.csv", index=False, encoding="utf-8-sig")
log("Tầng 2:\n" + T2D.drop(columns=[c for c in T2D.columns if c in ("y",)]).round(4).to_string(index=False))
dat = T2D[T2D.dat].nhom.tolist()
cot_epp = [c for k in dat for c in T2ROWS[k]["cot"]]
EPP = {"nhom_dat": dat, "cot": cot_epp, "m_holm": m_holm, "luc": time.strftime("%Y-%m-%d %H:%M:%S"),
       "chua_kip": [k for k in THU_TU if (k in CHUA_KIP_T1) or T2ROWS.get(k, {}).get("trang_thai") == "chua_kip"]}
log(f"E++ = E+ + nhóm {dat}")

# ---------------- seed 44 (mô tả) ----------------
if dat:
    try:
        p0 = goc(44)
        st_c = [c for c in cot_epp if not c.startswith("F")]
        fc = sorted({c.split("__")[0] for c in cot_epp if c.startswith("F")})
        FOLDS, TE = chia(44)
        p = M.oof(X, y, BASE + st_c, FOLDS, TE, lam_F(set(fc), 44) if fc else None)
        h = M.hieu(y, p, p0, M.Boot(b.unit.values, y), "(B,E++) − (B,E+) seed 44"); h.pop("_dd")
        EPP["seed44"] = h
        log(f"Seed 44 (mô tả): Δ MdAPE {h['dMdAPE']:+.3f} [{h['dMdAPE_lo']:+.3f}; {h['dMdAPE_hi']:+.3f}], ΔR² {h['dR2']:+.4f}")
    except Exception:
        log("LỖI seed 44:\n" + traceback.format_exc()[-2000:])
json.dump(EPP, open("results/geo/q_epp.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
KP = T2D.copy()
if "seed44" in EPP:
    KP = pd.concat([KP, pd.DataFrame([{"nhom": "E++ (seed 44, mô tả)", "trang_thai": "xong", **EPP["seed44"]}])], ignore_index=True)
KP.to_csv("results/geo/q_khai_pha.csv", index=False, encoding="utf-8-sig")
log(f"q2 tầng xong {time.time() - t0:.0f} s, {time.strftime('%Y-%m-%d %H:%M:%S')}")
