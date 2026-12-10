# geo_s S2: biểu diễn mạng đường học được (random walk + skip-gram, PyTorch). KHÔNG dùng giá.
# Đồ thị đường OSM mỗi lãnh thổ (tỉnh mới, như nhóm A, C của geo_q): way highway (bỏ loại không phải đường) giao khung bao tin + 1 km.
# Rút gọn: chỉ giữ nút giao / đầu mút (bậc ≠ 2); chuỗi nút bậc 2 thành một cạnh (nút bậc 2 chỉ là điểm vẽ hình dạng đường).
# Random walk: 10 bước đi mỗi nút, độ dài 40, seed 42 (sinh trong bộ nhớ theo lô, không lưu ra đĩa).
# Skip-gram 32 chiều, negative sampling (5 mẫu âm, phân phối bậc^0,75), cửa sổ 5 (kích thước cửa sổ ngẫu nhiên 1–5 như word2vec), 2 epoch.
# Căn nhận véc-tơ của nút gần nhất. Lãnh thổ quá 45 phút → bỏ, NaN.
# Tọa độ đọc cho mọi tin của q_scope (cả tập kiểm tra, chỉ cột listing_id/X/Y/nhan; KHÔNG đọc giá) để bước chấm chung T9 dùng được nếu S2 đạt.
# Ra: data/interim/geo_s/s2_emb.parquet; véc-tơ nút (trung gian) ở thư mục do khoa_nang.chon_thu_muc chọn (ưu tiên D, E).
import sys, os, json, time
sys.path.insert(0, "src/geo")
import s_lib as S
import numpy as np, pandas as pd, psutil
import pyarrow.parquet as pq, pyarrow.compute as pc
from scipy.spatial import cKDTree
from khoa_nang import buoc_nang, chon_thu_muc, kiem_dia
from q_lib import LANH_THO, BO_HIGHWAY, ma_vung
from q_osm import utm
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)

THU = "--thu" in sys.argv
if THU:                       # chạy thử: lãnh thổ nhỏ nhất, < 1 GB RAM → không phải bước nặng, không chờ khóa
    import contextlib
    buoc_nang = lambda *a, **k: contextlib.nullcontext()
SUF = "_thu" if THU else ""
log = S.Log(S.RES + f"s2_log{SUF}.txt")
GIAY_TOI_DA = 45 * 60
DIM, SO_DI, DAI, CUA_SO, NEG, EPOCH = 32, 10, 40, 5, 5, 2
DEM_M = 1000.0            # chỉ giữ nút giao trong 1 km quanh tin (đổi 00:55 vì giới hạn tính toán; chưa thấy số nào của S2)
DEM_DS = [1000.0, 700.0, 500.0, 350.0, 250.0, 175.0, 125.0]   # 03:55 thêm 250/175/125 (TP. HCM gộp 350 m còn 262 nghìn nút); chưa thấy số nào của S2   # 03:10: đồ thị > NUT_TOI_DA nút → thu đệm (ngân sách ~41 phút ở 0,37 triệu cặp/s); chưa thấy số nào của S2
NUT_TOI_DA = 200_000
t0 = time.time()
log(f"\n===== S2 biểu diễn mạng đường {'THỬ ' if THU else ''}{time.strftime('%Y-%m-%d %H:%M:%S')} (pid {os.getpid()}) =====")

d = S._read_goc("data/interim/geo_q/q_scope.parquet", columns=["listing_id", "X", "Y", "Latitude", "Longitude", "nhan"])
LT = {p: "+".join(ma_vung(t) for t in v) for p, v in LANH_THO.items()}
d["lanh_tho"] = d.nhan.map(LT)
assert d.lanh_tho.notna().all()
if THU:
    lt0 = d.lanh_tho.value_counts().index[-1]
    d = d[d.lanh_tho == lt0].reset_index(drop=True)
DSLT = sorted(d.lanh_tho.unique())
log(f"{len(d):,} tin (gồm tập kiểm tra, chỉ tọa độ); lãnh thổ: {d.lanh_tho.value_counts().to_dict()}")
BOX = {lt: (d.Longitude[d.lanh_tho == lt].min() - .012, d.Latitude[d.lanh_tho == lt].min() - .012,
            d.Longitude[d.lanh_tho == lt].max() + .012, d.Latitude[d.lanh_tho == lt].max() + .012) for lt in DSLT}   # ~1 km + dư

# ---------- đọc đường theo lô, giữ way giao khung của từng lãnh thổ ----------
WAYS = {lt: [] for lt in DSLT}
with buoc_nang("geo_s:S2_doc_duong", ram_gb=S.ram_can()):
    ts = time.time()
    f = pq.ParquetFile(S.GOC_S.replace("geo_s/", "geo_q/") + "osm/duong.parquet")
    for bt in f.iter_batches(batch_size=200_000, columns=["highway", "nodes", "lat", "lon"]):
        hw = bt.column("highway").to_numpy(zero_copy_only=False)
        keep = ~np.isin(hw, list(BO_HIGHWAY))
        lat_l, lon_l, nd_l = bt.column("lat"), bt.column("lon"), bt.column("nodes")
        ln = pc.list_value_length(lat_l).to_numpy(zero_copy_only=False)
        off = np.r_[0, np.cumsum(ln)]
        la = pc.list_flatten(lat_l).to_numpy(); lo = pc.list_flatten(lon_l).to_numpy(); nd = pc.list_flatten(nd_l).to_numpy()
        ok = keep & (ln >= 2)
        st = off[:-1]
        mn_la = np.full(len(ln), np.inf); mx_la = np.full(len(ln), -np.inf); mn_lo = mn_la.copy(); mx_lo = mx_la.copy()
        nz = ln > 0
        mn_la[nz] = np.minimum.reduceat(la, st[nz]); mx_la[nz] = np.maximum.reduceat(la, st[nz])
        mn_lo[nz] = np.minimum.reduceat(lo, st[nz]); mx_lo[nz] = np.maximum.reduceat(lo, st[nz])
        for lt in DSLT:
            x0, y0, x1, y1 = BOX[lt]
            w = np.where(ok & (mx_lo >= x0) & (mn_lo <= x1) & (mx_la >= y0) & (mn_la <= y1))[0]
            if len(w):
                idx = np.concatenate([np.arange(off[i], off[i + 1]) for i in w])
                WAYS[lt].append((nd[idx], la[idx], lo[idx], ln[w]))
    log(f"Đọc đường xong ({time.time() - ts:.0f} s); way giữ: " + ", ".join(f"{lt} {sum(len(x[3]) for x in WAYS[lt]):,}" for lt in DSLT))


def do_thi(lt, dem_m):
    """Đồ thị rút gọn (nút bậc ≠ 2). Trả indptr, indices (CSR vô hướng, không trọng số), tọa độ UTM của nút."""
    nd = np.concatenate([x[0] for x in WAYS[lt]]); la = np.concatenate([x[1] for x in WAYS[lt]]); lo = np.concatenate([x[2] for x in WAYS[lt]])
    ln = np.concatenate([x[3] for x in WAYS[lt]])
    u, inv = np.unique(nd, return_inverse=True)
    N = len(u)
    off = np.r_[0, np.cumsum(ln)]
    a = np.ones(len(nd), bool); a[off[1:] - 1] = False          # điểm có điểm kế tiếp trong cùng way
    e = np.c_[inv[:-1][a[:-1]], inv[1:][a[:-1]]]
    e = e[e[:, 0] != e[:, 1]]; e = np.unique(np.sort(e, 1), axis=0)
    deg = np.bincount(e.ravel(), minlength=N)
    giu = deg != 2
    giu[inv[off[:-1]]] = True; giu[inv[off[1:] - 1]] = True     # đầu mút way luôn giữ
    # rút chuỗi bậc 2: đi dọc từng way, nối các nút giữ liên tiếp
    g_inv = giu[inv]
    pos = np.where(g_inv)[0]
    way_of = np.repeat(np.arange(len(ln)), ln)
    cung = way_of[pos[:-1]] == way_of[pos[1:]]
    E2 = np.c_[inv[pos[:-1]][cung], inv[pos[1:]][cung]]
    E2 = E2[E2[:, 0] != E2[:, 1]]; E2 = np.unique(np.sort(E2, 1), axis=0)
    ids = np.where(giu)[0]
    lo_n = np.zeros(N); la_n = np.zeros(N); lo_n[inv] = lo; la_n[inv] = la
    xg, yg = utm(lo_n[ids], la_n[ids])
    # chỉ giữ nút trong ĐEM_M quanh tin của lãnh thổ (giới hạn tính toán, xem nhật ký)
    dd, _ = cKDTree(d[["X", "Y"]].values[(d.lanh_tho == lt).values]).query(np.c_[xg, yg], distance_upper_bound=dem_m)
    trong_dem = np.isfinite(dd)
    ids, xg, yg = ids[trong_dem], xg[trong_dem], yg[trong_dem]
    moi = np.full(N, -1); moi[ids] = np.arange(len(ids))
    E2 = moi[E2]; E2 = E2[(E2 >= 0).all(1)]
    n = len(ids)
    src = np.r_[E2[:, 0], E2[:, 1]]; dst = np.r_[E2[:, 1], E2[:, 0]]
    o = np.argsort(src, kind="stable"); src, dst = src[o], dst[o]
    indptr = np.r_[0, np.cumsum(np.bincount(src, minlength=n))]
    return indptr, dst.astype(np.int64), np.c_[xg, yg], N


def di_ngau_nhien(indptr, indices, start, rng):
    deg = np.diff(indptr)
    W = np.empty((len(start), DAI), np.int64); W[:, 0] = start; cur = start.copy()
    for t in range(1, DAI):
        dg = deg[cur]
        nxt = indices[indptr[cur] + (rng.random(len(cur)) * np.maximum(dg, 1)).astype(np.int64).clip(max=np.maximum(dg - 1, 0))]
        cur = np.where(dg > 0, nxt, cur); W[:, t] = cur
    return W


def hoc(lt, indptr, indices, n):
    import torch
    torch.set_num_threads(3); torch.manual_seed(S.SEED)
    rng = np.random.default_rng(S.SEED)
    deg = np.diff(indptr)
    pneg = deg.astype(float) ** 0.75 + 1e-3; pneg /= pneg.sum(); cneg = np.cumsum(pneg)
    # SGD kiểu word2vec (cập nhật thưa bằng index_add_), lr 0,025 giảm tuyến tính về 0,0001
    Win = (torch.rand(n, DIM, generator=torch.Generator().manual_seed(S.SEED)) - 0.5) / DIM; Wout = torch.zeros(n, DIM)
    ts = time.time(); so_cap = 0; lo_cuoi = np.nan
    LO_NUT = max(1, 40_000 // SO_DI)
    for ep in range(EPOCH):
        thu_tu = rng.permutation(n)
        for i in range(0, n, LO_NUT):
            lr = max(1e-4, 0.025 * (1 - (ep * n + i) / (EPOCH * n)))
            st = np.repeat(thu_tu[i:i + LO_NUT], SO_DI)
            W = di_ngau_nhien(indptr, indices, st, rng)
            R = rng.integers(1, CUA_SO + 1, size=W.shape)                 # cửa sổ ngẫu nhiên 1–5
            C, X_ = [], []
            for o in range(1, CUA_SO + 1):
                m1 = R[:, :-o] >= o; C.append(W[:, :-o][m1]); X_.append(W[:, o:][m1])
                m2 = R[:, o:] >= o; C.append(W[:, o:][m2]); X_.append(W[:, :-o][m2])
            C = np.concatenate(C); X_ = np.concatenate(X_)
            p = rng.permutation(len(C)); C, X_ = C[p], X_[p]
            for j in range(0, len(C), 65_536):
                c = torch.from_numpy(C[j:j + 65_536]); x = torch.from_numpy(X_[j:j + 65_536])
                ng = torch.from_numpy(np.searchsorted(cneg, rng.random((len(c), NEG))).clip(max=n - 1))
                o = torch.cat([x[:, None], ng], 1)
                vc = Win[c]; vo = Wout[o]
                sc = (vo @ vc.unsqueeze(-1)).squeeze(-1)
                lab = torch.zeros_like(sc); lab[:, 0] = 1
                g = (lab - torch.sigmoid(sc)) * lr
                Win.index_add_(0, c, (g.unsqueeze(-1) * vo).sum(1))
                Wout.index_add_(0, o.reshape(-1), (g.unsqueeze(-1) * vc.unsqueeze(1)).reshape(-1, DIM))
                if j == 0:
                    lo_cuoi = float(-(torch.nn.functional.logsigmoid(sc[:, 0]) + torch.nn.functional.logsigmoid(-sc[:, 1:]).sum(1)).mean())
            so_cap += len(C)
            if time.time() - ts > GIAY_TOI_DA:
                raise TimeoutError
        log(f"  [{lt}] epoch {ep + 1}: {so_cap:,} cặp, loss {lo_cuoi:.3f} ({time.time() - ts:.0f} s, {so_cap / (time.time() - ts) / 1e6:.2f} triệu cặp/s)")
    return Win.numpy().copy(), so_cap


st = dict(bat_dau=time.strftime("%Y-%m-%d %H:%M:%S"), lanh_tho={})
out = np.full((len(d), DIM), np.nan, np.float32); kc_nut = np.full(len(d), np.nan)
try:
    TM = chon_thu_muc("geo_s", can_gb=0.3, trong_kho=S.GOC_S)
except RuntimeError:
    TM = None; log("CHẶN: hết đĩa cho véc-tơ nút trung gian (vẫn tính, không lưu)")
for lt in DSLT:
    ts = time.time()
    try:
        with buoc_nang(f"geo_s:S2_{lt[:30]}", ram_gb=S.ram_can()):
            for dem in DEM_DS:
                indptr, indices, XYn, N0 = do_thi(lt, dem)
                n = len(XYn)
                log(f"  [{lt}] đồ thị (đệm {dem:.0f} m): {N0:,} nút OSM → {n:,} nút giao/đầu mút, {len(indices) // 2:,} cạnh ({time.time() - ts:.0f} s)")
                if n <= NUT_TOI_DA:
                    break
            fv = os.path.join(TM, f"s2_nut_{lt[:40]}{SUF}.npy") if TM else None
            V = np.load(fv) if (fv and os.path.exists(fv)) else None
            if V is not None and V.shape[0] == n:
                so_cap = -1; log(f"  [{lt}] dùng lại véc-tơ nút đã học ({fv})")
            else:
                V, so_cap = hoc(lt, indptr, indices, n)
            if TM and so_cap >= 0:
                try:
                    kiem_dia(TM, 3.0); np.save(os.path.join(TM, f"s2_nut_{lt[:40]}{SUF}.npy"), V)
                except RuntimeError:
                    log("  CHẶN: hết đĩa (không lưu véc-tơ nút)")
            m = (d.lanh_tho == lt).values
            dd, j = cKDTree(XYn).query(d[["X", "Y"]].values[m])
            out[m] = V[j]; kc_nut[m] = dd
            st["lanh_tho"][lt] = dict(trang_thai="xong", dem_m=dem, nut=int(n), canh=int(len(indices) // 2), cap=int(so_cap), giay=round(time.time() - ts),
                                      kc_nut_trung_vi_m=float(np.median(dd)))
            log(f"  [{lt}] xong ({time.time() - ts:.0f} s), khoảng cách tới nút gần nhất trung vị {np.median(dd):.0f} m")
            del indptr, indices, XYn, V
    except TimeoutError:
        st["lanh_tho"][lt] = dict(trang_thai="bo_qua_qua_45_phut", giay=round(time.time() - ts))
        log(f"  [{lt}] QUÁ 45 PHÚT → bỏ, NaN")
    WAYS[lt] = None
E = pd.DataFrame(out, columns=[f"S2__v{i:02d}" for i in range(DIM)])
E.insert(0, "listing_id", d.listing_id.values); E["kc_nut_m"] = kc_nut
E.to_parquet(S.GOC_S + f"s2_emb{SUF}.tmp.parquet"); os.replace(S.GOC_S + f"s2_emb{SUF}.tmp.parquet", S.GOC_S + f"s2_emb{SUF}.parquet")
st |= dict(trang_thai="xong", giay=round(time.time() - t0), ti_le_thieu=float(np.isnan(out[:, 0]).mean()))
json.dump(st, open(S.RES + f"s2_bieu_dien{SUF}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
log(f"S2 xong {time.time() - t0:.0f} s; tỉ lệ tin thiếu véc-tơ {st['ti_le_thieu']:.4f}")
