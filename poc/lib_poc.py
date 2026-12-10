"""PoC định giá nhà đất Đà Nẵng: lõi tính đặc trưng v8 cho MỘT tin, dự đoán, khoảng 90% (Đà Nẵng U0; TP. HCM, Hà Nội: phần dư OOF, điểm 404), SHAP theo nhóm, cụm từ (docs/app/SPEC_POC.md mục 2).

Không học lại gì. Mô hình là v8 đã chấm tập khóa (bản sao trong poc/data/, md5 kiểm lúc nạp).
Mọi logic đặc trưng là hàm có sẵn của dự án; đoạn mã nằm trong script (import sẽ chạy cả script và ghi file) được lấy
NGUYÊN VĂN bằng exec, md5 đoạn mã phải trùng md5 ghi lúc xuất dữ liệu.

Ba dạng văn bản (không được lẫn):
  T_tho        = rex.norm_text(tiêu đề, mô tả)                     → regex đặc trưng bảng (rex.extract)
  T_che        = che(tiêu đề + " . " + mô tả)                      → nhúng câu (giữ hoa thường, như cache/w4/2b_van_ban_che.parquet)
  T_che_thuong = unicodedata.normalize("NFC", T_che).lower()       → TF-IDF + Ridge, 15 cột điều chế (như cham_tap_khoa.py dòng 225)
Chạy từ thư mục gốc, bằng C:\\Users\\ADMIN\\miniconda3\\python.exe.
"""
import os, sys, re, json, hashlib, pickle, unicodedata
from functools import lru_cache
from pathlib import Path
os.environ.setdefault("HF_HUB_OFFLINE", "1"); os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
ROOT = Path(__file__).resolve().parents[1]
for _p in ("src/lib", "src/w4"):
    if str(ROOT / _p) not in sys.path: sys.path.insert(0, str(ROOT / _p))
import numpy as np, pandas as pd
import regex_extract as rex
from street_norm import norm_key
from eval_lib import LocationEncoder, NFC
from features import OSM_P1
import w6_7e_lib as E7
import w6_tfidf_nhanh as TN

DATA = ROOT / "poc/data"
SEED = 42
md5_file = lambda p: hashlib.md5(Path(p).read_bytes()).hexdigest()
md5_str = lambda s: hashlib.md5(s.encode("utf-8")).hexdigest()


# ======================================================================= đoạn mã lấy nguyên văn
def _doan_che():
    """Như src/w4/che_nhung_tap_khoa.py: từ 'SO = "<số>"' đến hết hàm che của src/w4/w4_2b_che.py."""
    src = (ROOT / "src/w4/w4_2b_che.py").read_text(encoding="utf-8")
    i = src.index("def che(t):"); j = src.index("\n    return t\n", i) + len("\n    return t\n")
    return src[src.index('SO = "<số>"'):j]


def _doan_tab():
    """src/w2/p1_tab_features.py: RANGE, bảng cột gốc trong khoảng hợp lệ (raw), area, x10, merge (đến trước '# chuỗi cấu hình')."""
    src = (ROOT / "src/w2/p1_tab_features.py").read_text(encoding="utf-8")
    i = src.index("RANGE = {"); j = src.index("\n# chuỗi cấu hình", i)
    return src[i:j]


def _doan_nhan():
    """src/w4/w6_shap_v8.py: bảng nhãn tiếng Việt NHAN … hàm nhan (đến trước DON_VI)."""
    src = (ROOT / "src/w4/w6_shap_v8.py").read_text(encoding="utf-8")
    i = src.index("NHAN = {"); j = src.index("\nDON_VI = {", i)
    return src[i:j]


DOAN = {"che": _doan_che(), "tab": _doan_tab(), "nhan": _doan_nhan()}
DOAN_MD5 = {k: md5_str(v) for k, v in DOAN.items()}
_g = {"re": re, "unicodedata": unicodedata}; exec(DOAN["che"], _g); che = _g["che"]
_CODE_TAB = compile(DOAN["tab"], "src/w2/p1_tab_features.py[RANGE..merge]", "exec")
_g = {"E": E7, "np": np}; exec(DOAN["nhan"], _g); nhan_cot = _g["nhan"]
rex.RULE_M2, rex.RULE_DIST = True, True          # như lần tính cuối của p1_tab_features.py (dòng 29)

# ======================================================================= nhóm đặc trưng cho SHAP (trình bày; không phải logic mô hình)
TXT = [f"txt_{i:02d}" for i in range(32)]
NHOM = {
    "Vị trí: mức giá khu vực": ["te_quan", "te_phuong", "te_unit", "n_unit_train"],
    "Vị trí: tọa độ": ["x", "y_utm"],
    "Vị trí: tiện ích và môi trường xung quanh": list(OSM_P1),
    "Diện tích": ["ln_area"],
    "Mặt tiền, hình dáng lô": ["mt_tren_can_dt", "dc_do_sau_lo", "dc_no_hau", "dc_top_hau", "co_mat_tien", "co_lo_goc", "co_2_mat_tien", "dc_lo_goc"],
    "Đường trước nhà, kiệt/hẻm": ["ln_road", "co_kiet", "co_oto", "dc_hem_xe_hoi"],
    "Số tầng, phòng, hiện trạng nhà": ["floor_count", "bedroom_count", "bathroom_count", "dc_dien_tich_san", "co_cap4", "dc_nha_nat_dat_trong",
                                       "dc_thang_may", "co_noi_that"],
    "Loại hình": ["loai", "la_dat", "co_toa_can_ho"],
    "Hướng nhà": ["huong"],
    "Thời gian đăng": ["thang_idx"],
    "Nội dung mô tả (văn bản)": TXT + ["txt_ridge"],
    "Pháp lý": ["co_so", "dc_so_rieng", "dc_phap_ly_yeu"],
    "Kinh doanh, cho thuê": ["co_kinh_doanh", "dc_kinh_doanh", "co_dang_thue", "dc_dong_tien"],
    "Cảnh quan, khu đô thị": ["co_gan_bien", "dc_view", "co_khu_do_thi"],
    "Tình trạng bán (gấp, chính chủ)": ["co_can_gap", "dc_ban_gap", "dc_chinh_chu"],
}
COT_NHOM = {c: g for g, cs in NHOM.items() for c in cs}
COT_SO = ["frontage_width", "road_width", "floor_count", "bedroom_count", "bathroom_count"]


# ======================================================================= thành phố
# dn: v8 (poc/data/); hcm: h8s (poc/data_hcm/); hn: hn_7e (poc/data_hn/). Mô hình, từ vựng: cache/w4/tap_khoa/ (đã chấm), không học lại.
TP_DIR = {"dn": DATA, "hcm": ROOT / "poc/data_hcm", "hn": ROOT / "poc/data_hn"}
TP_CFG = {"dn": dict(mo_hinh="mo_hinh_v8.txt", ridge="ridge_v8.parquet", n_cot=131, pca=True, ridge_tach=False, khoang="v8_U0_90"),
          "hcm": dict(mo_hinh="mo_hinh.txt", ridge="ridge.parquet", n_cot=74, pca=True, ridge_tach=True, pham_vi="src/w4/hcm_pham_vi.py", khoang="h8s_OOF_90"),
          "hn": dict(mo_hinh="mo_hinh.txt", ridge="ridge.parquet", n_cot=42, pca=False, ridge_tach=True, pham_vi="src/w4/hn_pham_vi.py", khoang="hn_7e_OOF_90")}
# khoang: khóa hằng số khoảng 90% trong khoang.json. Đà Nẵng: U0 (điểm 381); TP. HCM, Hà Nội: phân vị phần dư OOF s42 trên phần CV (điểm 404).


def _doan_pham_vi(rel):
    """hcm_pham_vi.py / hn_pham_vi.py: hàm NFC (trả "" nếu không phải chuỗi) và 3 dòng dựng quan, phuong_ten, phuong."""
    src = (ROOT / rel).read_text(encoding="utf-8")
    i = src.index("NFC = lambda s:"); nfc = src[i:src.index("\n", i)]
    j = src.index('raw["quan"] = '); k = src.index('raw["phuong"] = raw.quan + "|" + raw.phuong_ten', j)
    return nfc + "\n" + src[j:src.index("\n", k)] + "\n"


for _t in ("hcm", "hn"):
    DOAN[f"pham_vi_{_t}"] = _doan_pham_vi(TP_CFG[_t]["pham_vi"]); DOAN_MD5[f"pham_vi_{_t}"] = md5_str(DOAN[f"pham_vi_{_t}"])
_CODE_PV = {t: compile(DOAN[f"pham_vi_{t}"], TP_CFG[t]["pham_vi"], "exec") for t in ("hcm", "hn")}


# ======================================================================= nạp dữ liệu xuất (một lần mỗi thành phố)
@lru_cache(maxsize=3)
def nap(tp="dn"):
    import lightgbm as lgb, sklearn
    from sklearn.feature_extraction.text import TfidfTransformer
    from sklearn.linear_model import Ridge
    D, cfg = TP_DIR[tp], TP_CFG[tp]
    man = pd.read_csv(D / "MANIFEST_POC.csv", encoding="utf-8-sig").set_index("file")
    for f in man.index:
        if f.startswith("doan:"):
            assert DOAN_MD5[f[5:]] == man.loc[f, "md5"], f"đoạn mã {f} đã đổi so với lúc xuất: dừng"
        elif f.startswith("phien_ban:"):
            assert {"sklearn": sklearn.__version__, "lightgbm": lgb.__version__}[f[10:]] == man.loc[f, "md5"], f"phiên bản {f} khác lúc xuất: dừng"
        elif not f.startswith("nhung:"):
            assert md5_file(D / f) == man.loc[f, "md5"], f"md5 {f} lệch: dừng"
    N = {"man": man, "tp": tp}
    N["booster"] = lgb.Booster(model_file=str(D / cfg["mo_hinh"]))
    N["feats"] = N["booster"].feature_name()
    N["pc"] = dict(zip(["loai", "huong"], N["booster"].pandas_categorical))
    N["schema"] = json.loads((D / "schema.json").read_text(encoding="utf-8"))
    assert list(N["schema"]) == N["feats"] and set(N["feats"]) <= set(COT_NHOM) and len(N["feats"]) == cfg["n_cot"]
    if cfg["pca"]:
        with open(D / "pca_van_ban.pkl", "rb") as fh: N["pca"] = pickle.load(fh)
    R = pd.read_parquet(D / cfg["ridge"])
    tt = TfidfTransformer(norm=None if cfg["ridge_tach"] else "l2", use_idf=TN.P7["use_idf"], smooth_idf=TN.P7["smooth_idf"], sublinear_tf=TN.P7["sublinear_tf"])
    tt.idf_ = R.idf.values; tt.n_features_in_ = len(R)
    rg = Ridge(alpha=3.0); rg.coef_ = R.he_so_ridge.values; rg.intercept_ = R.he_so_chan.values[0]; rg.n_features_in_ = len(R)
    assert R.he_so_chan.nunique() == 1
    from sklearn.feature_extraction.text import CountVectorizer
    cvz = CountVectorizer(lowercase=TN.P7["lowercase"], token_pattern=TN.P7["token_pattern"], ngram_range=TN.P7["ngram_range"], dtype=TN.P7["dtype"],
                          vocabulary=list(R.cum_tu.values)); cvz._validate_vocabulary()      # như w6_tfidf_nhanh.dem(…, vocab=…), dựng một lần
    N.update(vocab=R.cum_tu.values, tt=tt, rg=rg, cvz=cvz)
    e = json.loads((D / "muc_gia_khu_vuc.json").read_text(encoding="utf-8"))
    enc = LocationEncoder(); enc.mu = e["mu"]; enc.maps = {k: (col, m) for k, (col, m) in e["maps"].items()}; enc.counts = e["counts"]
    N["enc"] = enc
    if tp == "dn":
        k = pd.read_parquet(D / "don_vi_khop.parquet")
        N["khop"] = {(a, w): (u, m) for a, w, u, m in zip(k.key, k.ward, k.unit_id, k.muc_vi_tri)}
        for t in ("osm_don_vi", "osm_phuong", "xy_don_vi", "xy_phuong"):
            N[t] = pd.read_parquet(D / f"{t}.parquet")
        N["khoang"] = json.loads((D / "khoang.json").read_text(encoding="utf-8"))
    else:
        N["don_vi"] = set(pd.read_parquet(D / "danh_sach_chon.parquet", columns=["don_vi"]).don_vi)
        N["khoang"] = json.loads((D / "khoang.json").read_text(encoding="utf-8"))          # điểm 404 (trước đó: {})
    return N


# ======================================================================= từng khối
def thang_idx(published_at):
    t = pd.Timestamp(published_at)
    return int((t.year - 2025) * 12 + t.month - 6)


def dac_trung_bang(r):
    """Một tin: 7 cột cốt lõi + 14 cờ + loai, huong, thang_idx; kèm nguồn của từng cột số (goc / regex / thieu).
    Hợp nhất 'cột gốc trước, regex sau' bằng RANGE/x10/merge nguyên văn của p1_tab_features.py (hcm_dac_trung.py, hn_dac_trung.py chép đúng quy tắc này)."""
    assert rex.RULE_M2 and rex.RULE_DIST
    d = pd.DataFrame([{"area": float(r["area"]), **{c: r.get(c) for c in COT_SO}}])
    g = {"np": np, "pd": pd, "d": d}; exec(_CODE_TAB, g)
    raw, x10, merge = g["raw"], g["x10"], g["merge"]
    ex = pd.DataFrame([rex.extract(r.get("name"), r.get("description"))])
    f2, r2 = ex.re_frontage.values, ex.re_road_width.values
    gf, _ = x10(raw.frontage_width, f2, True); gr, _ = x10(raw.road_width, r2, False)          # như p1_tab_features.py dòng 67
    o, nguon = {}, {}
    (v, s, _), (v2, s2, _) = merge(gf, f2, True), merge(gr, r2, False)                         # V["v3"] (dòng 66, 68)
    o["frontage_width"], nguon["frontage_width"] = v[0], s[0]
    o["road_width"], nguon["road_width"] = v2[0], s2[0]
    for c, rc in [("floor_count", "re_floors"), ("bedroom_count", "re_bedrooms"), ("bathroom_count", "re_bathrooms")]:
        v, s, _ = merge(raw[c], ex[rc], False); o[c], nguon[c] = v[0], s[0]                   # dòng 73–74
    for k in rex.FLAGS:
        o[k] = int(ex[k].iloc[0])
    nha = r["property_type_name"] != "Đất"
    o["co_toa_can_ho"] = int(rex.toa_can_ho(r.get("name")) * nha)
    # như load_p1 (eval_lib dòng 208–213, 226–229); cham_tap_khoa.py dùng cùng công thức cho TP. HCM, Hà Nội
    ln_area = np.log(float(r["area"]))
    o.update(ln_area=ln_area, la_dat=int(r["property_type_name"] == "Đất"), loai=r["property_type_name"],
             mt_tren_can_dt=o["frontage_width"] / np.exp(ln_area / 2), ln_road=np.log(o["road_width"]),
             huong=NFC(r["house_direction"]) if not pd.isna(r.get("house_direction")) else NFC("thieu"),
             thang_idx=thang_idx(r["published_at"]))
    return o, nguon


def gia_tri_regex(r):
    """Giá trị regex đọc từ tiêu đề + mô tả (để cảnh báo 'giá trị nhập khác giá trị đọc từ mô tả')."""
    ex = rex.extract(r.get("name"), r.get("description"))
    return {"frontage_width": ex["re_frontage"], "road_width": ex["re_road_width"], "floor_count": ex["re_floors"],
            "bedroom_count": ex["re_bedrooms"], "bathroom_count": ex["re_bathrooms"]}


def dinh_vi(r, tp="dn"):
    """(quận, phường, tên đường) thô → khóa, đơn vị; Đà Nẵng thêm cách định vị, tọa độ, 53 cột OSM. Đoạn đường không có trong dữ liệu → tu_choi."""
    N = nap(tp)
    if tp != "dn":
        g = {"unicodedata": unicodedata, "raw": pd.DataFrame({"district_name": [r.get("district_name")], "ward_name": [r.get("ward_name")]})}
        exec(_CODE_PV[tp], g); raw = g["raw"]
        quan, phuong = raw.quan.iat[0], raw.phuong.iat[0]; key = norm_key(g["NFC"](r.get("street_name")))
        out = {"quan": quan, "phuong": phuong, "phuong_ten": raw.phuong_ten.iat[0], "key": key, "unit_cv": key + "|" + phuong, "tu_choi": None,
               "muc_vi_tri": "duong_phuong"}
        if out["unit_cv"] not in N["don_vi"]: out["tu_choi"] = "Đoạn đường (đường × phường × quận) không có trong dữ liệu"
        return out
    quan, phuong = NFC(r["district_name"]), NFC(r["ward_name"]); key = norm_key(NFC(r["street_name"]))
    out = {"quan": quan, "phuong": phuong, "key": key, "unit_cv": key + "|" + phuong, "tu_choi": None}
    k = N["khop"].get((key, phuong))
    if k is None:
        out["tu_choi"] = "Đoạn đường (đường × phường) không có trong dữ liệu"; return out
    unit_id = k[0] if k[1] != "phuong" else None                                               # như p1_location.py dòng 267
    out.update(unit_id=unit_id, muc_vi_tri=k[1])
    o_u, o_w, x_u, x_w = N["osm_don_vi"], N["osm_phuong"], N["xy_don_vi"], N["xy_phuong"]
    if unit_id is not None and unit_id in o_u.index: osm = o_u.loc[unit_id]
    elif phuong in o_w.index: osm = o_w.loc[phuong]
    else: out["tu_choi"] = "Phường không có đặc trưng OSM"; return out
    if unit_id is not None and unit_id in x_u.index: xy = x_u.loc[unit_id]
    elif phuong in x_w.index: xy = x_w.loc[phuong]
    else: out["tu_choi"] = "Phường không có tọa độ"; return out
    out.update({c: osm[c] for c in OSM_P1}); out.update(x=xy["x"], y_utm=xy["y_utm"])
    return out


def muc_gia(dv, tp="dn"):
    """te_quan, te_phuong, te_unit, n_unit_train: LocationEncoder.transform của eval_lib với trạng thái học trên phần CV."""
    df = pd.DataFrame({"quan": [d["quan"] for d in dv], "phuong": [d["phuong"] for d in dv], "unit_cv": [d["unit_cv"] for d in dv]})
    return nap(tp)["enc"].transform(df)


def van_ban(name, description):
    goc = (name if isinstance(name, str) else "") + " . " + (description if isinstance(description, str) else "")
    t_che = che(goc)
    return t_che, unicodedata.normalize("NFC", t_che).lower()


def pca_van_ban(V, tp="dn"):
    """Một vector: tính trên lô 64 dòng (lặp lại) rồi lấy dòng đầu. Lý do (decision_log điểm 401, sửa lỗi cơ học): với lô nhỏ, BLAS đi nhánh
    tính khác nhánh nhân ma trận của lúc chấm theo lô, làm tròn float32 khác (lệch tới ~6e-6), đủ đổi điểm chia cây ở vài tin.
    Bản sửa 1 (2 dòng) đủ cho Đà Nẵng nhưng TP. HCM còn 11/50.213 tin lệch; đo lại: 33 dòng còn lệch, từ 48 dòng trở lên lệch PCA = 0 ở
    toàn bộ 8.324 tin Đà Nẵng và 50.213 tin TP. HCM, nên chọn 64."""
    V = np.asarray(V, dtype=np.float32)
    if V.ndim == 2 and V.shape[0] == 1:
        return nap(tp)["pca"].transform(np.repeat(V, 64, axis=0))[:1]
    return nap(tp)["pca"].transform(V)


def diem_ridge(txt_thuong, tp="dn"):
    """Điểm Ridge TF-IDF; trả (điểm, ma trận tf-idf). Đếm bằng w6_tfidf_nhanh.dem với từ vựng đã lưu.
    TP. HCM, Hà Nội (từ vựng đã bỏ cụm lóng giá): tf-idf không chuẩn hóa rồi mới chuẩn hóa l2, như w6_tfidf_nhanh.kc(giu_cot=…)."""
    from sklearn.preprocessing import normalize
    N = nap(tp)
    C = N["cvz"].transform(list(txt_thuong)).tocsr(); C.sort_indices()      # = w6_tfidf_nhanh.dem(txt, vocab)["C"] (bỏ bảng vị trí không dùng)
    X = N["tt"].transform(C)
    if TP_CFG[tp]["ridge_tach"]: X = normalize(X)
    return N["rg"].predict(X), X


def cum_tu(X_dong, k=5, tp="dn"):
    """Cụm từ của MỘT văn bản do người dùng nhập: đóng góp = tf-idf × hệ số Ridge (thang ln của điểm văn bản)."""
    N = nap(tp); X_dong = X_dong.tocsr()
    c = X_dong.data * N["rg"].coef_[X_dong.indices]
    d = pd.DataFrame({"cum_tu": N["vocab"][X_dong.indices], "dong_gop": c}).sort_values("dong_gop")
    return d[d.dong_gop > 0].iloc[::-1].head(k).reset_index(drop=True), d[d.dong_gop < 0].head(k).reset_index(drop=True)


def rap(cot, tp="dn"):
    """dict cột → DataFrame đúng thứ tự cột và kiểu số của mô hình; biến phân loại theo danh mục lưu trong mô hình."""
    N = nap(tp)
    missing = [c for c in N["feats"] if c not in cot]; assert not missing, f"thiếu cột {missing}"
    X = pd.DataFrame({c: cot[c] for c in N["feats"]})
    for c, t in N["schema"].items():
        X[c] = pd.Categorical(X[c], categories=N["pc"][c]) if t == "category" else X[c].astype(t)
    return X


def du_doan(X, tp="dn"):
    return nap(tp)["booster"].predict(X)


def shap_nhom(X, tp="dn"):
    """SHAP (LightGBM pred_contrib) gộp theo NHOM; cột 'hang_so' = mốc của mô hình. Tổng các cột = dự đoán (thang ln)."""
    N = nap(tp); phi = N["booster"].predict(X, pred_contrib=True)
    P = pd.DataFrame(phi[:, :-1], columns=N["feats"])
    out = pd.DataFrame({g: P[[c for c in cs if c in P]].sum(axis=1) for g, cs in NHOM.items() if any(c in P for c in cs)}); out["hang_so"] = phi[:, -1]
    return out, P


# ======================================================================= một tin
def du_doan_mot_tin(r, vec=None, nhung=None, tp="dn", shap=True):
    """r: dict cùng lược đồ dòng thô của df_scope (name, description, property_type_name, district_name, ward_name, street_name, area,
    frontage_width, road_width, floor_count, bedroom_count, bathroom_count, house_direction, published_at). Không dùng giá.
    vec: vector câu 768 chiều đã có (K0a); None → nhúng bằng `nhung` (đối tượng NhungCau). Hà Nội không dùng vector câu.
    shap=False chỉ dùng cho kiểm khớp hàng loạt (đường dự đoán không đổi)."""
    dv = dinh_vi(r, tp)
    if dv["tu_choi"]: return {"tu_choi": dv["tu_choi"], "dinh_vi": dv}
    tab, nguon = dac_trung_bang(r)
    t_che, t_thuong = van_ban(r.get("name"), r.get("description"))
    s, Xr = diem_ridge([t_thuong], tp)
    B = pd.DataFrame({"ln_area": [tab["ln_area"]], "mt_tren_can_dt": [tab["mt_tren_can_dt"]], "floor_count": [tab["floor_count"]]})
    DC = E7.dieu_che(B, [t_thuong])
    cot = {k: [v] for k, v in tab.items()}
    if tp == "dn": cot.update({c: [dv[c]] for c in list(OSM_P1) + ["x", "y_utm"]})
    cot.update({c: list(v) for c, v in muc_gia([dv], tp).items()})
    if TP_CFG[tp]["pca"]:
        if vec is None: vec = nhung.ma_hoa([t_che])[0]
        txt = pca_van_ban(np.asarray(vec, dtype=np.float32)[None, :], tp)
        cot.update({c: [txt[0, i]] for i, c in enumerate(TXT)})
    cot["txt_ridge"] = [s[0]]
    cot.update({c: [DC[c].iloc[0]] for c in E7.DC_COLS})
    X = rap(cot, tp); y = float(du_doan(X, tp)[0])
    kh = nap(tp)["khoang"].get(TP_CFG[tp]["khoang"])
    nh = shap_nhom(X, tp)[0].iloc[0] if shap else None
    return {"tu_choi": None, "y": y, "gia_m2": float(np.exp(y)), "tong_ty": float(np.exp(y)) * float(r["area"]) / 1000,
            "khoang_90": (float(np.exp(y + kh[0])), float(np.exp(y + kh[1]))) if kh else None, "X": X, "shap_nhom": nh, "nguon": nguon,
            "dinh_vi": dv, "van_ban_ma_tran": Xr, "vec": vec}


class NhungCau:
    """Nhúng câu như src/w4/w4_2b_nhung.py: pyvi tách từ, dangvantuan/vietnamese-embedding, 256 token, CPU, ngoại tuyến."""
    def __init__(self):
        from pyvi import ViTokenizer
        from sentence_transformers import SentenceTransformer
        self.tok = ViTokenizer
        man = nap()["man"]; snap = thu_muc_nhung()                                             # chốt mô hình nhúng (spec C4)
        for f in [i for i in man.index if i.startswith("nhung:")]:
            assert md5_file(snap / f[6:]) == man.loc[f, "md5"], f"mô hình nhúng {f} khác lúc xuất: dừng"
        self.m = SentenceTransformer("dangvantuan/vietnamese-embedding", device="cpu"); self.m.max_seq_length = 256

    def ma_hoa(self, txt):
        seg = [self.tok.tokenize(t) for t in txt]
        return self.m.encode(seg, batch_size=32, show_progress_bar=False, convert_to_numpy=True).astype(np.float32)


def thu_muc_nhung():
    """Thư mục snapshot của mô hình nhúng trong bộ nhớ đệm Hugging Face (để chốt md5)."""
    from huggingface_hub import snapshot_download
    return Path(snapshot_download("dangvantuan/vietnamese-embedding", local_files_only=True))
