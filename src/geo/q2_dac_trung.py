# geo_q Q2: đặc trưng 45 ý cấp căn (docs/geo/Q_DANH_SACH_Y.md), trừ nhóm F (giá lân cận, tính trong fold ở q2_tang.py).
# Chỉ từ tọa độ tin + OSM trích PBF (q0a). KHÔNG dùng giá. Tính cho mọi tin của q_scope (đặc trưng không chứa giá).
# Đồ thị (A, B, C): theo từng lãnh thổ tỉnh (nhãn tỉnh mới), đường giao khung bao tin + 1 km; khoảng cách theo mạng = Dijkstra scipy.
# Ý tính quá 60 phút trong một tỉnh → bỏ, ghi "qua_nang". Mỗi nhóm ghi data/interim/geo_q/q2_<nhóm>.parquet + results/geo/q2_dt_<nhóm>.json.
# Chạy: python src/geo/q2_dac_trung.py G D E A B C [--thu]
import sys, os, json, time, traceback
sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd, shapely, psutil
import scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from q_lib import GOC_DL, LANH_THO, SEED, NFC, Log, ghi_pq, ma_vung
from q_osm import roads, lines, vung as nap_vung, poi as nap_poi, nearest
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
THU = "--thu" in sys.argv
SUF = "_thu" if THU else ""
NHOM = [a for a in sys.argv[1:] if not a.startswith("--")]
log = Log(f"results/geo/q2_dt_log{SUF}.txt")
t0 = time.time()
GIAY_TOI_DA = 3600
log(f"\n===== q2 đặc trưng {NHOM} {'THỬ ' if THU else ''}{time.strftime('%Y-%m-%d %H:%M:%S')} =====")

d = pd.read_parquet(GOC_DL + "q_scope.parquet", columns=["listing_id", "X", "Y", "vung", "nhan"])
# lãnh thổ = tỉnh mới của nhãn (gộp nhãn cùng lãnh thổ)
LT = {p: "+".join(ma_vung(t) for t in v) for p, v in LANH_THO.items()}
d["lanh_tho"] = d.nhan.map(LT)
if THU:
    lt0 = d.lanh_tho.value_counts().index[-1]
    d = d[d.lanh_tho == lt0].reset_index(drop=True); log(f"chạy thử lãnh thổ {lt0}: {len(d):,} tin")
XY = d[["X", "Y"]].values
P = shapely.points(XY)
log(f"{len(d):,} tin; lãnh thổ: {d.lanh_tho.value_counts().to_dict()}")

_cache = {}


def R_all():
    if "R" not in _cache:
        _cache["R"], _cache["x"], _cache["y"] = roads(full=True)
    return _cache["R"]


def POI():
    if "poi" not in _cache:
        p = nap_poi()
        col = lambda c: p[c] if c in p else pd.Series(None, index=p.index, dtype=object)
        p["loai"] = None
        for c in ["amenity", "shop", "tourism", "leisure"]:
            p["loai"] = p["loai"].where(p["loai"].notna(), col(c).map(lambda v, c=c: f"{c}={v}" if isinstance(v, str) else None))
        _cache["poi"] = p
    return _cache["poi"]


def trang_thai_ghi(nhom, st):
    with open(f"results/geo/q2_dt_{nhom}{SUF}.json", "w", encoding="utf-8") as f:
        json.dump(st, f, ensure_ascii=False, indent=1)


# ======================= G: bối cảnh OSM nhiều bán kính =======================
def nhom_G(st):
    p = POI(); F = pd.DataFrame(index=range(len(d)))
    T = cKDTree(p[["x", "y"]].values)
    F["G1__n_poi_50m"] = T.query_ball_point(XY, 50, return_length=True)
    F["G2__n_poi_100m"] = T.query_ball_point(XY, 100, return_length=True)
    R = R_all()
    lop = np.where(R.highway.str.replace("_link", "").isin(["motorway", "trunk", "primary", "secondary", "tertiary"]), "lon",
                   np.where(R.highway.isin(["residential", "unclassified", "living_street", "road"]), "vua", "nho"))
    buf = shapely.buffer(P, 200)
    tree = shapely.STRtree(R.geometry.values)
    i, j = tree.query(buf, predicate="intersects")
    L = shapely.length(shapely.intersection(R.geometry.values[j], buf[i]))
    for k in ["lon", "vua", "nho"]:
        m = lop[j] == k
        F[f"G3__dai_{k}_200m_km"] = np.bincount(i[m], L[m], len(d)) / 1000
    q = p[p.loai.notna()].reset_index(drop=True)
    cat = pd.factorize(q.loai)[0]
    nb = cKDTree(q[["x", "y"]].values).query_ball_point(XY, 300)
    ent = np.zeros(len(d))
    for r, lst in enumerate(nb):
        if len(lst) > 1:
            c = np.bincount(cat[lst]); c = c[c > 0] / len(lst)
            ent[r] = -(c * np.log(c)).sum()
    F["G4__entropy_poi_300m"] = ent
    F["G4__n_loai_poi_300m"] = [len(set(cat[l])) if len(l) else 0 for l in nb]
    return F


# ======================= D: hình học lô, khối nhà =======================
def nhom_D(st):
    F = pd.DataFrame(index=range(len(d)))
    # D1: giao lộ = nút đồ thị bậc ≥ 3 (tính trên toàn bộ đường đã trích)
    deg, nx_, ny_ = bac_nut()
    gl = deg >= 3
    F["D1__kc_giao_lo_m"] = cKDTree(np.c_[nx_[gl], ny_[gl]]).query(XY)[0]
    R = R_all(); nm = R[R.co_ten].reset_index(drop=True)
    i, j = shapely.STRtree(nm.geometry.values).query(P, predicate="dwithin", distance=15)
    t = pd.DataFrame({"i": i, "ten": nm.ten.values[j]}).drop_duplicates()
    F["D2__n_duong_ten_15m"] = np.bincount(t.i.values, minlength=len(d))
    ts = time.time()
    B = nap_vung("building")
    log(f"  khối nhà OSM: {len(B):,} đa giác ({time.time() - ts:.0f} s)")
    st["so_khoi_nha"] = int(len(B))
    if len(B) == 0:
        for c in ["D3__trong_khoi_nha", "D4__dt_khoi_nha_m2", "D5__n_khoi_nha_30m", "D6__ti_le_phu_50m"]:
            F[c] = np.nan
        return F
    G = B.geometry.values; A = shapely.area(G)
    tree = shapely.STRtree(G)
    i, j = tree.query(P, predicate="within")
    F["D3__trong_khoi_nha"] = 0; F.loc[np.unique(i), "D3__trong_khoi_nha"] = 1
    dt = np.full(len(d), np.nan)
    dt[i] = A[j]
    con = np.isnan(dt)
    (ip, ig), dd = tree.query_nearest(P[con], max_distance=20, return_distance=True, all_matches=False)
    tmp = np.full(con.sum(), np.nan); tmp[ip] = A[ig]; dt[con] = tmp
    F["D4__dt_khoi_nha_m2"] = dt
    i, j = tree.query(P, predicate="dwithin", distance=30)
    F["D5__n_khoi_nha_30m"] = np.bincount(i, minlength=len(d))
    buf = shapely.buffer(P, 50)
    i, j = tree.query(buf, predicate="intersects")
    a = np.zeros(len(i))
    for s in range(0, len(i), 500_000):
        a[s:s + 500_000] = shapely.area(shapely.intersection(G[j[s:s + 500_000]], buf[i[s:s + 500_000]]))
    F["D6__ti_le_phu_50m"] = np.bincount(i, a, len(d)) / (np.pi * 50 ** 2)
    return F


def bac_nut():
    if "bac" not in _cache:
        R = R_all()
        nodes = np.concatenate(R.nodes.values)
        x, y = _cache["x"], _cache["y"]
        st, n = R._st.values, R._n.values
        a = np.concatenate([np.arange(s, s + k - 1) for s, k in zip(st, n)])
        u, inv = np.unique(nodes, return_inverse=True)
        e = np.c_[inv[a], inv[a + 1]]; e = e[e[:, 0] != e[:, 1]]
        e = np.unique(np.sort(e, 1), axis=0)
        deg = np.bincount(e.ravel(), minlength=len(u))
        nx_ = np.zeros(len(u)); ny_ = np.zeros(len(u)); nx_[inv] = x; ny_[inv] = y
        _cache["bac"] = (deg, nx_, ny_)
    return _cache["bac"]


# ======================= E: môi trường =======================
def nhom_E(st):
    F = pd.DataFrame(index=range(len(d)))
    p = POI(); R = R_all()
    col = lambda c: p[c] if c in p else pd.Series(None, index=p.index, dtype=object)
    wt = lines("nuoc")
    mn = nap_vung("mat_nuoc")
    mn_lon = mn[shapely.area(mn.geometry.values) >= 10_000]
    nghia = nap_vung("nghia_trang").geometry.values
    xanh = nap_vung("xanh").geometry.values
    pt = lambda m: shapely.points(p.loc[m, ["x", "y"]].values)
    nguon = {
        "E1__duong_sat": (lines("rail").geometry.values, 300),
        "E2__cong_nghiep": (nap_vung("cong_nghiep").geometry.values, 300),
        "E3__nghia_trang": (np.r_[nghia, pt(col("amenity").eq("grave_yard") | col("landuse").eq("cemetery"))], 300),
        "E4__cao_toc_trunk": (R[R.highway.isin(["motorway", "trunk", "motorway_link", "trunk_link"])].geometry.values, 100),
        "E5__kenh_rach": (wt[wt.kieu.isin(["canal", "drain", "ditch"])].geometry.values, 100),
        "E6__song_ho": (np.r_[wt[wt.kieu.eq("river")].geometry.values, mn_lon.geometry.values], 200),
        "E7__cong_vien_xanh": (np.r_[xanh, pt(col("leisure").isin(["park", "garden"]))], 300),
        "E8__chua_nha_tho": (pt(col("amenity").eq("place_of_worship")), 100),
    }
    for k, (g, r) in nguon.items():
        dist = nearest(XY, g)[0]
        dist = np.where(np.isnan(dist), 5000, np.minimum(dist, 5000))
        F[f"{k}_kc_m"] = dist
        F[f"{k}_trong_{r}m"] = (dist <= r).astype(int)
        st.setdefault("so_phan_tu", {})[k] = int(len(g))
    return F


# ======================= đồ thị theo lãnh thổ (A, B, C) =======================
def do_thi(lt_ma):
    """Đồ thị vô hướng từ way highway giao khung bao tin của lãnh thổ + 1 km. Trả dict."""
    m = (d.lanh_tho == lt_ma).values
    x0, y0 = XY[m].min(0) - 1000; x1, y1 = XY[m].max(0) + 1000
    R = R_all()
    keep = R.intersects(shapely.box(x0, y0, x1, y1)).values
    W = R[keep].reset_index(drop=True)
    x, y = _cache["x"], _cache["y"]
    st, n = W._st.values, W._n.values
    gidx = np.concatenate([np.arange(s, s + k) for s, k in zip(st, n)])
    nodes = np.concatenate(W.nodes.values)
    u, inv = np.unique(nodes, return_inverse=True)
    nx_ = np.zeros(len(u)); ny_ = np.zeros(len(u)); nx_[inv] = x[gidx]; ny_[inv] = y[gidx]
    loc_st = np.r_[0, np.cumsum(n)[:-1]]
    a = np.concatenate([np.arange(s, s + k - 1) for s, k in zip(loc_st, n)])
    wid = np.repeat(np.arange(len(W)), n - 1)
    e = np.c_[inv[a], inv[a + 1]]
    ok = e[:, 0] != e[:, 1]; e, wid = e[ok], wid[ok]
    e = np.sort(e, 1)
    L = np.hypot(nx_[e[:, 0]] - nx_[e[:, 1]], ny_[e[:, 0]] - ny_[e[:, 1]])
    o = np.lexsort((L, e[:, 1], e[:, 0])); e, L, wid = e[o], L[o], wid[o]
    first = np.r_[True, (np.diff(e, axis=0) != 0).any(1)]
    e, L, wid = e[first], np.maximum(L[first], 0.01), wid[first]
    N = len(u)
    G = sp.coo_matrix((np.r_[L, L], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(N, N)).tocsr()
    deg = np.bincount(e.ravel(), minlength=N)
    # nút thuộc way nào (way đầu tiên chứa nút) — cho tập đích
    node_way = [np.unique(inv[s:s + k]) for s, k in zip(loc_st, n)]
    ewid = {(int(p), int(q)): int(w) for (p, q), w in zip(e, wid)}
    return dict(W=W, x=nx_, y=ny_, G=G, deg=deg, node_way=node_way, ewid=ewid, N=N, m=m, tree=cKDTree(np.c_[nx_, ny_]))


def nut_cua(g, mask_way):
    idx = np.where(mask_way)[0]
    if len(idx) == 0:
        return np.array([], int)
    return np.unique(np.concatenate([g["node_way"][i] for i in idx]))


def da_nguon(g, src, pred=False):
    if len(src) == 0:
        return (np.full(g["N"], np.inf),) * (3 if pred else 1)
    r = dijkstra(g["G"], directed=False, indices=src, min_only=True, return_predecessors=pred)
    return r if pred else (r,)


def nhom_A(st):
    cols = {}
    for lt in sorted(d.lanh_tho.unique()):
        ts = time.time(); g = do_thi(lt); m = g["m"]
        log(f"  [A] {lt}: đồ thị {g['N']:,} nút, {g['G'].nnz // 2:,} cạnh ({time.time() - ts:.0f} s)")
        W = g["W"]; xy = XY[m]
        s_d, nn = g["tree"].query(xy)
        out = {}
        ti = time.time()
        # A1, A2
        tgt = nut_cua(g, (W.co_ten & ~W.hem).values)
        dist, prd, srcs = da_nguon(g, tgt, pred=True)
        out["A1__di_khong_hem_m"] = s_d + dist[nn]
        ewid = g["ewid"]; ten_w = W.ten.values
        doi = np.zeros(len(nn))
        for r, v in enumerate(nn):
            last, c, k = None, 0, 0
            while prd[v] >= 0 and k < 2000:
                w = ewid.get((min(v, prd[v]), max(v, prd[v])))
                lab = ten_w[w] if (w is not None and ten_w[w]) else w
                if last is not None and lab != last:
                    c += 1
                last = lab; v = prd[v]; k += 1
            doi[r] = c
        out["A2__so_lan_re"] = doi
        st.setdefault("giay", {}).setdefault("A1_A2", {})[lt] = round(time.time() - ti)
        # A3: nút bậc 1 trong 50 m theo mạng
        d1, = da_nguon(g, np.where(g["deg"] == 1)[0])
        out["A3__hem_cut"] = ((s_d + d1[nn]) <= 50).astype(int)
        # A4, A5
        ps = W.highway.isin(["primary", "secondary", "primary_link", "secondary_link"]).values
        d4, = da_nguon(g, nut_cua(g, ps))
        out["A4__di_duong_lon_m"] = s_d + d4[nn]
        bay = nearest(xy, W[ps].geometry.values)[0]
        out["A5__quanh_co"] = out["A4__di_duong_lon_m"] / np.maximum(bay, 10)
        # A6: bậc nút gần nhất có bậc ≠ 2
        k2 = g["deg"] != 2
        _, i6 = cKDTree(np.c_[g["x"][k2], g["y"][k2]]).query(xy)
        out["A6__bac_nut"] = g["deg"][k2][i6]
        # A7, A8: way gần nhất
        _, iw = nearest(xy, W.geometry.values)
        out["A7__dai_way_m"] = shapely.length(W.geometry.values[iw])
        out["A8__loai_way"] = W.highway.values[iw]
        for k, v in out.items():
            cols.setdefault(k, np.full(len(d), np.nan, dtype=object if k.startswith("A8") else float))[m] = v
        st.setdefault("giay_tinh", {})[lt] = round(time.time() - ts)
        if time.time() - ts > GIAY_TOI_DA:
            st["qua_nang"] = st.get("qua_nang", []) + [f"A ({lt})"]
        del g
    F = pd.DataFrame(cols)
    for c in F.columns:
        if not c.startswith("A8"):
            F[c] = F[c].astype(float).replace([np.inf, -np.inf], np.nan)
    return F


def tam_vung():
    t = pd.read_csv("results/geo/q1_tam.csv", encoding="utf-8-sig")
    from q_osm import utm  # noqa
    return t


def nhom_B(st):
    p = POI()
    col = lambda c: p[c] if c in p else pd.Series(None, index=p.index, dtype=object)
    am, sh = col("amenity"), col("shop")
    LOAI = {"B1__di_cho_sieu_thi_m": am.eq("marketplace") | sh.isin(["supermarket", "mall", "department_store", "convenience"]),
            "B2__di_truong_m": am.eq("school"), "B3__di_benh_vien_m": am.isin(["hospital", "clinic", "doctors"])}
    # tâm vùng: lấy lại đúng như q1 (q_osm_diem.chuan_bi), không tính lại
    import q_osm_diem
    med = {v: (g.X.median(), g.Y.median()) for v, g in d.groupby("vung")}
    _, _, TAM = q_osm_diem.chuan_bi(sorted(d.vung.unique()), med, log=lambda *a: None, SUF="_B")
    cols = {}
    for lt in sorted(d.lanh_tho.unique()):
        ts = time.time(); g = do_thi(lt); m = g["m"]; xy = XY[m]
        s_d, nn = g["tree"].query(xy)
        pin = (p.x.between(g["x"].min(), g["x"].max()) & p.y.between(g["y"].min(), g["y"].max())).values
        pd_, pn = g["tree"].query(p.loc[pin, ["x", "y"]].values)
        pn = np.where(pd_ <= 300, pn, -1)
        out = {}
        for k, mk in LOAI.items():
            src = np.unique(pn[mk.values[pin] & (pn >= 0)])
            dd, = da_nguon(g, src)
            out[k] = s_d + dd[nn]
        vv = d.vung.values[m]
        b4 = np.full(len(nn), np.nan); bay = np.full(len(nn), np.nan)
        for v in np.unique(vv):
            cx, cy = TAM[v]
            _, cn = g["tree"].query([cx, cy])
            dd = dijkstra(g["G"], directed=False, indices=[cn])[0]
            mv = vv == v
            b4[mv] = s_d[mv] + dd[nn[mv]]
            bay[mv] = np.hypot(xy[mv, 0] - cx, xy[mv, 1] - cy)
        out["B4__di_trung_tam_m"] = b4
        out["B6__quanh_co_trung_tam"] = b4 / np.maximum(bay, 50)
        # B5: số POI trong 800 m theo mạng (theo ô 3 km, đồ thị con + 1,1 km)
        cnt = np.bincount(pn[pn >= 0], minlength=g["N"]).astype(float)
        out["B5__n_poi_800m_di"] = ban_kinh(g, nn, xy, 800, lambda D, sub: (np.isfinite(D) * cnt[sub][None, :]).sum(1), ts)[0]
        for k, v in out.items():
            cols.setdefault(k, np.full(len(d), np.nan))[m] = v
        st.setdefault("giay_tinh", {})[lt] = round(time.time() - ts)
        log(f"  [B] {lt}: xong ({time.time() - ts:.0f} s)")
        if time.time() - ts > GIAY_TOI_DA:
            st["qua_nang"] = st.get("qua_nang", []) + [f"B ({lt})"]
        del g
    F = pd.DataFrame(cols).replace([np.inf, -np.inf], np.nan)
    return F


def ban_kinh(g, nn, xy, limit, *fs_ts, o_km=3000, batch=128):
    """Với từng nút nguồn duy nhất trong nn: Dijkstra giới hạn `limit` m trên đồ thị con (ô o_km + limit·1,1).
    fs: các hàm nhận ma trận khoảng cách D (b × n_con, inf ngoài giới hạn) và chỉ số nút con → giá trị mỗi nguồn. Trả list mảng theo tin."""
    *fs, ts = fs_ts
    un, inv = np.unique(nn, return_inverse=True)
    ux, uy = g["x"][un], g["y"][un]
    res = [np.full(len(un), np.nan) for _ in fs]
    tx = np.floor(ux / o_km).astype(int); ty = np.floor(uy / o_km).astype(int)
    tiles = pd.DataFrame({"tx": tx, "ty": ty}).groupby(["tx", "ty"]).indices
    pad = limit * 1.1
    for (a, b), ids in tiles.items():
        if time.time() - ts > GIAY_TOI_DA:
            raise TimeoutError("quá 60 phút")
        x0, y0 = a * o_km - pad, b * o_km - pad
        sub = np.where((g["x"] >= x0) & (g["x"] <= x0 + o_km + 2 * pad) & (g["y"] >= y0) & (g["y"] <= y0 + o_km + 2 * pad))[0]
        loc = {v: i for i, v in enumerate(sub)}
        H = g["G"][sub][:, sub]
        srcl = np.array([loc[v] for v in un[ids]])
        for s in range(0, len(ids), batch):
            D = dijkstra(H, directed=False, indices=srcl[s:s + batch], limit=limit)
            for j, f in enumerate(fs):
                res[j][ids[s:s + batch]] = f(D, sub)
    return [r[inv] for r in res]


def nhom_C(st):
    cols = {}
    for lt in sorted(d.lanh_tho.unique()):
        ts = time.time(); g = do_thi(lt); m = g["m"]; xy = XY[m]
        s_d, nn = g["tree"].query(xy)
        out = {}
        def clo(r):
            def f(D, sub):
                W = np.where(D <= r, D, 0); n = (D <= r).sum(1)
                return np.where(W.sum(1) > 0, (n - 1) / np.maximum(W.sum(1), 1e-9) * 1000, 0)
            return f
        try:
            c1, c2 = ban_kinh(g, nn, xy, 1000, clo(500), clo(1000), ts)
            out["C1__closeness_500m"] = c1; out["C2__closeness_1000m"] = c2
        except TimeoutError:
            st["qua_nang"] = st.get("qua_nang", []) + [f"C1, C2 ({lt})"]
        # C3: betweenness xấp xỉ, nguồn lấy mẫu (seed 42), bán kính 1.000 m, cây đường ngắn nhất
        try:
            out["C3__betweenness_1000m"] = betweenness(g, nn, ts)
        except TimeoutError:
            st["qua_nang"] = st.get("qua_nang", []) + [f"C3 ({lt})"]
        k3 = g["deg"] >= 3; k1 = g["deg"] == 1
        out["C4__mat_do_giao_lo_300m"] = cKDTree(np.c_[g["x"][k3], g["y"][k3]]).query_ball_point(xy, 300, return_length=True)
        out["C5__mat_do_ngo_cut_300m"] = cKDTree(np.c_[g["x"][k1], g["y"][k1]]).query_ball_point(xy, 300, return_length=True)
        for k, v in out.items():
            cols.setdefault(k, np.full(len(d), np.nan))[m] = v
        st.setdefault("giay_tinh", {})[lt] = round(time.time() - ts)
        log(f"  [C] {lt}: xong ({time.time() - ts:.0f} s)")
        del g
    return pd.DataFrame(cols)


def betweenness(g, nn, ts, limit=1000, toi_da_nguon=4000, o_km=3000):
    un = np.unique(nn)
    # nút lõi: nút trong ô 3 km có tin; lấy mẫu nguồn trong đó
    tx = np.floor(g["x"] / o_km).astype(int); ty = np.floor(g["y"] / o_km).astype(int)
    o_tin = set(zip(np.floor(g["x"][un] / o_km).astype(int), np.floor(g["y"][un] / o_km).astype(int)))
    loi = np.array([(a, b) in o_tin for a, b in zip(tx, ty)])
    cand = np.where(loi)[0]
    rng = np.random.default_rng(SEED)
    src = np.sort(rng.choice(cand, min(toi_da_nguon, len(cand)), replace=False))
    bc = np.zeros(g["N"])
    tiles = pd.DataFrame({"tx": tx[src], "ty": ty[src]}).groupby(["tx", "ty"]).indices
    pad = limit * 1.1
    for (a, b), ids in tiles.items():
        if time.time() - ts > GIAY_TOI_DA:
            raise TimeoutError
        x0, y0 = a * o_km - pad, b * o_km - pad
        sub = np.where((g["x"] >= x0) & (g["x"] <= x0 + o_km + 2 * pad) & (g["y"] >= y0) & (g["y"] <= y0 + o_km + 2 * pad))[0]
        loc = np.full(g["N"], -1); loc[sub] = np.arange(len(sub))
        H = g["G"][sub][:, sub]
        for s in range(0, len(ids), 64):
            D, PR = dijkstra(H, directed=False, indices=loc[src[ids[s:s + 64]]], limit=limit, return_predecessors=True)
            for r in range(D.shape[0]):
                reach = np.where(np.isfinite(D[r]))[0]
                o = reach[np.argsort(-D[r][reach])]
                c = np.ones(len(sub)); pr = PR[r]
                for v in o:
                    q = pr[v]
                    if q >= 0:
                        c[q] += c[v]
                bc[sub[o]] += c[o] - 1
    return bc[nn] * (g["N"] / max(len(src), 1)) / 1e3


HAM = {"G": nhom_G, "D": nhom_D, "E": nhom_E, "A": nhom_A, "B": nhom_B, "C": nhom_C}
for nh in NHOM:
    f = f"{GOC_DL}q2_{nh}{SUF}.parquet"
    if os.path.exists(f):
        log(f"Nhóm {nh}: đã có, bỏ qua"); continue
    st = {"nhom": nh, "bat_dau": time.strftime("%Y-%m-%d %H:%M:%S")}
    ts = time.time()
    try:
        psutil.virtual_memory()
        F = HAM[nh](st)
        F.insert(0, "listing_id", d.listing_id.values)
        ghi_pq(F, f)
        st |= {"trang_thai": "xong", "giay": round(time.time() - ts), "cot": [c for c in F.columns if c != "listing_id"],
               "ti_le_thieu": {c: round(float(F[c].isna().mean()), 4) for c in F.columns if c != "listing_id"}}
        log(f"Nhóm {nh}: xong {F.shape[1] - 1} cột ({time.time() - ts:.0f} s); tỉ lệ thiếu lớn nhất {max(st['ti_le_thieu'].values()):.3f}; "
            f"quá nặng: {st.get('qua_nang', [])}")
    except Exception:
        st |= {"trang_thai": "loi", "loi": traceback.format_exc()[-3000:]}
        log(f"LỖI nhóm {nh}:\n{st['loi']}")
    st["ket_thuc"] = time.strftime("%Y-%m-%d %H:%M:%S")
    trang_thai_ghi(nh, st)
log(f"q2 đặc trưng xong {time.time() - t0:.0f} s")
