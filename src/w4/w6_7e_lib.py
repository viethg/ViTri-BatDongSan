# 7e (decision_log điểm 342, 346): 15 cột điều chế. Regex đúng như src/w4/chan_doan_phan_du_v7.py (kiem_trung() so với mã nguồn file đó).
import re, unicodedata
import numpy as np, pandas as pd
from eval_lib import ROOT

S = r"<số>"
CO = {
    "hem_xe_hoi": ("hẻm/kiệt/ngõ xe hơi (ô tô)", r"(hẻm|kiệt|ngõ|đường)\s+(xe hơi|ô\s?tô|oto|xe tải)|(xe hơi|ô\s?tô|oto)\s+(vào|đỗ|đậu|tận|tránh|thông)"),
    "no_hau": ("nở hậu", r"nở hậu"),
    "top_hau": ("tóp hậu", r"tóp hậu|thóp hậu|móp hậu"),
    "lo_goc": ("lô góc / hai mặt tiền", rf"lô góc|căn góc|nhà góc|hai mặt tiền|{S} mặt tiền|hai mặt kiệt|{S} mặt kiệt|hai mặt hẻm|{S} mặt hẻm"),
    "so_rieng": ("sổ hồng/sổ đỏ riêng", r"sổ (hồng |đỏ )?riêng"),
    "chinh_chu": ("chính chủ", r"chính chủ"),
    "ban_gap": ("cần bán gấp / cắt lỗ", r"bán gấp|cắt lỗ|bán lỗ|ngộp|kẹt tiền|giảm sâu|hạ giá"),
    "nha_nat_dat_trong": ("nhà nát / đất trống", r"nhà nát|nhà cũ|đất trống|tiện xây mới"),
    "kinh_doanh": ("kinh doanh / buôn bán", r"kinh doanh|buôn bán"),
    "view": ("view sông/biển/hồ/công viên", r"(view|nhìn ra|hướng ra)\s+(sông|biển|hồ|công viên)"),
    "phap_ly_yeu": ("pháp lý chưa hoàn chỉnh", r"vi bằng|giấy tay|chưa (có )?sổ|sổ chung|đồng sở hữu|chờ sổ"),
    "thang_may": ("thang máy", r"thang máy"),
    "dong_tien": ("đang cho thuê / dòng tiền", r"đang cho thuê|dòng tiền|thu nhập (hàng|mỗi) tháng"),
}
DC_COLS = ["dc_do_sau_lo", "dc_dien_tich_san"] + [f"dc_{k}" for k in CO]


def kiem_trung():
    """Regex ở đây trùng nguyên văn regex của chan_doan_phan_du_v7.py."""
    src = open(ROOT / "src/w4/chan_doan_phan_du_v7.py", encoding="utf-8").read()
    i = src.index("CO = {"); j = src.index("\n}\n", i) + 3
    g = {"S": S}; exec(src[i:j], g)
    assert g["CO"] == CO, "regex 7e khác regex của phép đo phần dư"
    return True


def dieu_che(B, txt):
    """B: các dòng (ln_area, mt_tren_can_dt, floor_count); txt: văn bản đã che, chữ thường NFC, cùng thứ tự. Trả DataFrame 15 cột."""
    area = np.exp(B.ln_area.values)
    out = {"dc_do_sau_lo": np.sqrt(area) / B.mt_tren_can_dt.values,
           "dc_dien_tich_san": np.where(B.floor_count.values >= 1, area * B.floor_count.values, np.nan)}
    for k, (_, rg) in CO.items():
        p = re.compile(rg)
        out[f"dc_{k}"] = np.array([1.0 if p.search(t) else 0.0 for t in txt])
    return pd.DataFrame(out, index=B.index)[DC_COLS]


# ---------- điểm Ridge TF-IDF (cấu hình 7e, điểm 346) và lưu theo lần chia (điểm 348, 352) ----------
TOK = r"(?u)<số>|<đv>|\b\w+\b"


def tfidf():
    from sklearn.feature_extraction.text import TfidfVectorizer
    return TfidfVectorizer(lowercase=True, token_pattern=TOK, ngram_range=(1, 3), min_df=20, max_df=0.5, max_features=50000,
                           sublinear_tf=True, norm="l2", dtype=np.float32)


def diem_mot(b, txt, y, tr, te, alpha=3.0, seed=42):
    """Một cặp (tin học tr, tin chấm te): điểm tin học từ 5 fold trong lồng nhau theo nhom_don_vi; điểm tin te từ TF-IDF + Ridge khớp trên toàn tr.
    Dùng cho phần CV (diem_ridge) và cho tập khóa (src/w4/cham_tap_khoa.py, SPEC_7E mục 7). y chỉ được đọc ở tr."""
    from sklearn.linear_model import Ridge
    from sklearn.model_selection import GroupKFold
    def kc(a_idx, c_idx):
        vec = tfidf(); Xa = vec.fit_transform(txt[a_idx]); Xc = vec.transform(txt[c_idx])
        return Ridge(alpha=alpha).fit(Xa, y[a_idx]).predict(Xc)
    s_tr = np.full(len(tr), np.nan)
    for a_i, c_i in GroupKFold(5, shuffle=True, random_state=seed).split(tr, groups=b.nhom_don_vi.values[tr]):
        s_tr[c_i] = kc(tr[a_i], tr[c_i])
    assert np.isfinite(s_tr).all()
    return s_tr, kc(tr, te)


def diem_ridge(b, txt, y, col, alpha=3.0, seed=42):
    """{fold: (điểm tin học từ fold trong lồng nhau theo nhom_don_vi, điểm tin kiểm tra từ mô hình khớp trên toàn tin học)}, như w6_7e_phep_thu.py."""
    from eval_lib import iter_folds_p1
    out = {}
    for f, tr, te in iter_folds_p1(b, col):
        s_tr, s_te = diem_mot(b, txt, y, tr, te, alpha=alpha, seed=seed)
        out[f] = (tr, s_tr, te, s_te)
    return out


def luu_diem(b, S, col, commit):
    """cache/w4/7e_diem_ridge__<col>.parquet (+ .json md5)."""
    import json, hashlib
    rows = []
    for f, (tr, s_tr, te, s_te) in S.items():
        rows.append(pd.DataFrame({"fold": f, "vai_tro": "hoc", "scope_row": b.scope_row.values[tr], "diem": s_tr}))
        rows.append(pd.DataFrame({"fold": f, "vai_tro": "kiem_tra", "scope_row": b.scope_row.values[te], "diem": s_te}))
    p = ROOT / f"cache/w4/7e_diem_ridge__{col}.parquet"; p.parent.mkdir(parents=True, exist_ok=True)
    pd.concat(rows).to_parquet(p, index=False)
    md5 = lambda q: hashlib.md5((ROOT / q).read_bytes()).hexdigest()
    meta = {"md5_file": md5(p.relative_to(ROOT)), "lan_chia": col, "git_commit": commit, "alpha": 3.0,
            "md5_dau_vao": {q: md5(q) for q in ["cache/w4/2b_van_ban_che.parquet", "results/w2/folds_p1.parquet", "results/w2/groups_p1.parquet",
                                                 "data/processed/df_scope_p1.parquet"]}}
    json.dump(meta, open(str(p) + ".json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return meta["md5_file"]


# ---------- mức giá theo tên đường (PT điểm 352) ----------
def _te_duong_fit_transform(fit_df, y_fit, tgt_df):
    from eval_lib import LocationEncoder, _shrink
    enc = LocationEncoder().fit(fit_df, y_fit)
    res = np.asarray(y_fit, float) - enc.transform(fit_df).te_phuong.values
    co = (fit_df.muc_vi_tri != "phuong").values
    k_fit = fit_df.unit_cv.str.split("|").str[0].values
    m = _shrink(res[co], k_fit[co])
    k_t = pd.Series(tgt_df.unit_cv.str.split("|").str[0].values)
    v = enc.transform(tgt_df).te_phuong.values + k_t.map(m).fillna(0).values
    v[(tgt_df.muc_vi_tri == "phuong").values] = np.nan
    return v


def te_duong(tr_df, y_tr, te_df, k=5, seed=42):
    """Tin học: ngoài fold trong (GroupKFold theo nhom_don_vi, như location_features_p1); tin kiểm tra: khớp trên toàn tin học."""
    from sklearn.model_selection import GroupKFold
    v_tr = np.full(len(tr_df), np.nan)
    for a, c in GroupKFold(k, shuffle=True, random_state=seed).split(np.arange(len(tr_df)), groups=tr_df.nhom_don_vi.values):
        v_tr[c] = _te_duong_fit_transform(tr_df.iloc[a], y_tr[a], tr_df.iloc[c])
    return v_tr, _te_duong_fit_transform(tr_df, y_tr, te_df)
