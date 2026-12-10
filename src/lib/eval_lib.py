"""Khung đánh giá dùng chung: nạp dữ liệu, fold cố định, mã hóa vị trí không rò rỉ, chỉ số, bootstrap theo đơn vị.

Bốn kịch bản kiểm tra (cột trong results/w2/folds.parquet):
  fold_random : chia ngẫu nhiên tin. Đơn vị của tin kiểm tra thường đã có tin khác trong tập huấn luyện.
  fold_unit   : GroupKFold theo đơn vị đường × phường. Đoán cho con đường chưa từng thấy, trong phường đã biết.
  fold_ward   : GroupKFold theo phường. Đoán cho cả phường chưa từng thấy.
  fold_time   : 0 = huấn luyện (đăng đến 12/2025), 1 = kiểm tra (đăng từ 01/2026). Đoán cho tin tương lai.
"""
import sys, unicodedata
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]          # src/lib/eval_lib.py → gốc dự án
sys.path.insert(0, str(ROOT / "src" / "lib"))
from street_norm import norm_key

SEED = 42
SCHEMES = ["fold_random", "fold_unit", "fold_ward", "fold_time"]
SCHEME_VI = {"fold_random": "Ngẫu nhiên", "fold_unit": "Đường chưa thấy", "fold_ward": "Phường chưa thấy", "fold_time": "Tin tương lai"}
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()


def load_base() -> pd.DataFrame:
    """Một dòng mỗi tin, cùng thứ tự df_scope: y = ln(giá/m², triệu đồng), vị trí, đặc trưng bảng."""
    cols = ["property_type_name", "district_name", "ward_name", "street_name", "price_vnd", "area", "published_at", "house_direction"]
    p = ROOT / "df_scope.parquet"
    if not p.exists():                       # bản cũ đã chuyển vào archive/w2_archive/ ở giai đoạn 2 của PROTOCOL (12/11/2026)
        p = ROOT / "archive/w2_archive/df_scope.parquet"
    d = pd.read_parquet(p, columns=cols)
    b = pd.DataFrame({"scope_row": d.index, "y": np.log(d.price_vnd / d.area / 1e6), "ln_area": np.log(d.area)})
    b["loai"] = d.property_type_name.values
    b["la_dat"] = (d.property_type_name == "Đất").astype(int).values
    b["quan"] = d.district_name.map(NFC).values
    b["phuong"] = d.ward_name.map(NFC).values
    b["street_key"] = d.street_name.map(lambda s: norm_key(NFC(s))).values
    b["unit_cv"] = b.street_key + "|" + b.phuong       # đơn vị để chia fold và bootstrap (kể cả tin chỉ ở mức phường)
    b["thang_idx"] = ((d.published_at.dt.year - 2025) * 12 + d.published_at.dt.month - 6).values   # 0 = 06/2025
    b["huong"] = d.house_direction.astype(object).where(d.house_direction.notna(), "thieu").map(NFC).values
    t = pd.read_parquet(ROOT / "data/interim/tab_features.parquet").sort_values("scope_row")
    assert (t.scope_row.values == b.scope_row.values).all()
    for c in t.columns.difference(["scope_row"]):
        b[c] = t[c].values
    loc = pd.read_parquet(ROOT / "data/interim/listing_location.parquet").sort_values("scope_row")
    assert (loc.scope_row.values == b.scope_row.values).all() and (loc.id.values == b.id.values).all()
    b["unit_id"] = loc.unit_id.values
    b["muc_vi_tri"] = loc.muc_vi_tri.values
    # đặc trưng biến đổi (theo R5: mặt tiền chia căn bậc hai diện tích); hậu tố _g = chỉ dùng cột gốc
    for suf, f, r in [("", "frontage_width", "road_width"), ("_g", "frontage_width_goc", "road_width_goc")]:
        b["mt_tren_can_dt" + suf] = b[f] / np.exp(b.ln_area / 2)
        b["ln_road" + suf] = np.log(b[r])
    return b


# ---------- chỉ số ----------
def metrics(y, p) -> dict:
    """R²; MAE trên thang ln; sai số % trung vị của giá/m² (MdAPE)."""
    y, p = np.asarray(y), np.asarray(p)
    sse = ((y - p) ** 2).sum()
    return {"R2": 1 - sse / ((y - y.mean()) ** 2).sum(), "MAE_ln": np.abs(y - p).mean(), "MdAPE_pct": np.median(np.abs(np.exp(p - y) - 1)) * 100}


def bootstrap_r2(y, preds: dict, clusters, base=None, B=1000, seed=SEED) -> pd.DataFrame:
    """Khoảng tin cậy 95% của R² bằng cách lấy lại mẫu theo ĐƠN VỊ (các tin cùng đơn vị không độc lập).
    Nếu có base: thêm hiệu R² so với mô hình base trên cùng mẫu bootstrap (so sánh theo cặp)."""
    y = np.asarray(y)
    cl = pd.factorize(clusters)[0]
    K = cl.max() + 1
    n = np.bincount(cl, minlength=K)
    sy = np.bincount(cl, y, K)
    syy = np.bincount(cl, y * y, K)
    W = np.random.default_rng(seed).multinomial(K, np.ones(K) / K, size=B).astype(float)   # B × K: số lần mỗi đơn vị được lấy
    N, SY, SYY = W @ n, W @ sy, W @ syy
    sst = SYY - SY ** 2 / N
    R = {k: 1 - (W @ np.bincount(cl, (y - np.asarray(p)) ** 2, K)) / sst for k, p in preds.items()}
    rows = []
    for k, r in R.items():
        row = {"mô_hình": k, "R2_lo": np.percentile(r, 2.5), "R2_hi": np.percentile(r, 97.5)}
        if base is not None and base in R:
            dl = r - R[base]
            row |= {"dR2": dl.mean(), "dR2_lo": np.percentile(dl, 2.5), "dR2_hi": np.percentile(dl, 97.5)}
        rows.append(row)
    return pd.DataFrame(rows)


# ---------- mã hóa vị trí (empirical Bayes: nhóm ít tin thì co về nhóm cha) ----------
def _shrink(res, grp):
    """res: phần dư so với cấp cha. Trả dict nhóm -> hiệu ứng đã co, ước lượng phương sai bằng moment."""
    s = pd.DataFrame({"r": res, "g": grp}).groupby("g").r.agg(["mean", "count", "var"])
    dfw = (s["count"] - 1).clip(lower=0)
    s2w = (s["var"].fillna(0) * dfw).sum() / max(dfw.sum(), 1)
    between = max(np.average(s["mean"] ** 2, weights=s["count"]) - (s2w * len(s) / s["count"].sum()), 1e-6)
    return (s["mean"] * s["count"] / (s["count"] + s2w / between)).to_dict()


class LocationEncoder:
    """Mức giá lồng nhau quận → phường → đơn vị. te_* là mức giá TÍCH LŨY đến cấp đó; nhóm chưa thấy nhận mức của cấp cha."""
    LEVELS = [("quan", "te_quan"), ("phuong", "te_phuong"), ("unit_cv", "te_unit")]

    def fit(self, df, y):
        self.mu = float(np.mean(y))
        r = np.asarray(y, float) - self.mu
        self.maps = {}
        for col, name in self.LEVELS:
            m = _shrink(r, df[col].values)
            self.maps[name] = (col, m)
            r = r - df[col].map(m).fillna(0).values
        self.counts = df["unit_cv"].value_counts().to_dict()
        return self

    def transform(self, df):
        o = pd.DataFrame(index=df.index)
        tot = np.full(len(df), self.mu)
        for name, (col, m) in self.maps.items():
            tot = tot + df[col].map(m).fillna(0).values
            o[name] = tot
        o["n_unit_train"] = df["unit_cv"].map(self.counts).fillna(0).values
        return o


def inner_splits(df, scheme, k=5, seed=SEED):
    """Chia trong tập huấn luyện CÙNG KIỂU với kịch bản ngoài, để đặc trưng mã hóa vị trí của tin huấn luyện
    có phân phối giống tin kiểm tra (không dạy mô hình tin quá mức vào mức giá đơn vị khi kiểm tra không có)."""
    from sklearn.model_selection import KFold, GroupKFold
    idx = np.arange(len(df))
    if scheme in ("fold_random", "fold_time"):
        return list(KFold(k, shuffle=True, random_state=seed).split(idx))
    g = df["unit_cv" if scheme == "fold_unit" else "phuong"].values
    return list(GroupKFold(k, shuffle=True, random_state=seed).split(idx, groups=g))


def location_features(tr, te, y_tr, scheme):
    """Đặc trưng vị trí cho train (ngoài fold trong) và test (từ toàn bộ train)."""
    parts = []
    for a, b in inner_splits(tr, scheme):
        parts.append(LocationEncoder().fit(tr.iloc[a], y_tr[a]).transform(tr.iloc[b]))
    Xtr = pd.concat(parts).loc[tr.index]
    Xte = LocationEncoder().fit(tr, y_tr).transform(te)
    return Xtr, Xte


def iter_folds(folds: pd.DataFrame, scheme):
    v = folds[scheme].values
    if scheme == "fold_time":
        yield 1, np.flatnonzero(v == 0), np.flatnonzero(v == 1)
    else:
        for f in sorted(np.unique(v)):
            yield f, np.flatnonzero(v != f), np.flatnonzero(v == f)


def load_folds() -> pd.DataFrame:
    p = ROOT / "results/w2/folds.parquet"
    if not p.exists():                       # bản cũ đã chuyển vào archive/w2_archive/ (12/11/2026)
        p = ROOT / "archive/w2_archive/folds.parquet"
    return pd.read_parquet(p).sort_values("scope_row")


def tab_features_version() -> str:
    """Phiên bản bảng đặc trưng = thời điểm sửa file (mtime) + 8 ký tự đầu md5 nội dung."""
    import hashlib, datetime
    p = ROOT / "data/interim/tab_features.parquet"
    mt = datetime.datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
    return f"{mt} md5:{hashlib.md5(p.read_bytes()).hexdigest()[:8]}"


def record(rows, path=ROOT / "results/w2/results.csv"):
    """CHỈ THÊM dòng vào bảng chung, không xóa/ghi đè dòng cũ (kể cả cùng mô_hình, kịch_bản).
    Mỗi dòng mới có thời điểm chạy và phiên bản tab_features; dòng ghi trước 11/11/2026 để trống hai cột này.
    Muốn lấy kết quả mới nhất: sắp theo thời_điểm_chạy rồi giữ dòng cuối mỗi (mô_hình, kịch_bản)."""
    import datetime
    new = pd.DataFrame(rows)
    new["thời_điểm_chạy"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    new["phiên_bản_tab_features"] = tab_features_version()
    if path.exists():
        old = pd.read_csv(path)
        new = pd.concat([old, new], ignore_index=True)
    new.to_csv(path, index=False, encoding="utf-8-sig")



# =====================================================================================================
# PROTOCOL bản 1 (thêm 12/11/2026, giai đoạn 2). Mọi hàm dưới đây dùng df_scope_p1 và các file _p1.
# =====================================================================================================
import hashlib, json, subprocess, datetime

P1_FILES = {"df_scope_p1": "data/processed/df_scope_p1.parquet", "groups_p1": "results/w2/groups_p1.parquet", "folds_p1": "results/w2/folds_p1.parquet",
            "tab_features_p1": "data/interim/tab_features_p1.parquet", "listing_location_p1": "data/interim/listing_location_p1.parquet",
            "unit_xy_p1": "data/interim/unit_xy_p1.parquet", "osm_p1": "data/interim/listing_osm_features_p1.parquet", "sat_p1": "data/interim/sat/listing_sat_p1.parquet"}
SCHEMES_P1 = {"don_vi": "fold_don_vi_s42", "ngau_nhien": "fold_ngau_nhien", "phuong": "fold_phuong", "thoi_gian": "fold_thoi_gian"}
SCHEME_P1_VI = {"don_vi": "Đơn vị chưa thấy", "ngau_nhien": "Ngẫu nhiên", "phuong": "Phường chưa thấy", "thoi_gian": "Tin tương lai"}


def md5_file(rel) -> str:
    return hashlib.md5((ROOT / rel).read_bytes()).hexdigest()


def md5_inputs(keys=None) -> dict:
    """md5 của các file đầu vào tầng 1 và tầng 3 (PROTOCOL 4.3)."""
    return {k: md5_file(v) for k, v in P1_FILES.items() if keys is None or k in keys}


def load_p1(with_osm=False, with_sat=False) -> pd.DataFrame:
    """Một dòng mỗi tin của df_scope_p1 (thứ tự scope_row): y = ln(giá/m², triệu đồng), vị trí, nhóm, fold, đặc trưng bảng, tọa độ;
    tùy chọn OSM, ảnh. Cột `tap` = "cv" | "khoa"; mọi so sánh chỉ dùng tap == "cv" (PROTOCOL 1.8)."""
    import warnings
    warnings.filterwarnings("ignore", category=pd.errors.PerformanceWarning)     # thêm cột lần lượt; gom lại bằng copy() ở cuối
    d = pd.read_parquet(ROOT / P1_FILES["df_scope_p1"])
    b = pd.DataFrame({"scope_row": d.index, "id": d.id.values, "raw_row": d.raw_row.values,
                      "y": np.log(d.price_vnd / d.area / 1e6).values, "ln_area": np.log(d.area).values})
    b["loai"] = d.property_type_name.values
    b["la_dat"] = (d.property_type_name == "Đất").astype(int).values
    b["quan"] = d.district_name.map(NFC).values
    b["thang_idx"] = ((d.published_at.dt.year - 2025) * 12 + d.published_at.dt.month - 6).values      # 0 = 06/2025
    b["huong"] = d.house_direction.astype(object).where(d.house_direction.notna(), "thieu").map(NFC).values

    def join(key, cols=None, drop=("scope_row",)):
        t = pd.read_parquet(ROOT / P1_FILES[key]).sort_values("scope_row").reset_index(drop=True)
        assert (t.scope_row.values == b.scope_row.values).all() and (t.id.values == b.id.values).all(), key
        for c in (cols or [c for c in t.columns if c not in drop and c != "id"]):
            b[c] = t[c].values
    join("groups_p1", ["unit_cv", "phuong", "nhom_tai_san", "nhom_don_vi"])
    join("folds_p1", None, drop=("scope_row", "raw_row"))
    join("tab_features_p1")
    join("listing_location_p1", ["unit_id", "muc_vi_tri", "ly_do"])
    join("unit_xy_p1", ["x", "y_utm", "xy_muc_phuong"])
    # đặc trưng biến đổi (như load_base): mặt tiền / √diện tích (không log), ln độ rộng đường; hậu tố _g = chỉ cột gốc đã làm sạch
    fg = b.frontage_width_goc.where(b.mat_tien_goc_sau_lt3 == 0)      # cột gốc mặt tiền làm chiều sâu < 3 m coi là trống (PROTOCOL 3.2)
    for suf, f, r in [("", b.frontage_width, b.road_width), ("_g", fg, b.road_width_goc)]:
        b["mt_tren_can_dt" + suf] = f / np.exp(b.ln_area / 2)
        b["ln_road" + suf] = np.log(r)
    fl = pd.read_parquet(ROOT / "results/w2/flags_p1.parquet").sort_values("scope_row")
    assert (fl.id.values == b.id.values).all()
    for c in ["gia_m2_bien", "nhieu_so_m2"]:
        b[c] = fl[c].values
    if with_osm:
        join("osm_p1")
    if with_sat:
        t = pd.read_parquet(ROOT / P1_FILES["sat_p1"]).sort_values("scope_row").reset_index(drop=True)
        assert (t.id.values == b.id.values).all()
        for c in t.columns:
            if c not in ("scope_row", "id", "dac_trung_muc_phuong"):
                b[c] = t[c].values
    return b.copy()


def cluster_p1(b: pd.DataFrame, scheme: str):
    """Đơn vị lấy mẫu lại cho bootstrap (PROTOCOL 1.10): phường chưa thấy → phường; kịch bản khác → nhóm đơn vị."""
    return (b.phuong if scheme == "phuong" else b.nhom_don_vi).values


def bootstrap_p1(y, preds: dict, b: pd.DataFrame, scheme: str, base=None, B=1000, seed=SEED) -> pd.DataFrame:
    """b: các dòng tương ứng với y (đã lọc giống y)."""
    return bootstrap_r2(y, preds, cluster_p1(b, scheme), base=base, B=B, seed=seed)


def iter_folds_p1(b: pd.DataFrame, col: str):
    """Chỉ phần CV. Trả (fold, chỉ số học, chỉ số kiểm tra) theo vị trí dòng của b."""
    cv = (b.tap == "cv").values
    v = b[col].values
    if col == "fold_thoi_gian":
        yield 1, np.flatnonzero(cv & (v == 0)), np.flatnonzero(cv & (v == 1))
    else:
        for f in sorted(np.unique(v[cv])):
            yield f, np.flatnonzero(cv & (v != f)), np.flatnonzero(cv & (v == f))


def location_features_p1(tr, te, y_tr, scheme, k=5, seed=SEED):
    """Mức giá khu vực trong fold (như location_features), chia fold trong theo đúng nhóm của kịch bản p1:
    đơn vị → nhóm đơn vị; phường → phường; ngẫu nhiên, tin tương lai → nhóm tài sản."""
    from sklearn.model_selection import GroupKFold
    col = {"don_vi": "nhom_don_vi", "phuong": "phuong"}.get(scheme, "nhom_tai_san")
    sp = GroupKFold(k, shuffle=True, random_state=seed).split(np.arange(len(tr)), groups=tr[col].values)
    parts = [LocationEncoder().fit(tr.iloc[a], y_tr[a]).transform(tr.iloc[c]) for a, c in sp]
    return pd.concat(parts).loc[tr.index], LocationEncoder().fit(tr, y_tr).transform(te)


def git_commit(root=None) -> str:
    """Commit hiện tại; thêm '+sua_chua_commit' nếu có file .py ĐÃ THEO DÕI bị sửa mà chưa commit.
    File .py chưa theo dõi (mới tạo, chưa git add) không tính (sửa 12/11/2026, giai đoạn 4; trước đó tính cả, xem decision_log)."""
    root = root or ROOT
    try:
        h = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no", "--", "*.py"], cwd=root,
                               capture_output=True, text=True).stdout.strip()
        return h + ("+sua_chua_commit" if dirty else "")
    except Exception:
        return "khong_ro"


REGISTRY = ROOT / "results/w2/registry.csv"
REGISTRY_COLS = ["run_id", "thoi_diem", "git_commit", "md5_df_scope_p1", "md5_groups_p1", "md5_folds_p1", "md5_tab_features_p1", "md5_osm_p1",
                 "md5_sat_p1", "md5_unit_xy_p1", "bac", "kich_ban", "lan_chia", "seed", "n", "R2", "MdAPE_pct", "oof_path", "ghi_chu"]


def record_registry(rows, path=REGISTRY):
    """Sổ kết quả PROTOCOL 4.3: CHỈ GHI THÊM. rows: list dict có bac, kich_ban, lan_chia, seed, n, R2, MdAPE_pct, oof_path (ghi_chu tùy chọn)."""
    m = md5_inputs()
    now = datetime.datetime.now()
    run_id = now.strftime("%Y%m%d_%H%M%S_") + hashlib.md5(str(now.timestamp()).encode()).hexdigest()[:6]
    new = pd.DataFrame([{**{c: None for c in REGISTRY_COLS}, "run_id": run_id, "thoi_diem": now.strftime("%Y-%m-%d %H:%M:%S"), "git_commit": git_commit(),
                         "md5_df_scope_p1": m["df_scope_p1"], "md5_groups_p1": m["groups_p1"], "md5_folds_p1": m["folds_p1"],
                         "md5_tab_features_p1": m["tab_features_p1"], "md5_osm_p1": m["osm_p1"], "md5_sat_p1": m["sat_p1"],
                         "md5_unit_xy_p1": m["unit_xy_p1"], **r} for r in rows])[REGISTRY_COLS]
    if Path(path).exists():
        new = pd.concat([pd.read_csv(path), new], ignore_index=True)
    new.to_csv(path, index=False, encoding="utf-8-sig")
    return run_id


def save_oof(df: pd.DataFrame, path):
    """Lưu dự đoán ngoài fold kèm md5 đầu vào (file .json cùng tên) để kiểm khi đọc lại (PROTOCOL 4.4)."""
    path = Path(path) if Path(path).is_absolute() else ROOT / path
    df.to_parquet(path)
    json.dump({"md5": md5_inputs(), "git_commit": git_commit()}, open(str(path) + ".json", "w", encoding="utf-8"), indent=1)


def read_oof(path, must_match=("df_scope_p1", "folds_p1", "groups_p1")) -> pd.DataFrame:
    """Đọc OOF; dừng (AssertionError) nếu md5 lúc ghi của df_scope_p1 / folds_p1 / groups_p1 khác md5 hiện tại."""
    path = Path(path) if Path(path).is_absolute() else ROOT / path
    meta = json.load(open(str(path) + ".json", encoding="utf-8"))
    now = md5_inputs(must_match)
    bad = {k: (meta["md5"].get(k), now[k]) for k in must_match if meta["md5"].get(k) != now[k]}
    assert not bad, f"md5 đầu vào lệch, không được ghép OOF: {bad}"
    return pd.read_parquet(path)
