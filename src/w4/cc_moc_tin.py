# W4 chung cư: mốc vị trí nhắc trong tin đăng của từng dự án, cho công cụ định vị (src/w4/cc_dinh_vi_cong_cu.py). Không học mô hình, không đọc giá.
# KHÔNG đọc nội dung tin của tập khóa (decision_log điểm 254). Văn bản chỉ lấy từ:
#   (1) tin phần CV của df_scope_cc (tap == "cv");
#   (2) tin căn hộ Đà Nẵng bị loại TRƯỚC bước khử trùng lặp (cho thuê, thiếu giá/diện tích, thiếu phường, giá/m² ngoài khoảng): các tin này chưa từng là ứng viên tập khóa.
#   Bỏ hẳn mọi tin đã qua bước 5 của phễu mà không thuộc phần CV (tức tin tập khóa, tin bị bỏ, và mọi bản trùng lặp của chúng).
# Mốc = tên đường/cầu, công trình, khu đất, điểm có tên trong dữ liệu OSM trên máy, xuất hiện trong văn bản và nằm gần khu vực gợi ý;
# giao lộ = chỗ cắt nhau của hai đường cùng được nhắc. Câu trích có địa chỉ được che giá (không hiện giá).
import json, re, math, sys, unicodedata
from collections import defaultdict
import numpy as np, pandas as pd
sys.path.insert(0, "src/lib")
import p1_lib as L

NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
def bo_dau(x):
    x = unicodedata.normalize("NFD", NFC(x).lower()); return "".join(c for c in x if unicodedata.category(c) != "Mn").replace("đ", "d")
def norm_proj(x):
    x = bo_dau(x)
    x = re.sub(r"\b(khu do thi|kdt|khu dan cu|kdc|khu can ho|can ho|chung cu|du an|toa nha|toa|block|the|khu|da nang|danang)\b", " ", x)
    return re.sub(r"[^a-z0-9]+", " ", x).strip()
nt0 = lambda s: " " + re.sub(r"[^a-z0-9/]+", " ", bo_dau(s)) + " "                # bỏ dấu: chỉ để gán dự án (như luật bản 2)
vn = lambda s: re.sub(r"[^\w/]+", " ", NFC(s).lower()).strip()                      # giữ dấu: để tìm mốc (tránh "phạm vấn" khớp "phạm văn đồng")
nt = lambda s: " " + vn(s) + " "
km = lambda a, b: math.hypot((a[0] - b[0]) * 111.0, (a[1] - b[1]) * 107.0)
CHUNG = {"tower", "towers", "residence", "residences", "plaza", "building", "complex", "city", "apartment", "apartments", "hotel", "center", "central",
         "garden", "home", "house", "park", "view", "river", "ocean", "sun", "golden", "star", "royal", "grand", "luxury", "suites", "landmark",
         "cong vien", "truong", "cho", "benh vien", "khach san", "nha hang", "cafe", "ca phe", "tap hoa", "sieu thi", "ngan hang", "song", "bien", "cau", "nui"}
CUE = r"(?:ngã\s*(?:tư|ba|năm)|giao\s*(?:với|lộ|nhau)?|đầu\s*cầu|chân\s*cầu|mặt\s*tiền|tọa\s*lạc|toạ\s*lạc|nằm\s*(?:ngay|tại|trên)|đối\s*diện|cạnh|liền\s*kề|sát|gần|số\s*\d+\s*(?:đường)?|địa\s*chỉ|vị\s*trí)"
GIA = re.compile(r"\d[\d.,]*\s*(?:tỷ|tỉ|ty|triệu|trieu|tr|nghìn|ngàn|k|đ|vnđ|vnd)\b|giá[^.;,\n]{0,40}", re.I)

def van_ban_du_an(du_an_keys):
    """Trả {khóa dự án: [văn bản]} chỉ từ phần CV và tin căn hộ bị loại trước khử trùng lặp."""
    S = pd.read_parquet("data/processed/df_scope_cc.parquet", columns=["raw_row", "name", "description", "du_an", "tap"])
    raw = pd.read_parquet("data/raw/danang_raw.parquet")
    raw["price_vnd"] = pd.to_numeric(raw["price"], errors="coerce"); raw["ppm"] = raw.price_vnd / raw.area / 1e6
    cc = raw.property_type_name == "Căn hộ chung cư"
    m1 = ~L.is_rent(raw["name"]); m3 = m1 & cc & (raw.price_vnd > 0) & (raw.area > 0)
    co_duong, co_phuong, co_da = ~L.blank(raw.street_name), ~L.blank(raw.ward_name), ~L.blank(raw.project_name)
    m5 = m3 & co_phuong & (co_duong | co_da) & (raw.ppm >= 0.5) & (raw.ppm <= 1500)       # đúng phễu src/w4/cc_dung_pham_vi.py
    assert int(m5.sum()) == 19690
    cv_rows = set(S.raw_row[S.tap == "cv"])
    out = defaultdict(list)
    for r in S[S.tap == "cv"].itertuples():
        if r.du_an: out[r.du_an].append(NFC(r.name) + " . " + NFC(r.description))
    # tin căn hộ bị loại trước bước khử trùng lặp: gán dự án theo luật bản 2 (decision_log điểm 242, 250)
    K = list(pd.read_csv("cache/w4/chung_cu/cc_du_an_dinh_vi_ban1.csv").ten_chuan_hoa)
    GOP = {"fpt plaza 1": "fpt plaza 1 3 4", "fpt plaza 3": "fpt plaza 1 3 4", "fpt plaza 4": "fpt plaza 1 3 4"}
    KR = {k: GOP.get(k, k) for k in K if (len(k.split()) >= 2 or len(k) >= 7) and k != "downtown"}; KR["mia plaza"] = "mia center point"
    ngoai = raw[cc & ~m5]
    assert not set(ngoai.index) & cv_rows
    for idx, r in ngoai.iterrows():
        t = NFC(r["name"]) + " . " + NFC(r.description)
        h = {v for k, v in KR.items() if f" {k} " in nt0(t).replace("/", " ")}
        da = next(iter(h)) if len(h) == 1 else (GOP.get(norm_proj(r.project_name), norm_proj(r.project_name)) if NFC(r.project_name) not in ("", "nan", "None") else "")
        if da in du_an_keys: out[da].append(t)
    return out

def chuan_bi_osm():
    """Đường có tên (theo tên: danh sách đoạn), công trình/khu đất/điểm có tên (tâm)."""
    duong = defaultdict(list)
    for f in ["data/external/osm/osm_named_highways_danang.json"]:
        for e in json.load(open(f, encoding="utf-8"))["elements"]:
            t = e.get("tags", {}); ten = t.get("name")
            if ten and e.get("geometry"): duong[NFC(ten)].append([(p["lat"], p["lon"]) for p in e["geometry"]])
    diem = []
    for f, lop in [("buildings", "công trình"), ("landuse", "khu đất"), ("pois", "điểm")]:
        for e in json.load(open(f"data/external/osm/features/{f}.json", encoding="utf-8"))["elements"]:
            t = e.get("tags", {}); ten = t.get("name") or t.get("name:vi")
            if not ten: continue
            if "lat" in e: la, lo = e["lat"], e["lon"]
            elif "bounds" in e: b = e["bounds"]; la, lo = (b["minlat"] + b["maxlat"]) / 2, (b["minlon"] + b["maxlon"]) / 2
            else: continue
            diem.append((NFC(ten), lop, la, lo))
    return duong, diem

def khoa_duong(ten):
    """Các cách viết của tên đường trong văn bản (đã bỏ dấu): bỏ tiền tố 'đường/phố'; '29 tháng 3' ↔ '29/3'."""
    k = re.sub(r"^(?:đường|phố)\s+", "", vn(ten))
    ks = {k}
    m = re.fullmatch(r"(\d{1,2}) tháng (\d{1,2})", k)
    if m: ks |= {f"{m[1]}/{m[2]}", f"{m[1]} {m[2]}"}
    return {x for x in ks if len(x) >= 6 or "/" in x}

def cat_nhau(a1, a2, b1, b2):
    """Điểm cắt của hai đoạn thẳng (lat, lon) nếu có."""
    (y1, x1), (y2, x2), (y3, x3), (y4, x4) = a1, a2, b1, b2
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(d) < 1e-14: return None
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / d; u = -((x1 - x2) * (y1 - y3) - (y1 - y2) * (x1 - x3)) / d
    return (y1 + t * (y2 - y1), x1 + t * (x2 - x1)) if 0 <= t <= 1 and 0 <= u <= 1 else None

def moc_cho_du_an(du_an, phuong_quan=(), VB=None):
    """du_an: list dict có 'ten' (khóa chuẩn hóa), 'tam' [lat, lon], 'con'. phuong_quan: tên phường/quận (không coi là mốc).
    Trả {khóa: dict(n_van_ban, moc, trich)}."""
    import geopandas as gpd
    keys = {d["ten"] for d in du_an if d["con"]}
    if VB is None: VB = van_ban_du_an(keys)          # mặc định: chỉ phần CV + tin bị loại trước khử trùng lặp (cho công cụ hiển thị)
    duong, diem = chuan_bi_osm()
    HC = {vn(x) for x in phuong_quan} | {"đà nẵng", "quảng nam", "việt nam", "hội an", "dòng tiền", "bảng giá"}
    # đường: gộp các tên OSM có cùng cách viết chuẩn hóa ("Đường Trường Sa" = "Trường Sa")
    nhom = defaultdict(lambda: {"ten": [], "doan": []})
    for ten, segs in duong.items():
        ks = khoa_duong(ten)
        if not ks: continue
        chinh = re.sub(r"^(?:đường|phố)\s+", "", vn(ten))
        if chinh in HC: continue
        nhom[chinh]["ten"].append(ten); nhom[chinh]["doan"] += segs; nhom[chinh].setdefault("ks", set()).update(ks)
    G = [(max(v["ten"], key=len), v["ks"], v["doan"]) for v in nhom.values()]
    pts_d = np.array([p for _, _, segs in G for s in segs for p in s]); own_d = np.array([i for i, (_, _, segs) in enumerate(G) for s in segs for p in s])
    kp = []
    for ten, lop, la, lo in diem:
        k = vn(ten); kb = bo_dau(k)
        if len(k) >= 6 and len(k.split()) >= 2 and kb not in CHUNG and not set(kb.split()) <= CHUNG and k not in HC: kp.append((ten, lop, la, lo, k))
    pts_p = np.array([(x[2], x[3]) for x in kp])
    kc = lambda P, tam: np.hypot((P[:, 0] - tam[0]) * 111.0, (P[:, 1] - tam[1]) * 107.0)
    # tần suất trên toàn bộ văn bản của mọi dự án: tên xuất hiện ở > 12% số văn bản là tên chung chung (ví dụ "Mỹ Khê" nhắc như tiện ích), không dùng làm mốc
    TAT = [nt(t) for v in VB.values() for t in v]; df_cache = {}
    def pho_bien(k):
        if k not in df_cache: df_cache[k] = sum(f" {k} " in t for t in TAT) / max(len(TAT), 1)
        return df_cache[k] > 0.12
    out = {}
    for d in du_an:
        if not d["con"]: continue
        tam = tuple(d["tam"]); vb = VB.get(d["ten"], []); T = [nt(t) for t in vb]; n = len(T)
        rieng = norm_proj(d["ten"])                       # bỏ dấu; so với bo_dau(k) bên dưới
        moc, duong_nhac = [], []
        if n:
            gan = sorted(set(own_d[kc(pts_d, tam) <= 3.0]))
            co = {i: np.array([any(f" {k} " in t for k in G[i][1]) for t in T]) for i in gan}
            for i in gan:
                for j in gan:
                    if i != j and any(f" {kj} ".startswith(f" {ki} ") and kj != ki for ki in G[i][1] for kj in G[j][1]):
                        co[i] = co[i] & ~co[j]                    # "phạm văn" trong tin có "phạm văn đồng": không tính cho tên ngắn
            for i in gan:
                ten, ks, segs = G[i]
                c = int(co[i].sum())
                if c >= 2 and c / n >= 0.03 and not any(pho_bien(k) for k in ks):
                    doan = [s for s in segs if min(km(p, tam) for p in s) <= 3.0]
                    duong_nhac.append((ten, c, doan, ks))
            duong_nhac = sorted(duong_nhac, key=lambda x: -x[1])[:6]
            for ten, c, doan, ks in duong_nhac:
                pts = [p for s in doan for p in s]
                moc.append(dict(loai="đường", ten=ten, n=c, ty_le=round(c / n, 3),
                                b=[round(min(p[0] for p in pts), 5), round(min(p[1] for p in pts), 5), round(max(p[0] for p in pts), 5), round(max(p[1] for p in pts), 5)],
                                hinh=[[[round(a, 5), round(o, 5)] for a, o in s] for s in doan]))
            for i in range(len(duong_nhac)):                 # giao lộ giữa hai đường cùng được nhắc trong một tin
                for j in range(i + 1, len(duong_nhac)):
                    A, B = duong_nhac[i], duong_nhac[j]
                    cung = sum(any(f" {k} " in t for k in A[3]) and any(f" {k} " in t for k in B[3]) for t in T)
                    if cung < 2: continue
                    gl = [q for sa in A[2] for sb in B[2] for a1, a2 in zip(sa, sa[1:]) for b1, b2 in zip(sb, sb[1:]) for q in [cat_nhau(a1, a2, b1, b2)] if q]
                    if not gl: continue
                    q = min(gl, key=lambda q: km(q, tam))
                    if km(q, tam) <= 3.0:
                        moc.append(dict(loai="giao lộ", ten=f"{A[0]} × {B[0]}", n=cung, ty_le=round(cung / n, 3), la=round(q[0], 6), lo=round(q[1], 6)))
            dem = {}
            for i in np.flatnonzero(kc(pts_p, tam) <= 3.0):    # công trình, khu đất, điểm có tên được nhắc, trong vòng 3 km
                ten, lop, la, lo, k = kp[i]
                if len(rieng) >= 6 and (bo_dau(k) in rieng or rieng in bo_dau(k)): continue
                if k in dem and km((la, lo), tam) >= km((dem[k]["la"], dem[k]["lo"]), tam): continue
                c = dem[k]["n"] if k in dem else sum(f" {k} " in t for t in T)
                if c >= 2 and c / n >= 0.03 and not pho_bien(k):
                    dem[k] = dict(loai=lop, ten=ten, n=c, ty_le=round(c / n, 3), la=round(la, 6), lo=round(lo, 6))
            moc += sorted(dem.values(), key=lambda x: -x["n"])[:6]
        trich, thay = [], set()                              # câu có từ chỉ vị trí, che giá; tối đa 5 câu khác nhau
        for t in vb:
            for m in re.finditer(r"(?<![\wÀ-ỹ])" + CUE + r"(?![\wÀ-ỹ])", t, re.I):
                s = t[max(0, m.start() - 40): m.end() + 110].replace("\n", " ")
                s = GIA.sub("…", s); s = re.sub(r"\s+", " ", s).strip()
                k = bo_dau(s)[:60]
                if k in thay: continue
                thay.add(k); trich.append("…" + s + "…"); break
            if len(trich) >= 5: break
        out[d["ten"]] = dict(n_van_ban=n, moc=moc, trich=trich)
    return out


def van_ban_tat_ca(du_an_keys):
    """Cho tọa độ tự động (decision_log điểm 266): mọi tin của dự án trong df_scope_cc, KỂ CẢ tập khóa, cộng tin căn hộ bị loại trước khử trùng lặp.
    Chỉ dùng để đếm số lần nhắc tên đường bằng mã; không in, không lưu văn bản."""
    S = pd.read_parquet("data/processed/df_scope_cc.parquet", columns=["name", "description", "du_an"])
    out = defaultdict(list)
    for r in S.itertuples():
        if r.du_an in du_an_keys: out[r.du_an].append(NFC(r.name) + " . " + NFC(r.description))
    ngoai = van_ban_du_an(du_an_keys)                 # phần CV + tin bị loại; lấy riêng phần tin bị loại bằng cách bỏ văn bản trùng với df_scope_cc
    da_co = {k: set(v) for k, v in out.items()}
    for k, v in ngoai.items():
        out[k] += [t for t in v if t not in da_co.get(k, set())]
    return out
