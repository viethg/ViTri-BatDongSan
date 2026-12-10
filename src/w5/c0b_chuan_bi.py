# w5 Bước 0b (giao việc docs/giao_viec/20261204_w5_b0b.md; decision_log.md điểm 426, 427):
#   (A) gán dự án/khu; (B) tọa độ dự án từ OSM (khớp tên, kiểm quận ≤ 1 km; dự phòng phường/quận theo Kontur);
#   (C) chia 45/40/15 theo nhom_chia, seed 2026, phân tầng tỉnh × V × cỡ; (D) rút 150 tin gán tay từ phần khám phá.
# KHÔNG đo hiệu ứng, KHÔNG tính giá theo nhóm nào, KHÔNG dùng giá để chọn tọa độ hay chia tập. Mọi thứ chạy trong main().
# Chạy từ thư mục gốc:  python src/w5/c0b_chuan_bi.py
import hashlib, math, re, sys, time, unicodedata
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd
from scipy.spatial.distance import pdist
import shapely
from shapely.geometry import MultiPoint

SEED = 2026
TINH_DS = ["Hà Nội", "Hồ Chí Minh"]
KONTUR_TINH = {"Hà Nội": "Thành phố Hà Nội", "Hồ Chí Minh": "Thành phố Hồ Chí Minh"}
PHAN = ["kham_pha", "kiem_chung", "giu_lai"]; MUC = np.array([0.45, 0.40, 0.15])
CRS_M = 32648   # UTM 48N (mét), phủ cả Hà Nội và TP. HCM
PBF = Path("data/external/osm_vin/vietnam-261128.osm.pbf")
KONTUR = Path("data/external/kontur/kontur_boundaries_VN_20230628.gpkg")
F_IN, F_IN_D = Path("data/processed/w5/df_cc_hn_hcm.parquet"), Path("data/processed/w5/df_cc_hn_hcm_nodedup.parquet")
MD5_IN = {F_IN: "bed29976fbdad403e06f68a561eb529e", F_IN_D: "e42c78bf3381ae567adf55a64c174e39"}
F_KHU, MD5_KHU = Path("data/labels/w5/khu_du_an.csv"), "6153468bcc5928c160a20a1cb72e868a"
F_OSM = Path("cache/w5/osm_ten_hn_hcm.parquet")
F_TD, F_TOP = Path("results/w5/c0b_toa_do_du_an.csv"), Path("results/w5/c0b_soat_toa_do_top150.csv")
F_CHIA, F_LOG = Path("results/w5/c0b_chia.csv"), Path("results/w5/log_c0b.txt")
F_OUT, F_OUT_D = Path("data/processed/w5/df_cc_b0b.parquet"), Path("data/processed/w5/df_cc_b0b_nodedup.parquet")
F_MAU, F_MAU_X, F_MAU_ID = Path("data/labels/w5/mau_150_van_ban.csv"), Path("data/labels/w5/mau_50_nguoi_dung_van_ban.xlsx"), Path("data/labels/w5/mau_150_id.csv")
LOG = None

def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

# ---------- chép nguyên src/w5/c0a_pheu_cc.py (từ vin_pham_vi.py dòng 21–28) ----------
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
def bo_dau(x):
    x = unicodedata.normalize("NFD", NFC(x).lower()); return "".join(c for c in x if unicodedata.category(c) != "Mn").replace("đ", "d")
def norm_proj(x):   # chép nguyên vin_dem.py
    x = bo_dau(x)
    x = re.sub(r"\b(khu do thi|kdt|khu dan cu|kdc|khu can ho|can ho|chung cu|du an|toa nha|toa|block|the|khu|da nang|danang|ha noi|hanoi|ho chi minh|hcm|tphcm|sai gon)\b", " ", x)
    return re.sub(r"[^a-z0-9]+", " ", x).strip()
sq = lambda s: re.sub(r"^(Quận|Huyện|Thị xã|Thành phố)\s+", "", NFC(s))       # tên quận bỏ tiền tố
sw = lambda s: re.sub(r"^(Phường|Xã|Thị trấn)\s+", "", NFC(s))                 # tên phường bỏ tiền tố

# =====================================================================================================
# (B1) trích tên OSM từ PBF (pyosmium), lưu cache
# =====================================================================================================
POI = ("amenity", "shop", "tourism", "leisure")
def loai_the(t):
    o = []
    if "building" in t: o.append("building=" + t["building"])
    if t.get("landuse") == "residential": o.append("landuse=residential")
    if t.get("place") in ("neighbourhood", "quarter"): o.append("place=" + t["place"])
    for k in POI:
        if k in t: o.append(k + "=" + t[k])
    return ";".join(o)

def trich_osm(bbs):
    import osmium
    trong = lambda la, lo: any(a <= la <= c and b <= lo <= d for a, b, c, d in bbs)
    class H(osmium.SimpleHandler):
        def __init__(s):
            super().__init__(); s.R = []
        def _them(s, kieu, oid, t, g):
            if not g: return
            la, lo = float(np.mean([p[0] for p in g])), float(np.mean([p[1] for p in g]))
            if trong(la, lo): s.R.append((kieu, oid, t["name"], la, lo, loai_the(t)))
        def node(s, n):
            t = n.tags
            if "name" not in t or not loai_the(t) or not n.location.valid(): return
            s._them("node", n.id, t, [(n.location.lat, n.location.lon)])
        def way(s, w):   # way kín đi qua area(); ở đây chỉ way hở
            t = w.tags
            if "name" not in t or not loai_the(t) or w.is_closed(): return
            try: g = [(nd.location.lat, nd.location.lon) for nd in w.nodes if nd.location.valid()]
            except Exception: return
            s._them("way", w.id, t, g)
        def area(s, a):
            t = a.tags
            if "name" not in t or not loai_the(t): return
            g = []
            try:
                for ring in a.outer_rings():
                    g.extend((nd.lat, nd.lon) for nd in ring if nd.location.valid())
            except Exception: return
            s._them("way" if a.from_way() else "relation", a.orig_id(), t, g)
    t0 = time.time(); h = H(); h.apply_file(str(PBF), locations=True, idx="flex_mem")
    O = pd.DataFrame(h.R, columns=["osm_kieu", "osm_id", "ten", "lat", "lon", "loai_the"])
    say(f"  Đọc PBF xong ({time.time() - t0:.0f} s): {len(O):,} đối tượng có tên")
    return O

# =====================================================================================================
# (D) họ từ khóa cho mẫu làm giàu (regex trên tiêu đề + mô tả, NFC, chữ thường)
# =====================================================================================================
# tầng / mã căn: chép nguyên src/w4/cc_regex_v2.py (TANG, MA_CAN, tang_so)
TANG = re.compile(r"(?:tầng|lầu)\s*(?:số\s*)?[:\-]?\s*(\d{1,2})a?\b")
MA_CAN = re.compile(r"(?<![\w])[a-z]{1,2}\d?\s*[-.]\s*(\d{1,2})a?\s*[-.]\s*\d{2}a?(?![\w])")
def tang_so(t):
    for m in TANG.finditer(t):
        a, b = m.start(), m.end(); n = int(m.group(1))
        if not 1 <= n <= 60: continue
        if re.match(r"\s*(?:tầng|hầm|nổi|block|tòa|toà|thang|/\s*\d|[-–,]\s*\d|đến|tới)", t[b:b + 12]): continue
        if re.search(r"(?:thi\s*công|xây(?:\s*dựng)?|bê\s*tông|đổ|cất\s*nóc|hoàn\s*thiện)\s*(?:\S+\s*){0,3}$", t[max(0, a - 30):a]): continue
        if re.search(r"(?:từ|các|gồm|cao)\s*$", t[max(0, a - 8):a]): continue
        return n
    for m in MA_CAN.finditer(t):
        n = int(m.group(1))
        if 1 <= n <= 60: return n
    return np.nan
HO = {   # tự viết (mở rộng từ cc_regex_v2.py RX1/R2), theo bảng nhãn docs/w5/NHAN_DAC_DIEM.md
    "can_goc": r"căn\s*góc|(?:hai|2|ba|3)\s*mặt\s*thoáng",
    "loai_can_dac_biet": r"studio|duplex|penthouse|thông\s*tầng|dual\s*key|sky\s*villa|shophouse|ki[\s-]?ốt|kiot",
    "loai_hinh": r"nhà\s*ở\s*xã\s*hội|\bnoxh\b|tái\s*định\s*cư|tập\s*thể|\bktt\b|chung\s*cư\s*mini|\bccmn\b|condotel|officetel|50\s*năm",
    "so_hong_hdmb": r"sổ\s*(?:hồng|đỏ)|đã\s*có\s*sổ|chờ\s*sổ|sắp\s*ra\s*sổ|hđmb|hợp\s*đồng\s*mua\s*bán",
    "uu_dai": r"chiết\s*khấu|ưu\s*đãi|hỗ\s*trợ\s*lãi\s*suất|ân\s*hạn|giãn\s*(?:tiến\s*độ|thanh\s*toán)|\bck\s*\d",
    "dang_xay_ban_giao": r"đang\s*xây|dự\s*kiến\s*bàn\s*giao|bàn\s*giao\s*(?:vào\s*)?(?:quý|năm|q\s*\d|tháng)|đã\s*bàn\s*giao|cất\s*nóc",
    "tang_ma_can": "(hàm tang_so của src/w4/cc_regex_v2.py: 'tầng/lầu N' trừ tầng tòa, hầm, tiến độ thi công; hoặc mã căn kiểu a-12-05)",
    "view_doi_tuong": r"(?:view|hướng|nhìn(?:\s*ra)?)\s*(?:trực\s*diện\s*)?(?:biển|sông|hồ|công\s*viên|thành\s*phố|landmark|pháo\s*hoa|nội\s*khu|bể\s*bơi|núi|cầu)",
}
def co_ho(t):
    o = {k: bool(re.search(p, t)) for k, p in HO.items() if k != "tang_ma_can"}
    o["tang_ma_can"] = tang_so(t) == tang_so(t)
    return o
PHONE = re.compile(r"\+?\d(?:[\s.\-]?\d){8,}")
EMAIL = re.compile(r"[\w.+\-]+@[\w\-]+(?:\.[\w\-]+)+")
che = lambda s: EMAIL.sub("[EMAIL]", PHONE.sub("[SĐT]", NFC(s) if isinstance(s, str) else ""))
NHAN = ["tang_so", "tang_nhom", "view", "can_goc", "loai_can", "noi_that", "so_hong", "nguoi_dang", "uu_dai", "chiet_khau_pct",
        "loai_hinh", "tinh_trang", "nam_ban_giao", "ghi_chu"]

def doc_bang_nhan():
    """Đọc bảng giá trị nhãn từ docs/w5/NHAN_DAC_DIEM.md (cột | giá trị | cách gán)."""
    rows = {}
    for line in open("docs/w5/NHAN_DAC_DIEM.md", encoding="utf-8"):
        m = re.match(r"^\|\s*`(\w+)`\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*$", line)
        if m: rows[m.group(1)] = (m.group(2), m.group(3))
    return rows

# =====================================================================================================
def main():
    global LOG
    for p in [F_OSM.parent, F_TD.parent, F_OUT.parent]: p.mkdir(parents=True, exist_ok=True)
    LOG = open(F_LOG, "w", encoding="utf-8")
    say(f"===== w5 Bước 0b: gán dự án, tọa độ dự án, chia 45/40/15, mẫu gán tay ({time.strftime('%Y-%m-%d %H:%M')}) =====")
    for p, h in list(MD5_IN.items()) + [(F_KHU, MD5_KHU)]:
        m = md5(p); say(f"  đầu vào {p.as_posix()}: md5 {m} {'(khớp)' if m == h else '(LỆCH ' + h + ')'}"); assert m == h

    # ---------------- (A) gán dự án ----------------
    say("\n--- (A) Gán dự án và khu ---")
    S = pd.read_parquet(F_IN)
    K = pd.read_csv(F_KHU, encoding="utf-8-sig", keep_default_na=False)
    assert not K.duplicated(["tinh", "du_an_tin"]).any()
    say(f"  khu_du_an.csv: {len(K):,} dòng; {K.groupby('tinh').du_an.nunique().to_dict()} dự án; {K.groupby('tinh').khu.nunique().to_dict()} khu")
    S = S.merge(K[["tinh", "du_an_tin", "du_an", "khu"]], on=["tinh", "du_an_tin"], how="left", validate="many_to_one")
    co = S.du_an_tin != ""
    thieu = int((co & S.du_an.isna()).sum())
    say(f"  tin có du_an_tin: {int(co.sum()):,}; nối được {int((co & S.du_an.notna()).sum()):,}; thiếu {thieu} → {'ĐẠT' if thieu == 0 else 'KHÔNG ĐẠT'}")
    assert thieu == 0
    S.loc[~co, "du_an"] = ""; S.loc[~co, "khu"] = ""
    assert S.don_vi_tin[~co].str.startswith("dv:").all()
    # don_vi_tin của tin không dự án đã có tiền tố "dv:" (c0a) → nhom_chia = don_vi_tin (không lặp "dv:dv:")
    S["nhom_chia"] = np.where(co, S.tinh + "||" + S.khu, S.don_vi_tin)
    nt = S.groupby("nhom_chia").tinh.nunique()
    say(f"  nhom_chia: {S.nhom_chia.nunique():,} nhóm (có dự án {S.nhom_chia[co].nunique():,}; không dự án {S.nhom_chia[~co].nunique():,}, {int((~co).sum()):,} tin); nhóm nằm ở 2 tỉnh: {int((nt > 1).sum())}")
    assert (nt == 1).all()

    # ---------------- (B) tọa độ dự án ----------------
    say("\n--- (B) Tọa độ dự án ---")
    KB = gpd.read_file(KONTUR)
    rp = KB.geometry.representative_point()
    QUAN, PHUONG, BBS = {}, {}, []
    for t in TINH_DS:
        poly = KB[(KB.admin_level == 4) & (KB.name == KONTUR_TINH[t])].geometry.iloc[0]
        a, b, c, d = poly.bounds; BBS.append((b - 0.01, a - 0.01, d + 0.01, c + 0.01))   # (lat_min, lon_min, lat_max, lon_max)
        ins = rp.within(poly)
        dq = KB[ins & (KB.admin_level == 7) & KB.name.notna()].copy(); dq["q"] = dq.name.map(sq)
        dw = KB[ins & (KB.admin_level == 10) & KB.name.notna()].copy(); dw["w"] = dw.name.map(sw)
        wp = dw.copy(); wp["geometry"] = rp[wp.index]
        wp = gpd.sjoin(wp, dq[["q", "geometry"]], predicate="within", how="left")
        dw["q"] = wp.groupby(level=0).q.first().reindex(dw.index).values
        dq_m, dw_m = dq.to_crs(CRS_M), dw.to_crs(CRS_M)
        for q, g in zip(dq_m.q, dq_m.geometry): QUAN[(t, q)] = g
        for q, w, g in zip(dw_m.q, dw_m.w, dw_m.geometry):
            if isinstance(q, str): PHUONG[(t, q, w)] = g
        say(f"  Kontur {t}: {len(dq)} quận/huyện, {len(dw)} phường/xã (gán quận được {int(dw.q.notna().sum())}); khung lat {BBS[-1][0]:.2f}–{BBS[-1][2]:.2f}, lon {BBS[-1][1]:.2f}–{BBS[-1][3]:.2f}")
    to_ll = lambda geoms: gpd.GeoSeries(geoms, crs=CRS_M).to_crs(4326)

    if F_OSM.exists():
        O = pd.read_parquet(F_OSM); say(f"  Dùng cache {F_OSM.as_posix()} (md5 {md5(F_OSM)}): {len(O):,} đối tượng")
    else:
        say(f"  Trích PBF {PBF.as_posix()} (md5 kiểm ở src/vin/vin_osm_pbf.py: 71d560aa2fc71e87908af6272b571be6)")
        O = trich_osm(BBS)
        O["ten_chuan"] = O.ten.map(norm_proj)
        O.to_parquet(F_OSM, index=False)
        say(f"  Ghi {F_OSM.as_posix()} (md5 {md5(F_OSM)})")
    say("  Loại thẻ chính (thẻ đầu): " + "; ".join(f"{k} {v:,}" for k, v in O.loai_the.str.split(";").str[0].str.split("=").str[0].value_counts().items()))
    O = O[O.ten_chuan != ""].reset_index(drop=True)
    say(f"  Tên OSM sau chuẩn hóa khác rỗng: {len(O):,} đối tượng, {O.ten_chuan.nunique():,} tên")
    O_m = gpd.GeoSeries(gpd.points_from_xy(O.lon, O.lat), crs=4326).to_crs(CRS_M)
    OX, OY = O_m.x.values, O_m.y.values
    TEN = {k: np.asarray(v) for k, v in O.groupby("ten_chuan").indices.items()}
    POST = defaultdict(set)
    for u in TEN:
        for w in set(u.split()): POST[w].add(u)

    def ung_vien(p):
        toks = p.split(); part = set()
        if len(toks) >= 2:
            sets = [POST.get(w) for w in toks]
            if all(sets):
                for u in set.intersection(*sorted(sets, key=len)):
                    if u != p and f" {p} " in f" {u} ": part.add(u)
        for i in range(len(toks)):
            for j in range(i + 2, len(toks) + 1):
                s = " ".join(toks[i:j])
                if s != p and s in TEN: part.add(s)
        return TEN.get(p, np.array([], dtype=int)), (np.concatenate([TEN[u] for u in sorted(part)]) if part else np.array([], dtype=int))

    # dự án: tỉnh, quận chính, phường chính, số tin (từ bản sau luật C)
    P = S[S.du_an != ""].copy()
    P["q"] = P.district_name.fillna("").map(sq); P["w"] = P.ward_name.fillna("").map(sw)
    mode = lambda s: Counter(s).most_common(1)[0][0]
    D = P.groupby(["tinh", "du_an"]).agg(so_tin=("id", "size"), quan_chinh=("q", mode)).reset_index()
    pw = P.groupby(["tinh", "du_an"]).apply(lambda g: mode(list(zip(g.q, g.w))), include_groups=False)
    D["phuong_chinh"] = [pw[(t, a)][1] for t, a in zip(D.tinh, D.du_an)]
    D["quan_phuong"] = [pw[(t, a)][0] for t, a in zip(D.tinh, D.du_an)]
    lech_q = int((D.quan_phuong != D.quan_chinh).sum())
    kq = K.groupby(["tinh", "du_an"]).quan_chinh.agg(lambda s: Counter(s).most_common(1)[0][0]).map(sq)
    lech_csv = int(sum(kq.get((t, a)) != q for t, a, q in zip(D.tinh, D.du_an, D.quan_chinh)))
    say(f"  Dự án: {len(D):,} (Hà Nội {int((D.tinh == 'Hà Nội').sum()):,}; TP. HCM {int((D.tinh == 'Hồ Chí Minh').sum()):,}); "
        f"quận chính tính lại khác quan_chinh của khu_du_an.csv: {lech_csv}; quận của cặp (quận, phường) chính khác quận chính: {lech_q}")
    thieu_q = [(t, q) for t, q in set(zip(D.tinh, D.quan_chinh)) if (t, q) not in QUAN]
    say(f"  Quận chính không có đa giác Kontur: {len(thieu_q)} {thieu_q[:10]}")

    rows = []
    for t, a, q in zip(D.tinh, D.du_an, D.quan_chinh):
        poly = QUAN.get((t, q))
        r = dict(tinh=t, du_an=a, lat=np.nan, lon=np.nan, nguon_toa_do="", ten_osm_khop="", loai_the_osm="", so_ung_vien=0, mo_ho=False, so_ung_vien_truoc_loc=0)
        ex, pa = ung_vien(a)
        for muc, idx in [("osm_ten", ex), ("osm_mot_phan", pa)]:
            if len(idx) == 0: continue
            idx = np.unique(idx)
            r["so_ung_vien_truoc_loc"] = len(idx)
            if poly is None: continue
            dqm = shapely.distance(poly, O_m.values[idx])
            ok = idx[dqm <= 1000]
            if len(ok) == 0: continue
            xy = np.c_[OX[ok], OY[ok]]
            if len(ok) > 1:
                hull = MultiPoint([tuple(p) for p in np.unique(xy, axis=0)]).convex_hull
                cc = np.asarray(hull.exterior.coords if hull.geom_type == "Polygon" else hull.coords)
                spread = pdist(cc).max() if len(cc) > 1 else 0.0
            else: spread = 0.0
            r["so_ung_vien"] = len(ok)
            r["ten_osm_khop"] = "; ".join(f"{n} ({c})" for n, c in Counter(O.ten.values[ok]).most_common(3))
            r["loai_the_osm"] = Counter(O.loai_the.values[ok]).most_common(1)[0][0]
            if spread <= 1000:
                r.update(lat=float(np.median(O.lat.values[ok])), lon=float(np.median(O.lon.values[ok])), nguon_toa_do=muc)
            else:
                r.update(mo_ho=True, ten_osm_khop=f"[mơ hồ {muc}, trải {spread / 1000:.1f} km] " + r["ten_osm_khop"])
            break
        rows.append(r)
    T = D.merge(pd.DataFrame(rows), on=["tinh", "du_an"])
    # dự phòng: trung vị dự án đã khớp OSM cùng phường chính → tâm phường (Kontur) → tâm quận (Kontur)
    khop = T[T.nguon_toa_do.isin(["osm_ten", "osm_mot_phan"])]
    tam_pda = khop.groupby(["tinh", "quan_phuong", "phuong_chinh"]).agg(lat=("lat", "median"), lon=("lon", "median"))
    kp = list(PHUONG); tp = to_ll([PHUONG[k].centroid for k in kp]); TAM_P = {k: (g.y, g.x) for k, g in zip(kp, tp)}
    kq_ = list(QUAN); tq = to_ll([QUAN[k].centroid for k in kq_]); TAM_Q = {k: (g.y, g.x) for k, g in zip(kq_, tq)}
    for i in T.index[T.nguon_toa_do == ""]:
        t, q, w = T.at[i, "tinh"], T.at[i, "quan_phuong"], T.at[i, "phuong_chinh"]
        if (t, q, w) in tam_pda.index:
            T.loc[i, ["lat", "lon", "nguon_toa_do"]] = [*tam_pda.loc[(t, q, w)].values, "tam_phuong_du_an"]
        elif (t, q, w) in TAM_P:
            T.loc[i, ["lat", "lon", "nguon_toa_do"]] = [*TAM_P[(t, q, w)], "tam_phuong"]
        elif (t, T.at[i, "quan_chinh"]) in TAM_Q:
            T.loc[i, ["lat", "lon", "nguon_toa_do"]] = [*TAM_Q[(t, T.at[i, "quan_chinh"])], "tam_quan"]
    assert (T.nguon_toa_do != "").all()
    pts = gpd.GeoSeries(gpd.points_from_xy(T.lon, T.lat), crs=4326).to_crs(CRS_M)
    T["kc_toi_quan_m"] = [round(QUAN[(t, q)].distance(g), 1) if (t, q) in QUAN else np.nan for t, q, g in zip(T.tinh, T.quan_chinh, pts)]
    T = T.sort_values(["so_tin", "tinh", "du_an"], ascending=[False, True, True]).reset_index(drop=True)
    cot = ["du_an", "tinh", "lat", "lon", "nguon_toa_do", "ten_osm_khop", "loai_the_osm", "so_ung_vien", "kc_toi_quan_m",
           "mo_ho", "so_ung_vien_truoc_loc", "so_tin", "quan_chinh", "phuong_chinh"]
    T[cot].to_csv(F_TD, index=False, encoding="utf-8-sig")
    T.head(150)[["du_an", "tinh", "quan_chinh", "so_tin", "nguon_toa_do", "ten_osm_khop", "loai_the_osm", "so_ung_vien", "mo_ho", "lat", "lon"]].to_csv(F_TOP, index=False, encoding="utf-8-sig")
    NG = ["osm_ten", "osm_mot_phan", "tam_phuong_du_an", "tam_phuong", "tam_quan"]
    for t in TINH_DS:
        x = T[T.tinh == t]; nd, nt_ = len(x), x.so_tin.sum()
        say(f"  {t}: {nd:,} dự án, {nt_:,} tin có dự án")
        for g in NG:
            m = x.nguon_toa_do == g
            say(f"    {g:17s}: {int(m.sum()):5,} dự án ({m.mean():6.1%}); {int(x.so_tin[m].sum()):7,} tin ({x.so_tin[m].sum() / nt_:6.1%})")
        mo = x.mo_ho
        say(f"    mơ hồ (không nhận OSM): {int(mo.sum()):,} dự án, {int(x.so_tin[mo].sum()):,} tin; OSM có tên trùng nhưng trượt kiểm quận: "
            f"{int(((x.so_ung_vien_truoc_loc > 0) & (x.so_ung_vien == 0)).sum()):,} dự án")
        osm = x.nguon_toa_do.isin(NG[:2])
        say(f"    khớp OSM (osm_ten + osm_mot_phan): {osm.mean():.1%} dự án, {x.so_tin[osm].sum() / nt_:.1%} tin; trong top 150 dự án của tỉnh: {osm[:150].mean():.1%}")
    say(f"  Ghi {F_TD.as_posix()} ({len(T):,} dòng), {F_TOP.as_posix()} (150 dòng)")

    # ---------------- (C) chia tập (bản sửa: docs/giao_viec/20261204_w5_b0b_sua.md mục 1 + mục 5 sửa lần 2; decision_log.md điểm 428) ----------------
    say("\n--- (C) Chia 45/40/15 theo nhom_chia, mục tiêu theo số tin (bản sửa 20261204_w5_b0b_sua.md) ---")
    say("  Nhóm V (sửa lần 2, mục 5): rút ngẫu nhiên các cách gán (seed 2026), giữ cách đạt ±3 điểm % ở Hà Nội × V và ở từng tỉnh (giả định không V đúng 45/40/15) (V gộp và TP. HCM × V chỉ báo), chọn đều một cách.")
    say("  Nhóm không V: tầng tỉnh × cỡ, gán tham lam (seed 2026 + k; k tăng tới khi từng tỉnh và từng tỉnh × không V đạt ±3 điểm %, tối đa 100).")
    Kt = K.sort_values(["so_tin", "du_an_tin"], ascending=[False, True]).drop_duplicates(["tinh", "khu"])
    VK = {(t, k): v >= 0.5 for t, k, v in zip(Kt.tinh, Kt.khu, Kt.ty_le_la_V)}
    G = S.groupby("nhom_chia").agg(tinh=("tinh", "first"), khu=("khu", "first"), n=("id", "size"), la_V=("la_V", "mean")).reset_index()
    G["V"] = [VK[(t, k)] if k != "" else lv >= 0.5 for t, k, lv in zip(G.tinh, G.khu, G.la_V)]
    G["co"] = np.where(G.n >= 200, "≥200", np.where(G.n >= 30, "30–199", "<30"))
    say(f"  V của nhóm không dự án: la_V ≥ 0,5 trong nhóm → {int(G.V[G.khu == ''].sum())} nhóm ({int(G.n[(G.khu == '') & G.V].sum())} tin)")
    G["phan"] = ""
    lech = lambda s_, N: np.abs(s_ / N - MUC).max(axis=-1)
    # --- nhóm V ---
    GV = G[G.V].sort_values(["tinh", "n", "nhom_chia"], ascending=[True, False, True])
    nV = GV.n.values.astype(float); hnV = (GV.tinh == "Hà Nội").values
    NV, NHV = nV.sum(), nV[hnV].sum()
    so_cach = 3 ** len(GV)
    say(f"  Nhóm V: {len(GV)} nhóm (Hà Nội {int(hnV.sum())}, TP. HCM {int((~hnV).sum())}), {int(NV):,} tin; số cách gán 3^{len(GV)} = {so_cach:,}")
    rng = np.random.default_rng(SEED)
    if so_cach <= 3 ** 16:
        A = np.array(np.unravel_index(np.arange(so_cach), [3] * len(GV))).T.astype(np.int8); cach = "duyệt hết"
    else:
        A = rng.integers(0, 3, size=(2_000_000, len(GV)), dtype=np.int8); cach = "rút ngẫu nhiên"
    # Lọc (người dùng duyệt 04/12, sau lần chạy rơi vào cách làm tỉnh TP. HCM vượt ngưỡng): Hà Nội × V ±3 VÀ từng tỉnh ±3,
    # tỉnh tính với giả định phần không V của tỉnh đúng 45/40/15; sau đó vẫn kiểm thật mọi ngưỡng.
    NT = {t: G.n[G.tinh == t].sum() for t in TINH_DS}; NTk = {t: G.n[(G.tinh == t) & ~G.V].sum() for t in TINH_DS}
    dat, nH = [], 0
    for c0 in range(0, len(A), 250_000):
        B = A[c0:c0 + 250_000]
        sH = np.stack([(B == j) @ (nV * hnV) for j in range(3)], axis=1)
        sC = np.stack([(B == j) @ (nV * ~hnV) for j in range(3)], axis=1)
        okH = lech(sH, NHV) <= 0.03; nH += int(okH.sum())
        okT = (lech(sH + MUC * NTk["Hà Nội"], NT["Hà Nội"]) <= 0.03) & (lech(sC + MUC * NTk["Hồ Chí Minh"], NT["Hồ Chí Minh"]) <= 0.03)
        dat.append(B[okH & okT])
    dat = np.unique(np.concatenate(dat), axis=0)
    say(f"  Cách gán đã xét ({cach}): {len(A):,}; đạt Hà Nội × V: {nH:,} lượt; đạt Hà Nội × V và từng tỉnh (không V giả định đúng mục tiêu): {len(dat):,} cách (khác nhau)")
    assert len(dat) > 0
    a = dat[rng.integers(len(dat))]; del A
    G.loc[GV.index, "phan"] = [PHAN[j] for j in a]
    for ten, m in [("V gộp (chỉ báo)", np.ones(len(GV), bool)), ("Hà Nội × V", hnV), ("TP. HCM × V (chỉ báo)", ~hnV)]:
        s_ = np.array([nV[m & (a == j)].sum() for j in range(3)])
        say(f"    {ten}: " + ", ".join(f"{p} {x / s_.sum():.1%}" for p, x in zip(PHAN, s_)))
    # --- nhóm không V ---
    GN = G[~G.V].sort_values("nhom_chia")
    for k in range(0, 101):
        rng_k = np.random.default_rng(SEED + k); ph = pd.Series("", index=GN.index)
        for (t, c), g in GN.groupby(["tinh", "co"], sort=True):
            idx = g.index.values[rng_k.permutation(len(g))]
            N = g.n.sum(); da = np.zeros(3)
            for i in idx:
                j = int(np.argmax(MUC * N - da)); ph[i] = PHAN[j]; da[j] += G.at[i, "n"]
        G.loc[GN.index, "phan"] = ph
        ok_k = True
        for t in TINH_DS:
            for m in [G.tinh == t, (G.tinh == t) & ~G.V]:
                s_ = np.array([G.n[m & (G.phan == p)].sum() for p in PHAN]); ok_k &= lech(s_, s_.sum()) <= 0.03
        if ok_k: break
    assert ok_k, "không đạt sau 100 lần"
    say(f"  Nhóm không V: đạt ở k = {k} (hạt giống {SEED + k})")
    for (t, c), g in GN.groupby(["tinh", "co"], sort=True):
        N = g.n.sum(); say(f"    tầng {t} | không V | {c}: {len(g):,} nhóm, {N:,} tin → " + ", ".join(f"{p} {G.n[g.index][G.phan[g.index] == p].sum() / N:.1%}" for p in PHAN))
    S = S.merge(G[["nhom_chia", "phan"]], on="nhom_chia", how="left")
    S["V_nhom"] = S.nhom_chia.map(G.set_index("nhom_chia").V)
    assert S.phan.isin(PHAN).all() and (S.groupby("nhom_chia").phan.nunique() == 1).all()
    say("  Kiểm: mỗi nhom_chia thuộc đúng một phần → ĐẠT")
    ok_all = True
    def bang(mask_ten, mask, kiem):
        nonlocal ok_all
        x = S[mask]; n = len(x)
        parts = []
        for p, m in zip(PHAN, MUC):
            y = x[x.phan == p]; ty = len(y) / n
            ok = abs(ty - m) <= 0.03
            if kiem: ok_all &= ok
            nda = len(set(zip(y.tinh[y.du_an != ""], y.du_an[y.du_an != ""])))
            parts.append(f"{p} {len(y):,} tin ({ty:.1%}{'' if ok else (' LỆCH' if kiem else ' lệch, không xét')}), {y.nhom_chia.nunique():,} nhóm, {nda:,} dự án")
        say(f"  {mask_ten:30s} [{n:,} tin]: " + " | ".join(parts))
    say("  Bảng phần × tỉnh × V (xét ngưỡng: từng tỉnh; từng tỉnh × không V; Hà Nội × V):")
    bang("Tổng", S.tinh.notna(), False)
    for t in TINH_DS: bang(t, S.tinh == t, True)
    bang("V gộp hai tỉnh (chỉ báo)", S.V_nhom, False)
    bang("không V gộp (chỉ báo)", ~S.V_nhom, False)
    bang("Hà Nội × V", (S.tinh == "Hà Nội") & S.V_nhom, True)
    bang("Hà Nội × không V", (S.tinh == "Hà Nội") & ~S.V_nhom, True)
    bang("Hồ Chí Minh × V (chỉ báo)", (S.tinh == "Hồ Chí Minh") & S.V_nhom, False)
    bang("Hồ Chí Minh × không V", (S.tinh == "Hồ Chí Minh") & ~S.V_nhom, True)
    say(f"  Tỉ lệ theo tin trong ±3 điểm % ở các mức xét → {'ĐẠT' if ok_all else 'KHÔNG ĐẠT'}")
    assert ok_all
    C = S[["id", "tinh", "du_an", "khu", "nhom_chia", "phan"]]
    C.to_csv(F_CHIA, index=False, encoding="utf-8-sig")
    S.drop(columns=["V_nhom"]).to_parquet(F_OUT, index=False)
    Dd = pd.read_parquet(F_IN_D)
    Dd = Dd.merge(S[["tinh", "nhom_C", "phan"]], on=["tinh", "nhom_C"], how="left", validate="many_to_one")
    assert Dd.phan.notna().all()
    Dd.to_parquet(F_OUT_D, index=False)
    say(f"  Bản trước khử trùng lặp: {len(Dd):,} tin, nhận phần theo (tinh, nhom_C): " + ", ".join(f"{p} {int((Dd.phan == p).sum()):,}" for p in PHAN))
    del Dd

    # ---------------- (D) mẫu gán tay ----------------
    say("\n--- (D) Mẫu 150 tin gán tay (phần kham_pha, tin có dự án, seed 2026) ---")
    say("  Regex các họ (NFC, chữ thường, tiêu đề + ' . ' + mô tả):")
    for k, p in HO.items(): say(f"    {k}: {p}")
    say(f"  Che SĐT: {PHONE.pattern} → [SĐT]; email: {EMAIL.pattern} → [EMAIL]")
    Q = S[(S.phan == "kham_pha") & (S.du_an != "")].reset_index(drop=True)
    vb = (Q["name"].fillna("").map(NFC) + " . " + Q.description.fillna("").map(NFC)).str.lower()
    F = pd.DataFrame([co_ho(t) for t in vb])
    Q["tang_V"] = Q.tinh + "|" + np.where(Q.V_nhom, "V", "khong_V")
    say(f"  Kho rút: {len(Q):,} tin; theo tầng: " + "; ".join(f"{k} {v:,}" for k, v in Q.tang_V.value_counts().sort_index().items()))
    say("  Tin có từ khóa theo họ (đếm, trên kho rút): " + "; ".join(f"{k} {int(F[k].sum()):,} ({F[k].mean():.1%})" for k in HO))
    rng = np.random.default_rng(SEED)
    # 50 ngẫu nhiên, phân bổ theo tỉ lệ tầng (tối thiểu 3/tầng), phần dư lớn nhất
    cnt = Q.tang_V.value_counts().sort_index(); raw = cnt / cnt.sum() * 50
    alloc = np.maximum(np.floor(raw).astype(int), 3)
    while alloc.sum() < 50: alloc[(raw - alloc).idxmax()] += 1
    while alloc.sum() > 50: alloc[(alloc - raw).idxmax()] -= 1
    chon, nhom = [], []
    for k in cnt.index:
        pool = np.flatnonzero(Q.tang_V.values == k)
        c = rng.choice(pool, alloc[k], replace=False); chon += list(c); nhom += ["ngau_nhien"] * len(c)
    say("  50 ngẫu nhiên theo tầng: " + "; ".join(f"{k} {alloc[k]}" for k in cnt.index))
    # 100 làm giàu: họ hiếm trước, hạn mức động (ceil(còn lại / số họ còn lại)), không lấy trùng
    da_chon = set(chon); rem = 100; fams = sorted(HO, key=lambda k: (int(F[k].sum()), k))
    for i, k in enumerate(fams):
        q = math.ceil(rem / (len(fams) - i))
        pool = np.array([j for j in np.flatnonzero(F[k].values) if j not in da_chon])
        c = rng.choice(pool, min(q, len(pool)), replace=False) if len(pool) else np.array([], dtype=int)
        chon += list(c); nhom += [f"giau:{k}"] * len(c); da_chon |= set(c); rem -= len(c)
        say(f"    giau:{k}: kho {int(F[k].sum()):,}, còn chưa chọn {len(pool):,} → lấy {len(c)}")
    assert len(chon) == 150 and len(set(chon)) == 150
    M = pd.DataFrame({"j": chon, "nhom_mau": nhom})
    # người dùng: 17 ngẫu nhiên + 33 làm giàu (phân bổ theo họ, phần dư lớn nhất)
    M["nguoi_gan"] = "dieu_phoi"
    r_idx = M.index[M.nhom_mau == "ngau_nhien"].values
    M.loc[rng.choice(r_idx, 17, replace=False), "nguoi_gan"] = "nguoi_dung"
    g = M[M.nhom_mau != "ngau_nhien"]; fc = g.nhom_mau.value_counts().sort_index(); rw = fc / fc.sum() * 33
    al = np.floor(rw).astype(int)
    while al.sum() < 33: al[(rw - al).idxmax()] += 1
    for k in fc.index:
        M.loc[rng.choice(g.index[g.nhom_mau == k].values, al[k], replace=False), "nguoi_gan"] = "nguoi_dung"
    M = M.iloc[rng.permutation(len(M))].reset_index(drop=True); M["stt"] = np.arange(1, 151)
    M["id"] = Q.id.values[M.j]
    M["tieu_de"] = Q["name"].values[M.j]; M["tieu_de"] = M.tieu_de.map(che)
    M["mo_ta"] = Q.description.values[M.j]; M["mo_ta"] = M.mo_ta.map(che)
    con_sdt = int(sum(bool(PHONE.search(s)) or bool(EMAIL.search(s)) for s in pd.concat([M.tieu_de, M.mo_ta])))
    so_che = int(M.tieu_de.str.count(r"\[SĐT\]").sum() + M.mo_ta.str.count(r"\[SĐT\]").sum()); so_em = int(M.mo_ta.str.count(r"\[EMAIL\]").sum() + M.tieu_de.str.count(r"\[EMAIL\]").sum())
    say(f"  Che: {so_che} chuỗi số ≥ 9 chữ số → [SĐT], {so_em} email → [EMAIL]; còn sót sau che: {con_sdt}")
    for c in NHAN: M[c] = ""
    out = M[["stt", "id", "nhom_mau", "nguoi_gan", "tieu_de", "mo_ta"] + NHAN]
    assert not any(c in out.columns for c in ["price", "price_vnd", "ppm", "y", "area", "du_an", "khu", "project_name"])
    out.to_csv(F_MAU, index=False, encoding="utf-8-sig")
    out[["stt", "id", "nhom_mau", "nguoi_gan"]].to_csv(F_MAU_ID, index=False, encoding="utf-8-sig")
    say(f"  Mẫu: {len(out)} tin; " + "; ".join(f"{k} {v}" for k, v in out.nhom_mau.value_counts().sort_index().items()))
    say(f"  Người gán: " + "; ".join(f"{k} {v}" for k, v in out.nguoi_gan.value_counts().items()) +
        f"; người dùng: ngẫu nhiên {int(((out.nguoi_gan == 'nguoi_dung') & (out.nhom_mau == 'ngau_nhien')).sum())}, làm giàu {int(((out.nguoi_gan == 'nguoi_dung') & (out.nhom_mau != 'ngau_nhien')).sum())}")
    say(f"  Theo tầng tỉnh|V (cả 150): " + "; ".join(f"{k} {v}" for k, v in sorted(Counter(Q.tang_V.values[M.j]).items())))
    # Excel cho người dùng (không có nhom_mau để gán mù)
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font
    from openpyxl.worksheet.datavalidation import DataValidation
    from openpyxl.utils import get_column_letter
    BN = doc_bang_nhan()
    U = out[out.nguoi_gan == "nguoi_dung"].sort_values("stt")
    cols = ["stt", "id", "tieu_de", "mo_ta"] + NHAN
    wb = Workbook(); ws = wb.active; ws.title = "gan_nhan"
    ws.append(cols)
    cat = 0
    for r in U[cols].itertuples(index=False):
        v = list(r)
        for i in (2, 3):
            if len(v[i]) > 32000: v[i] = v[i][:32000] + " …[cắt]"; cat += 1
        ws.append(v)
    n = len(U) + 1
    for c in ws[1]: c.font = Font(bold=True)
    ws.freeze_panes = "E2"
    width = {"stt": 6, "id": 11, "tieu_de": 40, "mo_ta": 90, "ghi_chu": 30}
    for i, c in enumerate(cols, 1):
        ws.column_dimensions[get_column_letter(i)].width = width.get(c, 14)
    for row in ws.iter_rows(min_row=2, max_row=n):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
    so_dv = 0
    for i, c in enumerate(cols, 1):
        if c not in BN: continue
        gt = BN[c][0]
        col = get_column_letter(i); rng_ = f"{col}2:{col}{n}"
        if "/" in gt and not re.search(r"số|chữ", gt):
            vals = [x.strip() for x in gt.split("/")]
            dv = DataValidation(type="list", formula1='"' + ",".join(vals) + '"', allow_blank=True, showErrorMessage=True,
                                errorTitle="Giá trị không hợp lệ", error="Chọn trong danh sách: " + ", ".join(vals))
            ws.add_data_validation(dv); dv.add(rng_); so_dv += 1
        elif c in ("tang_so", "nam_ban_giao"):
            dv = DataValidation(type="whole", operator="between", formula1="-5", formula2="2100", allow_blank=True)
            ws.add_data_validation(dv); dv.add(rng_); so_dv += 1
        elif c == "chiet_khau_pct":
            dv = DataValidation(type="decimal", operator="between", formula1="0", formula2="100", allow_blank=True)
            ws.add_data_validation(dv); dv.add(rng_); so_dv += 1
    hd = wb.create_sheet("huong_dan")
    hd.append(["cột", "giá trị", "cách gán"])
    for k in NHAN:
        if k in BN: hd.append([k, BN[k][0], BN[k][1].replace("**", "")])
    for c in hd[1]: c.font = Font(bold=True)
    for col, w in zip("ABC", (16, 45, 110)): hd.column_dimensions[col].width = w
    for row in hd.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(F_MAU_X)
    say(f"  Excel người dùng: {len(U)} tin, {so_dv} cột có ràng buộc giá trị, mô tả bị cắt (> 32.000 ký tự): {cat}; trang 'huong_dan' chép bảng nhãn")

    say("\n--- md5 đầu ra ---")
    for p in [F_TD, F_TOP, F_CHIA, F_OUT, F_OUT_D, F_OSM, F_MAU, F_MAU_X, F_MAU_ID, Path("src/w5/c0b_chuan_bi.py")]:
        say(f"  {md5(p)}  {p.as_posix()}  ({p.stat().st_size:,} byte)")
    LOG.close()

if __name__ == "__main__":
    main()
