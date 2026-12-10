# T4 (sổ việc tuần 3): ranh giới phường và định vị đơn vị. Khai báo: decision_log.md điểm 100–108 (commit ac52505).
# Phép ĐO: chỉ đọc file _p1, chỉ PHẦN CV (43.187 tin); không đếm, không in gì của tập kiểm tra cuối; không học mô hình.
# Chế độ "dung" (điểm dừng 1): phần 1 (sơ đồ), phần 2 (bảng đếm), rút mẫu 80 đơn vị và dựng file chấm src/w3/t4_cham_tay.html.
# Chạy từ thư mục gốc: PYTHONIOENCODING=utf-8 C:\Users\ADMIN\miniconda3\python.exe src/w3/t4_dinh_vi.py dung
import sys, json, time, html, urllib.parse
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, geopandas as gpd
from shapely.geometry import LineString, box
from eval_lib import git_commit, ROOT

MODE = sys.argv[1]
OUT, AUD = ROOT / "results/w3", ROOT / "data/labels/w3"
OUT.mkdir(parents=True, exist_ok=True); AUD.mkdir(parents=True, exist_ok=True)
LOG = open(OUT / "log_t4_dinh_vi.txt", "a", encoding="utf-8")
UTM, FAR = 32649, 1000
QUOTA = {"A": 48, "B": 7, "C": 15, "D": 10}           # điểm 103, sửa ở điểm 120
NOI_XA = 500                                          # điểm 118: nối mảnh cách nhau ≤ 500 m (đệm 250 m mỗi bên)
DIEU_CHINH = ["Hòa Minh", "Thanh Khê Tây", "Thuận Phước", "Thanh Bình"]   # điểm 101(c)


def say(s=""):
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def vn(x):
    return f"{x:,}".replace(",", ".") if isinstance(x, (int, np.integer)) else f"{x:.1f}".replace(".", ",")


say(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} | T4 chế độ {MODE} | commit {git_commit()} =====")

# ---------- dữ liệu: chỉ phần CV ----------
loc = pd.read_parquet(ROOT / "data/interim/listing_location_p1.parquet")
# unit_id của listing_location_p1 chỉ có ở tin mức đường × phường; khóa đơn vị cho MỌI tin là unit_cv (groups_p1, cùng dạng "tên đường | phường")
grp = pd.read_parquet(ROOT / "results/w2/groups_p1.parquet")[["scope_row", "unit_cv"]]
loc = loc.merge(grp, on="scope_row", how="left")
assert loc.unit_cv.notna().all() and (loc.unit_id.isna() | (loc.unit_id == loc.unit_cv)).all()
khoa = set(pd.read_csv(ROOT / "W2/eval/lockbox_ids.csv").scope_row)
cv = loc[~loc.scope_row.isin(khoa)].copy()
assert len(cv) == 43187, len(cv)
um = pd.read_csv(ROOT / "data/interim/units_match_p1.csv", encoding="utf-8-sig")
ncv = cv.groupby("unit_cv").size().rename("n_tin_cv")
U = um.merge(ncv, left_on="unit_id", right_index=True, how="inner")     # chỉ đơn vị có tin phần CV
# kiểm: nhánh và mức vị trí của tin trùng với của đơn vị
chk = cv.merge(um[["unit_id", "ly_do", "muc_vi_tri"]], left_on="unit_cv", right_on="unit_id", suffixes=("", "_u"))
assert len(chk) == len(cv) and (chk.ly_do == chk.ly_do_u).all() and (chk.muc_vi_tri == chk.muc_vi_tri_u).all()
say(f"Phần CV: {vn(len(cv))} tin, {vn(len(U))} đơn vị (tên đường | phường)")


def nhanh(r):
    if r.ly_do == "ref":
        return "ref, giáp ranh" if r.co_giap_ranh == 1 else "ref, trong phường"
    if r.ly_do == "lech_xa":
        return "lech_xa, 300 m – 1 km" if r.dist_m <= FAR else "lech_xa, > 1 km"
    return r.ly_do


U["nhanh"] = U.apply(nhanh, axis=1)
THU_TU = ["exact", "giap_ranh", "ref, trong phường", "ref, giáp ranh", "lech_xa, 300 m – 1 km", "lech_xa, > 1 km", "khong_khop", "so_trung_ten"]
MUC = {"exact": "đường × phường", "giap_ranh": "đường × phường", "ref, trong phường": "đường × phường", "ref, giáp ranh": "đường × phường",
       "lech_xa, 300 m – 1 km": "phường", "lech_xa, > 1 km": "phường", "khong_khop": "phường", "so_trung_ten": "phường"}
assert set(U.nhanh) <= set(THU_TU), set(U.nhanh) - set(THU_TU)
assert ((U.muc_vi_tri == "duong_phuong") == U.nhanh.map(MUC).eq("đường × phường")).all()

if MODE in ("dung", "hinh"):          # "hinh": chỉ vẽ lại sơ đồ (không ghi t4_dem.csv, không rút mẫu)
    # ---------- phần 2, bảng 1 ----------
    B1 = U.groupby("nhanh").agg(so_don_vi=("unit_id", "size"), so_tin=("n_tin_cv", "sum")).reindex(THU_TU).fillna(0).astype(int)
    B1["pct_tin"] = B1.so_tin / len(cv) * 100
    B1["muc_vi_tri"] = B1.index.map(MUC)
    assert B1.so_tin.sum() == len(cv) and B1.so_don_vi.sum() == len(U)
    say("Bảng 1. Nhánh của quy tắc định vị (phần CV):")
    for k, r in B1.iterrows():
        say(f"  {k:<24} {vn(int(r.so_don_vi)):>6} đơn vị {vn(int(r.so_tin)):>7} tin {vn(r.pct_tin):>5}% → mức {r.muc_vi_tri}")
    for mv in ["đường × phường", "phường"]:
        s = B1[B1.muc_vi_tri == mv]
        say(f"  Tổng mức {mv}: {vn(int(s.so_don_vi.sum()))} đơn vị, {vn(int(s.so_tin.sum()))} tin ({vn(s.so_tin.sum() / len(cv) * 100)}%)")
    # ---------- phần 2, bảng 2 ----------
    a = U[U.ly_do.isin(["giap_ranh", "ref", "lech_xa"]) & (U.dist_m >= 200) & (U.dist_m < 400)]
    bb = U[(U.ly_do == "exact") & (U.chieu_dai_m < 100)]
    c = cv[cv.phuong.isin(DIEU_CHINH)]
    assert set(DIEU_CHINH) <= set(cv.phuong), set(DIEU_CHINH) - set(cv.phuong)
    B2 = pd.DataFrame([
        dict(muc="(a) giap_ranh/ref/lech_xa, khoảng cách tới phường trong [200; 400) m", so_don_vi=len(a), so_tin=int(a.n_tin_cv.sum()),
             chi_tiet="; ".join(f"{k}: {len(g)} đv/{int(g.n_tin_cv.sum())} tin" for k, g in a.groupby("nhanh"))),
        dict(muc="(b) exact, đoạn trong phường < 100 m", so_don_vi=len(bb), so_tin=int(bb.n_tin_cv.sum()), chi_tiet=""),
        dict(muc="(c) tin ghi 4 phường có điều chỉnh một phần chưa thể hiện (cận trên: chỉ tin gần phần điều chỉnh mới có thể bị ảnh hưởng)", so_don_vi=int(U[U.ward.isin(DIEU_CHINH)].shape[0]), so_tin=len(c),
             chi_tiet="; ".join(f"{k}: {len(g)} tin" for k, g in c.groupby("phuong")))])
    B2["pct_tin"] = B2.so_tin / len(cv) * 100
    say("Bảng 2. Đơn vị/tin phụ thuộc chặt vào ranh giới (phần CV):")
    for r in B2.itertuples():
        say(f"  {r.muc}: {vn(r.so_don_vi)} đơn vị, {vn(r.so_tin)} tin ({vn(r.pct_tin)}%) {r.chi_tiet}")
    if MODE == "dung":
        pd.concat([B1.reset_index().rename(columns={"nhanh": "muc"}).assign(bang="1"), B2.assign(bang="2")])[
            ["bang", "muc", "so_don_vi", "so_tin", "pct_tin", "muc_vi_tri", "chi_tiet"]].to_csv(OUT / "t4_dem.csv", index=False, encoding="utf-8-sig")

    # ---------- phần 1, sơ đồ ----------
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    n = B1.so_tin
    fig, ax = plt.subplots(figsize=(11, 8.2)); ax.set_xlim(0, 110); ax.set_ylim(0, 82); ax.axis("off")
    XAM, CAM = "#eef2f6", "#fde7c8"

    def hop(x, y, w, h, t, mau=XAM, fs=8.5):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4", fc=mau, ec="#555555", lw=0.8))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs)

    def mui(x1, y1, x2, y2):
        ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="->", color="#444444", lw=0.9))

    pct = lambda k: f"{vn(int(n[k]))} tin ({vn(n[k] / len(cv) * 100)}%)"
    hop(30, 74, 40, 6, f"Tin phần CV: {vn(len(cv))} tin, có tên đường và tên phường\n(đơn vị = tên đường đã chuẩn hóa × phường ghi trong tin)")
    mui(50, 74, 50, 69)
    hop(25, 63, 50, 6, "Tìm đường OSM có cùng tên (chỉ khớp đúng tên, không khớp gần đúng);\nkhông có thì thử số hiệu đường (ĐT, QL)")
    mui(40, 63, 18, 57); mui(60, 63, 82, 57)
    hop(2, 50, 32, 7, f"Không có đường cùng tên hay số hiệu:\n{pct('khong_khop')}\n→ chỉ biết phường")
    hop(56, 50, 52, 7, "Có đường cùng tên hoặc cùng số hiệu (ĐT, QL)\nCắt đường theo ĐA GIÁC PHƯỜNG ghi trong tin\n(nới 30 m; phần trong phường dài ≥ 30 m)", CAM)
    mui(70, 50, 30, 41); mui(94, 50, 94, 41)
    hop(4, 33, 50, 8, f"Có: đường nằm trong phường\nkhớp đúng tên: {pct('exact')}\nkhớp số hiệu: {pct('ref, trong phường')}")
    hop(64, 33, 44, 8, "Không: đo khoảng cách từ đường\ntới ĐA GIÁC PHƯỜNG", CAM)
    mui(76, 33, 70, 25); mui(98, 33, 98, 25)
    hop(56, 17, 28, 8, f"< 300 m (giáp ranh)\nkhớp đúng tên: {pct('giap_ranh')}\nkhớp số hiệu: {pct('ref, giáp ranh')}", fs=8)
    hop(87, 17, 22, 8, f"≥ 300 m (lệch xa)\n300 m – 1 km: {vn(int(n['lech_xa, 300 m – 1 km']))} tin\n> 1 km: {vn(int(n['lech_xa, > 1 km']))} tin\n→ chỉ biết phường", fs=7.5)
    mui(29, 33, 29, 25); mui(70, 17, 40, 12)
    hop(4, 17, 50, 8, "Đường đánh số trùng tên ở nhiều cụm trong phường?\n" + f"Có: {pct('so_trung_ten')} → chỉ biết phường", fs=8)
    mui(29, 17, 29, 12)
    s_dp = B1[B1.muc_vi_tri == "đường × phường"].so_tin.sum()
    hop(4, 4, 60, 8, f"MỨC ĐƯỜNG × PHƯỜNG: {vn(int(s_dp))} tin ({vn(s_dp / len(cv) * 100)}%)\nĐoạn đường đã cắt theo phường → điểm cách 250 m → tọa độ đơn vị,\nđặc trưng OSM và ảnh tính quanh các điểm này", "#dcefdc", fs=8)
    s_p = len(cv) - s_dp
    hop(70, 4, 38, 8, f"MỨC PHƯỜNG: {vn(int(s_p))} tin ({vn(s_p / len(cv) * 100)}%)\nTọa độ = trung bình các đơn vị cùng phường\n(trọng số số tin); OSM, ảnh: trung bình phường", "#f6dede", fs=8)
    ax.text(0, 0.2, "Ô cam: bước dùng đa giác phường (Kontur 2023 gộp 56 → 47 phường theo NQ 1251). Đa giác còn dùng để lọc đường OSM trong 47 phường và cho đặc trưng OSM mức phường "
            "(diện tích, mật độ dân số).\nKhông dùng đa giác: mức giá khu vực, cách chia fold, tâm phường của tin mức phường (đều theo TÊN phường ghi trong tin).", fontsize=7.2, va="bottom")
    fig.savefig(ROOT / "figures/fig_w3_t4_dinh_vi.png", dpi=200, bbox_inches="tight")
    if MODE == "hinh":
        say("Vẽ lại figures/fig_w3_t4_dinh_vi.png (bỏ tiêu đề; sửa nhãn 'dài ≥ 30 m)'); số liệu không đổi.")
        sys.exit()
    say("Hình: figures/fig_w3_t4_dinh_vi.png")

    # ---------- phần 3: rút mẫu ----------
    from shapely.ops import unary_union
    F = U[U.muc_vi_tri == "duong_phuong"].copy()
    g_u = gpd.read_file(ROOT / "data/interim/units_geom_p1.gpkg").set_index("unit_id").to_crs(UTM).geometry
    def n_cum_xa(gm):
        cl = unary_union(gm.buffer(NOI_XA / 2)); return len(list(getattr(cl, "geoms", [cl])))
    F["n_cum_xa"] = F.unit_id.map(lambda u: n_cum_xa(g_u.loc[u]))
    F["tang"] = np.select([(F.ly_do == "exact") & (F.n_cum_xa == 1), (F.ly_do == "exact") & (F.n_cum_xa >= 2), F.ly_do == "giap_ranh", F.ly_do == "ref"],
                          ["A", "B", "C", "D"], "?")
    assert (F.tang != "?").all()
    F = F.sort_values("unit_id").reset_index(drop=True)
    rng = np.random.default_rng(42)
    parts = []
    for t in ["A", "B", "C", "D"]:
        g = F[F.tang == t]
        k = min(QUOTA[t], len(g))
        parts.append(g.iloc[np.sort(rng.choice(len(g), k, replace=False))])
        say(f"Tầng {t}: khung {vn(len(g))} đơn vị / {vn(int(g.n_tin_cv.sum()))} tin; rút {k}")
    S = pd.concat(parts).reset_index(drop=True)
    S["ma_the"] = [f"the_{i + 1:02d}" for i in np.argsort(np.random.default_rng(42).permutation(len(S)))]
    S = S.sort_values("ma_the").reset_index(drop=True)
    khung = F.groupby("tang").agg(N_don_vi=("unit_id", "size"), N_tin=("n_tin_cv", "sum")).reset_index()
    S[["ma_the", "unit_id", "tang", "ly_do", "n_cum_xa", "n_tin_cv"]].merge(khung, on="tang").to_csv(AUD / "t4_khoa.csv", index=False, encoding="utf-8-sig")
    say(f"Mẫu: {len(S)} đơn vị; khóa ở data/labels/w3/t4_khoa.csv")

    # ---------- dựng thẻ ----------
    geom = gpd.read_file(ROOT / "data/interim/units_geom_p1.gpkg").set_index("unit_id").to_crs(UTM)
    wards = gpd.read_file(ROOT / "data/interim/wards_danang_47.gpkg").to_crs(UTM)
    def ways(path, pred):
        js = json.load(open(ROOT / path, encoding="utf-8"))
        L = [LineString([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in js["elements"]
             if e["type"] == "way" and len(e.get("geometry", [])) >= 2 and pred(e.get("tags", {}))]
        return gpd.GeoSeries(L, crs=4326).to_crs(UTM)
    roads = ways("data/external/osm/osm_named_highways_danang.json", lambda t: True)
    water = ways("data/external/osm/features/water.json", lambda t: True)
    say(f"Nền: {len(roads)} đoạn đường có tên, {len(water)} đường nước (từ file trên máy)")
    df = pd.read_parquet(ROOT / "data/processed/df_scope_p1.parquet", columns=["name"])
    tit = cv.assign(name=df.name.values[cv.scope_row.values]).sort_values("scope_row").groupby("unit_cv").name.apply(lambda s: list(s[:3]))
    to_ll = lambda pts: gpd.GeoSeries(pts, crs=UTM).to_crs(4326)

    def phang(g):
        """Tách mọi hình học lồng nhau thành danh sách LineString (đa giác lấy viền ngoài)."""
        if g is None or g.is_empty:
            return []
        if hasattr(g, "geoms"):
            return [x for h in g.geoms for x in phang(h)]
        if g.geom_type == "Polygon":
            return [g.exterior]
        return [g] if g.geom_type in ("LineString", "LinearRing") else []

    def svg_path(g, x0, y1, k):
        out = []
        for ln in phang(g):
            c = np.asarray(ln.coords)
            out.append("M" + " L".join(f"{(x - x0) * k:.1f},{(y1 - y) * k:.1f}" for x, y in c[:, :2]))
        return " ".join(out)

    def diem_tren(g, f):
        """Điểm ở tỉ lệ f của tổng chiều dài mọi mảnh của đoạn đường (đi lần lượt từng mảnh)."""
        parts = phang(g)
        tong, dich = sum(p.length for p in parts), f * sum(p.length for p in parts)
        for p in parts:
            if dich <= p.length:
                return p.interpolate(dich)
            dich -= p.length
        return parts[-1].interpolate(parts[-1].length)

    cards = []
    SZ = 560
    for r in S.itertuples():
        g = geom.loc[r.unit_id].geometry
        minx, miny, maxx, maxy = g.bounds
        cx, cy = (minx + maxx) / 2, (miny + maxy) / 2
        half = max(maxx - minx, maxy - miny) / 2 * 1.25 + 250
        bx = box(cx - half, cy - half, cx + half, cy + half)
        k = SZ / (2 * half); x0, y1 = cx - half, cy + half
        def clip(gs, tol):
            sub = gs[gs.intersects(bx)].intersection(bx).simplify(tol)
            return svg_path(sub.union_all(), x0, y1, k) if len(sub) else ""
        tol = max(half / 400, 1)
        bg = clip(roads, tol); wt = clip(water, tol)
        wd = wards[wards.intersects(bx)]
        w_khac = svg_path(wd[wd.ten_moi_2025 != r.ward].geometry.boundary.intersection(bx).simplify(tol).union_all(), x0, y1, k) if (wd.ten_moi_2025 != r.ward).any() else ""
        w_nay = svg_path(wd[wd.ten_moi_2025 == r.ward].geometry.boundary.intersection(bx).simplify(tol).union_all(), x0, y1, k)
        seg = svg_path(g.simplify(tol / 2), x0, y1, k)
        pts = [diem_tren(g, f) for f in (0.05, 0.5, 0.95)]
        ll = to_ll(pts)
        diem = [dict(x=round((p.x - x0) * k, 1), y=round((y1 - p.y) * k, 1), lat=round(q.y, 6), lon=round(q.x, 6)) for p, q in zip(pts, ll)]
        # thanh tỉ lệ
        cand = [50, 100, 200, 500, 1000, 2000, 5000]
        L = max(c for c in cand if c * k <= SZ * 0.3) if any(c * k <= SZ * 0.3 for c in cand) else 50
        ten = str(geom.loc[r.unit_id].street_name)
        cards.append(dict(ma=r.ma_the, unit_id=r.unit_id, duong=ten, phuong=r.ward, bg=bg, wt=wt, wk=w_khac, wn=w_nay, seg=seg, diem=diem,
                          tl=dict(m=L, px=round(L * k, 1)), tieu_de=tit.get(r.unit_id, []),
                          tim="https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(f"{ten}, Đà Nẵng")))
    tpl = open(ROOT / "src/w3/t4_cham_tay_mau.html", encoding="utf-8").read()
    (ROOT / "src/w3/t4_cham_tay.html").write_text(tpl.replace("/*DATA*/[]", json.dumps(cards, ensure_ascii=False)), encoding="utf-8")
    say(f"File chấm: src/w3/t4_cham_tay.html ({(ROOT / 'src/w3/t4_cham_tay.html').stat().st_size / 1e6:.1f} MB, {len(cards)} thẻ). Điểm dừng 1.")

if MODE == "cham":
    # Điểm dừng 2: tính chỉ số theo decision_log điểm 106–107 (tầng và số suất theo điểm 118–120). Không sửa bước định vị.
    K = pd.read_csv(AUD / "t4_khoa.csv", encoding="utf-8-sig")
    L = pd.read_csv(AUD / "t4_nhan.csv", encoding="utf-8-sig", dtype=str, keep_default_na=False)
    assert len(L) == 80 and L.ma_the.is_unique and set(L.ma_the) == set(K.ma_the)
    assert L.nhan.isin(["dung", "mot_phan", "sai", "khong_cham_duoc"]).all()
    D = K.merge(L[["ma_the", "unit_id", "nhan", "ghi_chu"]], on="ma_the", suffixes=("", "_nhan"))
    assert (D.unit_id == D.unit_id_nhan).all()
    D = D.merge(U[["unit_id", "street_name", "ward", "nhanh"]], on="unit_id", how="left")
    say("Nhãn theo tầng:\n" + pd.crosstab(D.tang, D.nhan, margins=True).to_string())
    n_kcd = int((D.nhan == "khong_cham_duoc").sum())
    say(f"Không chấm được: {n_kcd}/80 ({n_kcd / 80 * 100:.1f}%); ngưỡng 'không đủ tin cậy' là > 12 đơn vị (15%) → "
        f"{'KHÔNG ĐỦ TIN CẬY' if n_kcd > 12 else 'không chạm ngưỡng'}")
    C = D[D.nhan != "khong_cham_duoc"].copy()
    Nh = K.groupby("tang").N_don_vi.first()

    def uoc(df, dung_set):
        nh = df.groupby("tang").size()
        w = df.n_tin_cv * df.tang.map(Nh / nh)
        return float((w * df.nhan.isin(dung_set)).sum() / w.sum())

    rng = np.random.default_rng(42)
    groups = {t: g.reset_index(drop=True) for t, g in C.groupby("tang")}
    res = {}
    for ten, ds in [("chinh: chỉ 'Đúng'", {"dung"}), ("phụ: 'Đúng' hoặc 'Một phần'", {"dung", "mot_phan"})]:
        est = uoc(C, ds)
        bs = []
        for _ in range(1000):
            bs.append(uoc(pd.concat([g.iloc[rng.integers(0, len(g), len(g))] for g in groups.values()]), ds))
        lo, hi = np.percentile(bs, [2.5, 97.5])
        res[ten] = (est, lo, hi)
        say(f"Tỉ lệ tin đúng ({ten}): {est * 100:.1f}% [{lo * 100:.1f}; {hi * 100:.1f}] | tỉ lệ sai {100 - est * 100:.1f}% [{100 - hi * 100:.1f}; {100 - lo * 100:.1f}]")
    est, lo, hi = res["chinh: chỉ 'Đúng'"]
    sai, sai_hi = 1 - est, 1 - lo
    dk = sai >= 0.10 or sai_hi >= 0.15
    doc = ("đáng kể: ghi vào giới hạn, đề xuất hướng sửa để người dùng quyết; tuần 3 không sửa bước định vị" if dk else
           f"đoạn đường gán đúng ở khoảng {est * 100:.1f}% [{lo * 100:.1f}; {hi * 100:.1f}] số tin đã định vị")
    say(f"Cách đọc (điểm 107): tỉ lệ sai {sai * 100:.1f}% (ngưỡng 10%), cận trên {sai_hi * 100:.1f}% (ngưỡng 15%) → {doc}")

    def wilson(k, n, z=1.959964):
        p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
        return c - h, c + h
    rows = [dict(chi_so=k, uoc_luong_pct=v[0] * 100, lo_pct=v[1] * 100, hi_pct=v[2] * 100) for k, v in res.items()]
    for t, g in C.groupby("tang"):
        k_, n_ = int((g.nhan == "dung").sum()), len(g)
        a, b = wilson(k_, n_)
        rows.append(dict(chi_so=f"tầng {t}: tỉ lệ đơn vị 'Đúng' ({k_}/{n_}; khung {int(Nh[t])} đơn vị)", uoc_luong_pct=k_ / n_ * 100, lo_pct=a * 100, hi_pct=b * 100))
        say(f"Tầng {t}: {k_}/{n_} đơn vị 'Đúng' = {k_ / n_ * 100:.1f}% [Wilson {a * 100:.1f}; {b * 100:.1f}] (khung {int(Nh[t])} đơn vị)")
    rows.append(dict(chi_so=f"không chấm được: {n_kcd}/80", uoc_luong_pct=n_kcd / 80 * 100))
    rows.append(dict(chi_so=f"đọc theo luật điểm 107: {doc}"))
    pd.DataFrame(rows).to_csv(OUT / "t4_cham.csv", index=False, encoding="utf-8-sig")
    S2 = D[D.nhan.isin(["sai", "mot_phan"])].sort_values(["nhan", "tang", "ma_the"])[
        ["ma_the", "nhan", "tang", "street_name", "ward", "nhanh", "n_tin_cv", "ghi_chu"]]
    S2.to_csv(OUT / "t4_cham_sai_mot_phan.csv", index=False, encoding="utf-8-sig")
    say("Thẻ 'Sai' và 'Một phần':\n" + S2.to_string(index=False))
