# geo_t: hằng số và hàm chung (giao việc docs/giao_viec/20261207_geo_t.md; decision_log điểm 478).
# Google Open Buildings v3 (CC BY 4.0 / ODbL). Bộ Kaggle: KHÔNG đọc Description và 4 cột người đăng. Không in dữ liệu từng tin.
import sys, os, json, time
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/kaggle"); sys.path.insert(0, "src/tools")
import numpy as np, pandas as pd

GOC_T = "data/interim/geo_t/"
TAI = "data/external/open_buildings/"
RES = "results/geo/"
URL = "https://storage.googleapis.com/open-buildings-data/v3/polygons_s2_level_4_gzip/{o}_buildings.csv.gz"
BK = 150.0                       # m, bán kính giữ công trình quanh tin
TRAN_GB, DIA_TRONG_GB = 20.0, 5.0          # giao việc T0 (sửa): trần tổng 20 GB, tải vào D:/geo_tam rồi E:/geo_tam, ổ C cuối cùng
NOI_TAI = ["D:/geo_tam/open_buildings", "E:/geo_tam/open_buildings", TAI.rstrip("/")]
NHOM = list("ABCDEFG")
for d in (GOC_T, TAI):
    os.makedirs(d, exist_ok=True)


def tim_file(o, part=False):
    """Đường dẫn file csv.gz (hoặc .part) của ô o ở một trong các nơi tải; không có → None."""
    for d in NOI_TAI:
        f = f"{d}/{o}_buildings.csv.gz" + (".part" if part else "")
        if os.path.exists(f):
            return f
    return None


class Log:
    def __init__(s, f):
        s.f = open(f, "a", encoding="utf-8")
    def __call__(s, *a):
        m = " ".join(str(x) for x in a)
        print(m, flush=True); s.f.write(m + "\n"); s.f.flush()


def ghi_pq(df, f):
    df.to_parquet(f + ".tmp.parquet"); os.replace(f + ".tmp.parquet", f)


def ghi_json(d, f):
    with open(f + ".tmp", "w", encoding="utf-8") as g:
        json.dump(d, g, ensure_ascii=False, indent=1)
    os.replace(f + ".tmp", f)


def doc_json(f, md=None):
    try:
        return json.load(open(f, encoding="utf-8"))
    except Exception:
        return {} if md is None else md


# ---------- S2: mã ô cấp 4 (tự cài, không cần thư viện) ----------
_IJ2POS = [[0, 1, 3, 2], [0, 3, 1, 2], [2, 3, 1, 0], [2, 1, 3, 0]]
_POS2ORI = [1, 0, 0, 3]


def s2_cap4(lon, lat):
    """Mã (token) ô S2 cấp 4 cho mảng kinh độ, vĩ độ (độ). Trả mảng chuỗi 3 ký tự hex."""
    lon = np.radians(np.asarray(lon, float)); lat = np.radians(np.asarray(lat, float))
    x = np.cos(lat) * np.cos(lon); y = np.cos(lat) * np.sin(lon); z = np.sin(lat)
    P = np.c_[x, y, z]; ax = np.abs(P).argmax(1)
    face = np.where(P[np.arange(len(P)), ax] < 0, ax + 3, ax)
    u = np.empty(len(P)); v = np.empty(len(P))
    for f, (fu, fv) in enumerate([(lambda: y / x, lambda: z / x), (lambda: -x / y, lambda: z / y), (lambda: -x / z, lambda: -y / z),
                                  (lambda: z / x, lambda: y / x), (lambda: z / y, lambda: -x / y), (lambda: -y / z, lambda: -x / z)]):
        m = face == f
        if m.any():
            with np.errstate(all="ignore"):
                u[m] = fu()[m]; v[m] = fv()[m]
    st = lambda w: np.where(w >= 0, 0.5 * np.sqrt(1 + 3 * np.abs(w)), 1 - 0.5 * np.sqrt(1 + 3 * np.abs(w)))
    i = np.clip((st(u) * 16).astype(int), 0, 15); j = np.clip((st(v) * 16).astype(int), 0, 15)
    out = []
    for f, a, b in zip(face, i, j):
        ori = f & 1; pos = 0
        for k in (3, 2, 1, 0):
            p = _IJ2POS[ori][(((a >> k) & 1) << 1) | ((b >> k) & 1)]
            pos = (pos << 2) | p; ori ^= _POS2ORI[p]
        out.append(f"{(int(f) << 9) | (pos << 1) | 1:03x}")
    return np.array(out)


def lonlat(X, Y):
    from pyproj import Transformer
    lo, la = Transformer.from_crs(32648, 4326, always_xy=True).transform(np.asarray(X, float), np.asarray(Y, float))
    return np.asarray(lo), np.asarray(la)


def khung_epp(b):
    """E++ họ B (như geo_q/geo_s): BASE B + vùng + OSM E + vi mô hẻm + 24 cột G, E, C. Trả X, y, COLS (chưa gồm te_phuong)."""
    import q_mo_hinh as M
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
    return X, y, M.BASE["B"] + EP + st_c


def nap_t(b, X):
    """Gắn cột hình thái (data/interim/geo_t/t1_dt.parquet) vào X theo listing_id. Trả {nhóm: cột} (+ "GOI") và bảng đặc trưng."""
    D = pd.read_parquet(GOC_T + "t1_dt.parquet").set_index("listing_id").loc[b.listing_id.values]
    Y = {}
    for g in NHOM:
        Y[g] = [c for c in D.columns if c.startswith(f"T{g}__")]
        for c in Y[g]:
            X[c] = D[c].values.astype(np.float32)
    Y["GOI"] = [c for g in NHOM for c in Y[g]]
    return Y, D


def nap_tin(cot=("listing_id", "X", "Y", "vung", "vung_ma", "tap")):
    """Mọi tin của q_scope (phát triển + kiểm tra cuối mới): CHỈ tọa độ, vùng, tap (và Area khi gọi rõ). Không đọc giá."""
    return pd.read_parquet("data/interim/geo_q/q_scope.parquet", columns=list(cot))
