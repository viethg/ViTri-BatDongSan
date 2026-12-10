# geo_s: hàm chung (giao việc docs/giao_viec/20261207_geo_s.md; decision_log điểm 477).
# CHỈ phần phát triển 38.480 tin. Tập kiểm tra geo_q bị loại bằng cột id của data/lockbox/geo_q_test_ids.csv (chỉ đọc cột listing_id);
# mọi lần đọc q_scope.parquet qua pd.read_parquet đều đi qua bộ lọc này. Không đọc Description, 4 cột người đăng. Không in dữ liệu từng tin.
# Quy ước chống rò rỉ (S1, S3): hàm đặc trưng nhận (A = hàng cần tính, B = hàng cho giá); người gọi bảo đảm B thuộc phần học của fold
# và khác đơn vị với A; hàm tự kiểm (assert) không đơn vị nào nằm ở cả A và B. Hàng huấn luyện tính lồng (GroupKFold 5 theo đơn vị bên trong).
import sys, os, json, time, datetime as dt
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/kaggle"); sys.path.insert(0, "src/tools")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from sklearn.model_selection import GroupKFold

GOC_S = "data/interim/geo_s/"
DU = GOC_S + "du_doan/"
RES = "results/geo/"
HAN = dt.datetime(2026, 12, 7, 8, 30)
SEED = 42
os.makedirs(DU, exist_ok=True)

KHOA_IDS = None
_read_goc = pd.read_parquet


def khoa_ids():
    global KHOA_IDS
    if KHOA_IDS is None:
        KHOA_IDS = set(pd.read_csv("data/lockbox/geo_q_test_ids.csv", usecols=["listing_id"]).listing_id)
    return KHOA_IDS


def _read_loc(path, *a, **k):
    df = _read_goc(path, *a, **k)
    if str(path).replace("\\", "/").endswith("geo_q/q_scope.parquet"):
        assert "listing_id" in df.columns
        df = df[~df.listing_id.isin(khoa_ids())].reset_index(drop=True)
    return df


pd.read_parquet = _read_loc
import q_mo_hinh as M          # sau khi cài bộ lọc
from eval_lib import _shrink


class Log:
    def __init__(s, f):
        s.f = open(f, "a", encoding="utf-8")
    def __call__(s, *a):
        m = " ".join(str(x) for x in a)
        print(m, flush=True); s.f.write(m + "\n"); s.f.flush()


def het_han():
    return dt.datetime.now() >= HAN


def ram_can():
    """RAM trống cần cho bước nặng: 3 GB khi geo_r còn chạy (giao việc), 1,5 GB khi geo_r đã xong."""
    try:
        if json.load(open(RES + "r_trang_thai.json", encoding="utf-8")).get("tong") == "xong":
            return 1.5
    except Exception:
        pass
    return 3.0


VUNG_THU = ["khanhhoa", "ninhthuan", "lamdong"]


def nap(thu=False):
    """Phần phát triển + khung E++ (họ B). Trả b, X, y, COLS (cột E++ chưa gồm te_phuong). thu=True: chỉ 3 vùng nhỏ (chạy thử)."""
    b = M.nap()
    assert len(b) == 38480 and not b.listing_id.isin(khoa_ids()).any() and (b.tap == "phat_trien").all()
    if thu:
        b = b[b.vung_ma.isin(VUNG_THU)].reset_index(drop=True)
    X, y = M.khung(b)
    O = M.nap_dt(b, "q1_osm_E.parquet"); V = M.nap_dt(b, "q1_vimo_E.parquet")
    OSMC = [c for c in O.columns if c != "listing_id"]
    EP = ["vung"] + M.gan(X, O, "E", OSMC) + M.gan(X, V, "E", M.VIMO)
    EPP = json.load(open(RES + "q_epp.json", encoding="utf-8"))
    st_c = list(EPP["cot"]); assert not any(c.startswith("F") for c in st_c) and len(st_c) == 24
    for nh in sorted({c[0] for c in st_c}):
        F = M.nap_dt(b, f"q2_{nh}.parquet")
        for c in [c for c in st_c if c[0] == nh]:
            X[c] = pd.Categorical(F[c].astype(str)) if not pd.api.types.is_numeric_dtype(F[c]) else F[c].values
    return b, X, y, M.BASE["B"] + EP + st_c


def ds_viec(b, y, che_do, thu=False):
    """Danh sách (k, ten, tr, te, etr, ete, seed_trong). che_do: 's42' | 's43' | 's44' (CV theo đơn vị) | 'loro' (bỏ-một-tỉnh, 18 vùng)."""
    unit = b.unit.values; ph = b.phuong_k.values
    out = []
    if che_do.startswith("s"):
        seed = int(che_do[1:])
        FOLDS, TE = M.chia(b, y, seed)
        for k, ((tr, te), (etr, ete)) in enumerate(zip(FOLDS, TE)):
            out.append((k, f"{che_do}_f{k}", tr, te, etr, ete, seed))
    else:
        vs = b.vung_ma.value_counts().index.tolist()          # lớn → nhỏ
        for k, v in enumerate(vs):
            if thu and k not in (0, len(vs) - 1):
                continue
            te = np.where(b.vung_ma.values == v)[0]; tr = np.where(b.vung_ma.values != v)[0]
            etr, ete = M.te_phuong(ph, unit, y, tr, te, SEED)     # phường của vùng bị bỏ chưa thấy → mức chung (không có mức giá khu vực)
            assert np.allclose(ete, ete[0])
            out.append((k, f"loro_{v}", tr, te, etr, ete, SEED))
    return out


def trong(tr, unit, seed):
    """Fold trong theo đơn vị trên phần học (chỉ số vị trí trong tr)."""
    return list(GroupKFold(5, shuffle=True, random_state=seed).split(tr, groups=unit[tr]))


def f_du(ky_thuat, ten):
    return f"{DU}{ky_thuat}_{ten}.npz"


def luu(f, **kw):
    np.savez(f + ".tmp.npz", **kw); os.replace(f + ".tmp.npz", f)


def nen(X, y, COLS, tr, te, etr, ete, ten, log=print):
    """Dự đoán E++ (nền) cho te, học trên tr. Lưu/đọc lại."""
    f = f_du("nen", ten)
    if os.path.exists(f):
        return np.load(f)["p"]
    p = M.fit_pred(X.iloc[tr][COLS].assign(te_phuong=etr), y[tr], X.iloc[te][COLS].assign(te_phuong=ete))
    luu(f, te=te, p=p)
    return p


def nen_trong(X, y, COLS, tr, etr, unit, seed, ten):
    """Dự đoán E++ ngoài fold lồng cho các hàng của tr (GroupKFold 5 theo đơn vị bên trong; mức giá phường dùng etr đã lồng, như du_long của geo_q)."""
    f = f_du("nentrong", ten)
    if os.path.exists(f):
        return np.load(f)["e"]
    e = np.full(len(tr), np.nan)
    for a, c in trong(tr, unit, seed):
        e[c] = M.fit_pred(X.iloc[tr[a]][COLS].assign(te_phuong=etr[a]), y[tr[a]], X.iloc[tr[c]][COLS].assign(te_phuong=etr[c]))
    assert not np.isnan(e).any()
    luu(f, tr=tr, e=e)
    return e


# ============================== S3: bề mặt giá nhiều thang ==============================
THANG = [800, 400, 200, 100, 50]


def _khoa_o(XY, s):
    return (np.floor(XY[:, 0] / s).astype(np.int64) << 32) | np.floor(XY[:, 1] / s).astype(np.int64)


def s3_dac_trung(XY, VG, UC, A, B, yB):
    """Cột S3 cho hàng A từ giá của hàng B. Ô vuông 800/400/200/100/50 m lồng nhau theo UTM.
    Mức ô = mức ô cha + hiệu ứng ô đã co rút (eval_lib._shrink, ước lượng moment); ô 800 m co về mức vùng, mức vùng co về mức chung.
    Vùng không có tin trong B (bỏ-một-tỉnh) → mức chung. Trả DataFrame 10 cột (5 mức, 5 số tin)."""
    assert len(np.intersect1d(UC[A], UC[B])) == 0, "rò rỉ: A và B có chung đơn vị"
    mu = float(yB.mean())
    eff = _shrink(yB - mu, VG[B])
    cha_B = mu + pd.Series(VG[B]).map(eff).fillna(0).values
    cha_A = mu + pd.Series(VG[A]).map(eff).fillna(0).values
    out = {}
    for s in THANG:
        kB = _khoa_o(XY[B], s); kA = _khoa_o(XY[A], s)
        eff = _shrink(yB - cha_B, kB)
        cnt = pd.Series(kB).value_counts()
        cha_B = cha_B + pd.Series(kB).map(eff).fillna(0).values
        cha_A = cha_A + pd.Series(kA).map(eff).fillna(0).values
        out[f"S3__muc_{s}m"] = cha_A.copy()
        out[f"S3__so_tin_{s}m"] = pd.Series(kA).map(cnt).fillna(0).values
    return pd.DataFrame(out)


def s3_long(XY, VG, UC, unit, y, tr, te, seed):
    """Cột S3 cho phần học (lồng: fold trong theo đơn vị) và cho te (từ toàn bộ tr)."""
    Ftr = None
    for a, c in trong(tr, unit, seed):
        f = s3_dac_trung(XY, VG, UC, tr[c], tr[a], y[tr[a]])
        if Ftr is None:
            Ftr = pd.DataFrame(np.nan, index=range(len(tr)), columns=f.columns)
        Ftr.iloc[c] = f.values
    assert not Ftr.isna().any().any()
    return Ftr, s3_dac_trung(XY, VG, UC, te, tr, y[tr])


# ============================== S1: định giá so sánh ==============================
R_MAX = 2000.0
COT_HIEU = [("E__kc_khong_hem_m", True), ("E__kc_duong_lon_m", True), ("E__cap_khong_hem", False), ("C1__closeness_500m", False),
            ("C4__mat_do_giao_lo_300m", True), ("G2__n_poi_100m", True), ("G3__dai_lon_200m_km", False), ("E4__cao_toc_trunk_kc_m", True),
            ("E5__kenh_rach_kc_m", True), ("E6__song_ho_kc_m", True)]          # (cột, lấy log1p)


def s1_hang(X):
    """Đặc điểm cấp tin dùng cho hiệu cặp (chốt trước khi chạy)."""
    R = {"ln_area": X["ln_area"].values.astype(float), "la_dat": X["la_dat"].values.astype(float),
         "Floors": X["Floors"].values.astype(float), "Width": X["Width"].values.astype(float),
         "gan_hem": np.nan_to_num(X["E__gan_hem"].values.astype(float))}
    for c in ("Floors", "Width"):                     # chặn 1–99% (có giá trị hỏng)
        lo, hi = np.nanpercentile(R[c], [1, 99]); R[c] = np.clip(R[c], lo, hi)
    for c, lg in COT_HIEU:
        v = X[c].values.astype(float)
        R[c] = np.log1p(np.clip(v, 0, None)) if lg else v
    return R


def s1_cap(XY, UC, A, B, K):
    """K tin so sánh gần nhất (khoảng cách bay, ≤ 2 km) trong B cho từng hàng A, khác đơn vị. Trả idx (n×K chỉ số hàng, −1 = trống), kc (m)."""
    tree = cKDTree(XY[B]); kq = min(K + 30, len(B))
    d, j = tree.query(XY[A], k=kq, distance_upper_bound=R_MAX)
    ok = np.isfinite(d); g = B[np.where(ok, j, 0)]
    ok &= UC[g] != UC[A][:, None]
    ok &= np.cumsum(ok, 1) <= K
    o = np.argsort(~ok, axis=1, kind="stable")[:, :K]
    ok = np.take_along_axis(ok, o, 1); g = np.take_along_axis(g, o, 1); d = np.take_along_axis(d, o, 1)
    if ok.shape[1] < K:
        pad = K - ok.shape[1]
        ok = np.pad(ok, ((0, 0), (0, pad))); g = np.pad(g, ((0, 0), (0, pad))); d = np.pad(d, ((0, 0), (0, pad)))
    return np.where(ok, g, -1), np.where(ok, d, 0.0)


def s1_dac_trung(R, y, e, mu, A, e_A, idx, kc):
    """Tenxơ đầu vào cho hàng A. e: dự đoán E++ ngoài fold của mọi hàng có thể làm tin so sánh (mảng toàn cục); e_A: dự đoán E++ của A.
    Trả dict: D (n,K,nd) hiệu đặc điểm; P (n,K,5) phần giá; m (n,K) mặt nạ; rj, de (n,K); G (n,2); e_i (n,)."""
    m = idx >= 0; j = np.where(m, idx, 0)
    cols = [np.log1p(kc) / 7.6]
    d_ = R["ln_area"][A][:, None] - R["ln_area"][j]; cols += [d_, np.broadcast_to(R["ln_area"][A][:, None], d_.shape)]
    li = np.broadcast_to(R["la_dat"][A][:, None], d_.shape); lj = R["la_dat"][j]
    cols += [li, lj, (li == lj).astype(float)]
    for c in ("Floors", "Width"):
        vi = np.broadcast_to(R[c][A][:, None], d_.shape); vj = R[c][j]
        co = ~np.isnan(vi) & ~np.isnan(vj)
        cols += [np.where(co, vi - vj, 0.0), co.astype(float), (~np.isnan(vi)).astype(float), (~np.isnan(vj)).astype(float)]
    gi = np.broadcast_to(R["gan_hem"][A][:, None], d_.shape); cols += [gi, R["gan_hem"][j]]
    for c, _ in COT_HIEU:
        cols.append(np.nan_to_num(R[c][A][:, None] - R[c][j]))
    rj = y[j] - e[j]; de = e_A[:, None] - e[j]
    cols.append(de)
    D = np.stack(cols, -1)
    P = np.stack([rj, y[j] - mu, e[j] - mu, np.broadcast_to((e_A - mu)[:, None], rj.shape), np.abs(rj)], -1)
    n_c = m.sum(1); dmin = np.where(n_c > 0, np.where(m, kc, np.inf).min(1), R_MAX)
    G = np.c_[np.log1p(n_c) / 3.0, np.log1p(dmin) / 7.6]
    z = lambda v: np.where(m, v, 0.0)
    assert not np.isnan(D[m]).any() and not np.isnan(P[m]).any()
    return dict(D=np.where(m[..., None], D, 0.0).astype(np.float32), P=np.where(m[..., None], P, 0.0).astype(np.float32), m=m, rj=z(rj).astype(np.float32),
                de=z(de).astype(np.float32), G=G.astype(np.float32), e_i=e_A.astype(np.float32), kc=kc)


def s1_idw(T):
    """Bản đơn giản: phần dư E++ của tin so sánh, trung bình trọng số 1/(kc + 10 m). Trả r̄ (0 khi không có tin so sánh)."""
    w = np.where(T["m"], 1.0 / (T["kc"] + 10.0), 0.0)
    return np.where(w.sum(1) > 0, (w * T["rj"]).sum(1) / np.maximum(w.sum(1), 1e-12), 0.0)


def s1_hoc(Ttr, ytr, la_val, log=print, seed=SEED, epochs=30, kien_nhan=5):
    """Học mạng attention. Ttr: tenxơ hàng học (đặc trưng lồng); la_val: mặt nạ hàng thuộc 10% đơn vị dừng sớm. Trả (mạng, thông tin)."""
    import torch, torch.nn as nn
    torch.set_num_threads(3); torch.manual_seed(seed)
    mm = Ttr["m"][~la_val]
    Fx = np.concatenate([Ttr["D"], Ttr["P"]], -1)
    mu_f = Fx[~la_val][mm].mean(0); sd_f = Fx[~la_val][mm].std(0) + 1e-6
    nd = Ttr["D"].shape[-1]; nf = Fx.shape[-1]

    class SoSanh(nn.Module):
        def __init__(s):
            super().__init__()
            s.cham = nn.Sequential(nn.Linear(nf, 64), nn.ReLU(), nn.Linear(64, 32), nn.ReLU(), nn.Linear(32, 1))
            s.dc = nn.Sequential(nn.Linear(nd, 32), nn.ReLU(), nn.Linear(32, 1))
            nn.init.zeros_(s.dc[-1].weight); nn.init.zeros_(s.dc[-1].bias)
            s.w_de = nn.Parameter(torch.tensor(1.0))
            s.rong = nn.Linear(2, 1)
            s.alpha = nn.Parameter(torch.tensor(0.5))
            s.register_buffer("mu_f", torch.tensor(mu_f, dtype=torch.float32)); s.register_buffer("sd_f", torch.tensor(sd_f, dtype=torch.float32))

        def forward(s, D, P, m, rj, de, G, e_i):
            Fz = (torch.cat([D, P], -1) - s.mu_f) / s.sd_f
            sc = s.cham(Fz).squeeze(-1).masked_fill(~m, -1e9)
            w = torch.softmax(torch.cat([s.rong(G), sc], 1), 1)          # ô 0 = "không tin so sánh nào" (giá trị = dự đoán E++ của i)
            dieu_chinh = s.w_de * de + s.dc(Fz[..., :nd]).squeeze(-1)      # điều chỉnh_ij; khởi đầu = e_i − e_j
            val = (rj - de + dieu_chinh) * m                               # (y_j + điều chỉnh_ij) − e_i
            return e_i + s.alpha * (w[:, 1:] * val).sum(1), w

    net = SoSanh()
    def tx(T, sel):
        return [torch.tensor(T[k][sel]) for k in ("D", "P", "m", "rj", "de", "G", "e_i")]
    tr_t = tx(Ttr, ~la_val); va_t = tx(Ttr, la_val)
    ytr_t = torch.tensor(ytr[~la_val], dtype=torch.float32); yva_t = torch.tensor(ytr[la_val], dtype=torch.float32)
    opt = torch.optim.Adam(net.parameters(), lr=1e-3); lf = nn.HuberLoss(delta=0.5)
    gen = torch.Generator().manual_seed(seed)
    best, best_sd, cho, lich = np.inf, None, 0, []
    with torch.no_grad():
        v0 = lf(net(*va_t)[0], yva_t).item()
    for ep in range(epochs):
        net.train(); perm = torch.randperm(len(ytr_t), generator=gen)
        for i in range(0, len(perm), 512):
            ix = perm[i:i + 512]
            opt.zero_grad(); loss = lf(net(*[t[ix] for t in tr_t])[0], ytr_t[ix]); loss.backward(); opt.step()
        net.eval()
        with torch.no_grad():
            v = lf(net(*va_t)[0], yva_t).item()
        lich.append(v)
        if v < best - 1e-6:
            best, cho = v, 0; best_sd = {k: t.clone() for k, t in net.state_dict().items()}
        else:
            cho += 1
            if cho >= kien_nhan:
                break
    net.load_state_dict(best_sd); net.eval()
    return net, dict(epoch_tot=int(np.argmin(lich)) + 1, epoch_chay=len(lich), val_dau=v0, val_tot=best, alpha=float(net.alpha.detach()), w_de=float(net.w_de.detach()))


def s1_doan(net, T):
    import torch
    with torch.no_grad():
        p, w = net(*[torch.tensor(T[k]) for k in ("D", "P", "m", "rj", "de", "G", "e_i")])
    return p.numpy().astype(float), w.numpy()
