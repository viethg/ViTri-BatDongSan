"""Thư viện tầng 1 theo PROTOCOL.md bản 1 (giai đoạn 1, 12/11/2026).

Mọi quy tắc ở đây CHÉP NGUYÊN VĂN từ code đã chạy, để phễu mới dùng đúng logic cũ:
  - lọc tin thuê, loại hình, ô trống: notebook src/w1/R2_phieu_du_lieu.ipynb (ô bước 1, 2, 4);
  - khử trùng lặp quy tắc A: src/w1/R2_phieu_du_lieu.ipynb, chuỗi DEDUP_SRC (norm_text, components, dedup_labels, dedup);
  - diện tích sàn "nghi mạnh" và số m² trong mô tả: src/w2/step_mentor_checks.py dòng 24–38, 70–75, 94–108, 116.
p1_build_scope.py kiểm hồi quy: chạy lại phễu cũ bằng các hàm này phải ra đúng df_scope.parquet (50.537 tin) và đúng 136 tin nghi mạnh.
"""
import re, unicodedata
import numpy as np, pandas as pd

SEED = 42
KEEP_TYPES = ["Đất", "Nhà", "Biệt thự/Nhà liền kề", "Shophouse"]
HOUSE = ["Nhà", "Biệt thự/Nhà liền kề", "Shophouse"]


# ---------- bước 1, 2, 4 (notebook R2) ----------
def rx(series, pat):
    # Khớp regex bằng module re (Unicode); không dùng str.contains vì pandas 3 dùng RE2, \b chỉ hiểu ASCII.
    return series.fillna("").astype(object).map(lambda t: re.search(pat, t) is not None)

def is_rent(name: pd.Series) -> pd.Series:
    """Tên BẮT ĐẦU bằng 'cho thuê / cần thuê / thuê ...' và không có chữ 'bán / sang nhượng / chuyển nhượng'."""
    has_sale = rx(name, r"(?i)\b(?:bán|sang\s*nhượng|chuyển\s*nhượng)\b")
    starts_rent = rx(name, r"(?i)^[\W_]*(?:cần\s+|nhận\s+)?(?:cho\s*thuê|thuê)\b")
    return starts_rent & ~has_sale

def blank(s: pd.Series) -> pd.Series:
    return s.isna() | (s.fillna("").str.strip() == "")


# ---------- bước 7: khử trùng lặp quy tắc A (DEDUP_SRC của notebook R2, nguyên văn) ----------
def norm_text(s, keep_digits=True):
    # Chuẩn hóa: NFC, chữ thường, ký tự không phải chữ/số -> khoảng trắng, gộp khoảng trắng.
    # keep_digits=True: GIỮ chữ số (số nhà, diện tích, giá nằm trong chữ số).
    s = unicodedata.normalize("NFC", s if isinstance(s, str) else "").lower()
    s = re.sub(r"[\W_]+" if keep_digits else r"[\W_\d]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def components(n, key_series_list):
    # Union-find: nối các dòng cùng khóa (bỏ khóa None) -> nhãn thành phần liên thông.
    parent = np.arange(n)
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for keys in key_series_list:
        first = {}
        for i, k in enumerate(keys):
            if k is None:
                continue
            j = first.setdefault(k, i)
            if j != i:
                ra, rb = find(i), find(j)
                if ra != rb:
                    parent[rb] = ra
    return np.array([find(i) for i in range(n)])

RE_NUM_STREET = re.compile(r"^\s*(số\s*)?\d+\s*$", re.IGNORECASE)   # tên đường chỉ gồm số: "10", "Số 5"

def dedup_labels(d, strict=True, min_desc_len=50, numeric_guard=False, use_desc=True, use_attr=True):
    """Như notebook R2; thêm use_desc/use_attr (mặc định True = đúng quy tắc A) để đo phương án 'chỉ khớp mô tả'."""
    desc = d.description.fillna("").map(lambda s: norm_text(s, keep_digits=strict))
    k_desc = [x if len(x) >= min_desc_len else None for x in desc]
    street = d.street_name.fillna("").str.strip().str.lower()
    ward = d.ward_name.fillna("").str.strip().str.lower()
    if strict:   # cùng (đường, phường, giá, diện tích)
        k_attr = [(a, b, p, ar) for a, b, p, ar in zip(street, ward, d.price_vnd, d.area)]
    else:        # lỏng: bỏ diện tích
        k_attr = [(a, b, p) for a, b, p in zip(street, ward, d.price_vnd)]
    if numeric_guard:   # đường kiểu số: KHÔNG gộp theo thuộc tính, chỉ gộp khi mô tả chuẩn hóa giống nhau
        k_attr = [None if RE_NUM_STREET.match(s) else k for s, k in zip(street, k_attr)]
    keys = ([k_desc] if use_desc else []) + ([k_attr] if use_attr else [])
    return components(len(d), keys), k_desc, k_attr

def dedup(d, strict=True, numeric_guard=False, **kw):
    lab, _, _ = dedup_labels(d, strict, numeric_guard=numeric_guard, **kw)
    d = d.assign(_grp=lab).sort_values("published_at", kind="stable", na_position="first")
    return d.drop_duplicates("_grp", keep="last").drop(columns="_grp")   # giữ tin mới nhất mỗi nhóm


# ---------- bước 6: diện tích sàn (src/w2/step_mentor_checks.py, nguyên văn) ----------
NUM = r"(\d{1,3}(?:[.,]\d{3})+|\d+(?:[.,]\d+)?)"
RE_M2 = re.compile(NUM + r"\s*(?:m2|m²|m\^2|mét\s*vuông|met\s*vuong|m\s*vuông)", re.IGNORECASE)
def to_num(s):
    if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", s):        # 1.200 hoặc 1,200 → nghìn
        return float(re.sub(r"[.,]", "", s))
    return float(s.replace(",", "."))
def m2_values(t):
    return [to_num(m.group(1)) for m in RE_M2.finditer(t)]
close = lambda a, v, tol: abs(a - v) <= tol * max(a, 1e-9)
RE_FLOOR_LAB = re.compile(r"(?:\bDTSD\b|diện\s*tích\s*sử\s*dụng|tổng\s*(?:diện\s*tích|dt)\s*sàn|\b(?:DT|diện\s*tích)\s*sàn|\bDTS\b)[^\d]{0,20}?" + NUM, re.IGNORECASE)
RE_LAND_LAB = re.compile(r"(?:\b(?:DT|diện\s*tích)\s*(?:đất|công\s*nhận|sổ|thổ\s*cư)|\bDTCN\b)[^\d]{0,20}?" + NUM, re.IGNORECASE)

def distinct(v):
    out = []
    for x in sorted(v):
        if x >= 10 and not any(close(x, y, 0.02) for y in out):
            out.append(x)
    return out

def floors_match(a, fc, v):
    if not (fc >= 2):
        return False
    return any((not close(a, x, 0.05)) and close(a, fc * x, 0.05) for x in v if x >= 10)

def floor_area_flags(desc: pd.Series, area: pd.Series, floor_count: pd.Series) -> pd.DataFrame:
    """Trả các cột của mục Q/C: n_so_m2, dt_bang_so_san, dt_bang_so_dat, dt_bang_tang_x_so, nghi_manh.
    desc = MÔ TẢ (không gồm tiêu đề); floor_count = số tầng hợp nhất (cột gốc đã làm sạch, regex bổ sung)."""
    desc = desc.fillna("")
    dv = desc.map(m2_values).map(distinct)
    fl = desc.map(lambda t: [to_num(m.group(1)) for m in RE_FLOOR_LAB.finditer(t)])
    ld = desc.map(lambda t: [to_num(m.group(1)) for m in RE_LAND_LAB.finditer(t)])
    o = pd.DataFrame(index=desc.index)
    o["n_so_m2"] = dv.map(len)
    o["dt_bang_so_san"] = [any(close(a, v, 0.02) for v in vs if v >= 10) for a, vs in zip(area, fl)]
    o["dt_bang_so_dat"] = [any(close(a, v, 0.02) for v in vs if v >= 10) for a, vs in zip(area, ld)]
    o["dt_bang_tang_x_so"] = [floors_match(a, fc, v) for a, fc, v in zip(area, floor_count, dv)]
    o["nghi_manh"] = (o.dt_bang_tang_x_so | o.dt_bang_so_san) & ~o.dt_bang_so_dat
    return o


# ---------- nhóm (PROTOCOL 1.6) ----------
def norm_title(s):
    """Tiêu đề chuẩn hóa: NFC, chữ thường, gộp khoảng trắng."""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", s if isinstance(s, str) else "").lower()).strip()


# ---------- gán nhóm vào fold (PROTOCOL 1.9) ----------
def greedy_folds(groups, k=5, seed=SEED, shuffle=True):
    """Xáo thứ tự nhóm theo seed (hoặc không xáo: xếp nhóm lớn trước), rồi lần lượt đưa mỗi nhóm vào fold đang có ít tin nhất.
    Trả mảng fold cho từng dòng."""
    g = pd.Series(groups)
    size = g.value_counts()
    if shuffle:
        order = size.index.to_numpy()[np.random.default_rng(seed).permutation(len(size))]
    else:
        order = size.sort_values(ascending=False, kind="stable").index.to_numpy()
    load = np.zeros(k, int); fold_of = {}
    for grp in order:
        f = int(np.argmin(load)); fold_of[grp] = f; load[f] += size[grp]
    return g.map(fold_of).to_numpy()
