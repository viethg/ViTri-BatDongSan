# PoC (decision_log điểm 400; docs/app/SPEC_POC.md mục 1c): xuất mọi thứ app cần vào poc/data/ (ngoài git). Chạy MỘT lần, từ thư mục gốc:
#   C:\Users\ADMIN\miniconda3\python.exe poc/xuat_du_lieu.py
# Chỉ học/gộp trên PHẦN CV (tap == "cv"); không đọc y tập khóa để chỉnh gì (y tập khóa chỉ để hiện "giá rao" ở trang tra cứu).
# Không đọc W2/eval/lockbox_ids.csv (tập khóa = cột tap của load_p1). Không ghi văn bản tin ra file.
# Log: results/w4/poc/log_xuat_du_lieu.txt
import sys, time, json, shutil, pickle, hashlib
sys.path.insert(0, "poc")
import numpy as np, pandas as pd
import lib_poc as L
from eval_lib import load_p1, LocationEncoder, NFC, SEED, ROOT
from street_norm import norm_key
from features import OSM_P1

OUT = ROOT / "results/w4/poc"; OUT.mkdir(parents=True, exist_ok=True)
D = L.DATA; D.mkdir(parents=True, exist_ok=True)
LOG = open(OUT / "log_xuat_du_lieu.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} | xuất dữ liệu PoC =====")
TK = ROOT / "cache/w4/tap_khoa"
MAN = []
def ghi(ten, nguon, so_dong=None):
    MAN.append(dict(file=ten, md5=L.md5_file(D / ten), nguon=nguon, so_dong=so_dong)); say(f"  đã ghi poc/data/{ten}" + (f" ({so_dong:,} dòng)" if so_dong is not None else ""))

# ---------- 0. md5 file đã lưu lúc chấm ----------
mn = pd.read_csv(TK / "manifest_nd.csv", encoding="utf-8-sig").set_index("file")
for f in ["nd_v8_lightgbm.txt", "nd_v8_ridge.parquet", "nd_v8_dac_trung.parquet", "nd_du_doan.parquet"]:
    ok = L.md5_file(TK / f) == mn.loc[f, "md5"]; say(f"md5 {f}: {'khớp' if ok else 'KHÔNG KHỚP'}"); assert ok, "md5 lệch: dừng"
shutil.copyfile(TK / "nd_v8_lightgbm.txt", D / "mo_hinh_v8.txt"); ghi("mo_hinh_v8.txt", "cache/w4/tap_khoa/nd_v8_lightgbm.txt")
shutil.copyfile(TK / "nd_v8_ridge.parquet", D / "ridge_v8.parquet"); ghi("ridge_v8.parquet", "cache/w4/tap_khoa/nd_v8_ridge.parquet")
XK = pd.read_parquet(TK / "nd_v8_dac_trung.parquet"); DD = pd.read_parquet(TK / "nd_du_doan.parquet")
assert (XK.id.values == DD.id.values).all()
FE = [c for c in XK.columns if c != "id"]
import lightgbm as lgb, sklearn
assert lgb.Booster(model_file=str(D / "mo_hinh_v8.txt")).feature_name() == FE, "thứ tự cột ma trận đã lưu khác mô hình"
(D / "schema.json").write_text(json.dumps({c: str(XK[c].dtype) for c in FE}, ensure_ascii=False, indent=0), encoding="utf-8"); ghi("schema.json", "kiểu cột của nd_v8_dac_trung.parquet")

# ---------- dữ liệu phần CV ----------
b = load_p1(with_osm=True, with_sat=False)
cvm = (b.tap == "cv").values; khm = (b.tap == "khoa").values; y = b.y.values
say(f"load_p1: {len(b):,} tin; phần CV {cvm.sum():,}; tập khóa {khm.sum():,}")
assert (b.id.values[khm] == XK.id.values).all(), "thứ tự tin tập khóa khác ma trận đã lưu"

# ---------- C1. PCA văn bản: PCA(32, random_state=42).fit(V[phần CV]) như cham_tap_khoa.pca_txt ----------
from sklearn.decomposition import PCA
V = np.full((len(b), 768), np.nan, dtype=np.float32)
vb = pd.read_parquet(ROOT / "cache/w4/2b_van_ban_che.parquet", columns=["scope_row"]); E = np.load(ROOT / "cache/w4/2b_vec_che.npy")
V[pd.Series(np.arange(len(b)), index=b.scope_row.values).loc[vb.scope_row.values].values] = E; del E
assert np.isfinite(V[cvm]).all()
t0 = time.time(); pca = PCA(32, random_state=SEED).fit(V[np.flatnonzero(cvm)])
say(f"C1 PCA: học trên {cvm.sum():,} × 768 ({time.time() - t0:.1f} giây); bộ giải thực dùng: {pca._fit_svd_solver}; tổng tỉ lệ phương sai {pca.explained_variance_ratio_.sum():.4f}")
with open(D / "pca_van_ban.pkl", "wb") as fh: pickle.dump(pca, fh)
ghi("pca_van_ban.pkl", "PCA(32, random_state=42) trên cache/w4/2b_vec_che.npy (phần CV)"); del V

# ---------- C2. mức giá khu vực: LocationEncoder trên toàn phần CV ----------
enc = LocationEncoder().fit(b.iloc[np.flatnonzero(cvm)], y[cvm])
js = {"mu": float(enc.mu), "maps": {k: [col, {str(g): float(v) for g, v in m.items()}] for k, (col, m) in enc.maps.items()},
      "counts": {str(k): int(v) for k, v in enc.counts.items()}}
(D / "muc_gia_khu_vuc.json").write_text(json.dumps(js, ensure_ascii=False), encoding="utf-8")
ghi("muc_gia_khu_vuc.json", "eval_lib.LocationEncoder().fit(phần CV, y phần CV)")
say(f"C2: {len(js['maps']['te_quan'][1])} quận, {len(js['maps']['te_phuong'][1])} phường, {len(js['maps']['te_unit'][1]):,} đơn vị (unit_cv) có tin học")

# ---------- C3. bảng tra đoạn đường / phường (gộp từ bảng mỗi tin đã dùng lúc chấm; không tính lại hình học) ----------
um = pd.read_csv(ROOT / "data/interim/units_match_p1.csv", encoding="utf-8-sig", usecols=["key", "ward", "unit_id", "muc_vi_tri"],
                 dtype={"key": str, "ward": str, "unit_id": str})
assert not um.duplicated(["key", "ward"]).any()
um.to_parquet(D / "don_vi_khop.parquet", index=False); ghi("don_vi_khop.parquet", "data/interim/units_match_p1.csv", len(um))
def gop(rows, khoa, cols, ten):
    g = b.loc[rows, [khoa] + cols].groupby(khoa)
    n_khac = int((g.nunique(dropna=False) > 1).sum().sum()); assert n_khac == 0, f"{ten}: {n_khac} ô không đồng nhất trong nhóm"
    t = g.first(); t.to_parquet(D / f"{ten}.parquet"); ghi(f"{ten}.parquet", f"gộp từ bảng mỗi tin theo {khoa}", len(t)); return t
OC = list(OSM_P1)
o_u = gop(b.dac_trung_muc_phuong.values == 0, "unit_id", OC, "osm_don_vi"); o_w = gop(b.dac_trung_muc_phuong.values == 1, "phuong", OC, "osm_phuong")
x_u = gop(b.xy_muc_phuong.values == 0, "unit_id", ["x", "y_utm"], "xy_don_vi"); x_w = gop(b.xy_muc_phuong.values == 1, "phuong", ["x", "y_utm"], "xy_phuong")
say(f"  xy_muc_phuong trùng dac_trung_muc_phuong: {int((b.xy_muc_phuong.values == b.dac_trung_muc_phuong.values).sum()):,}/{len(b):,}")
# danh sách chọn quận → phường → đường (mọi cặp gặp trong df_scope_p1)
S = pd.read_parquet(ROOT / "data/processed/df_scope_p1.parquet", columns=["district_name", "ward_name", "street_name"])
assert (S.index.values == b.scope_row.values).all()
dsc = pd.DataFrame({"quan": S.district_name.map(NFC).values, "phuong": S.ward_name.map(NFC).values, "ten": S.street_name.map(NFC).values,
                    "cv": cvm.astype(int)})
dsc["key"] = dsc.ten.map(norm_key)
dsc = dsc.groupby(["quan", "phuong", "key"]).agg(ten=("ten", lambda s: s.value_counts().index[0]), so_ten=("ten", "nunique"),
                                                 n_tin=("cv", "size"), n_tin_cv=("cv", "sum")).reset_index()
dsc = dsc.merge(um.rename(columns={"ward": "phuong"}), on=["key", "phuong"], how="left", validate="many_to_one")
dsc["unit_cv"] = dsc.key + "|" + dsc.phuong; dsc["n_unit_train"] = dsc.unit_cv.map(js["counts"]).fillna(0).astype(int)
assert dsc.muc_vi_tri.notna().all()
dsc.to_parquet(D / "danh_sach_chon.parquet", index=False); ghi("danh_sach_chon.parquet", "df_scope_p1: quận × phường × đường", len(dsc))

# ---------- C7. khoảng: hằng số = cận − dự đoán (nd_du_doan) ----------
kh = {}
for bt in ("U0", "T0"):
    for m in (90, 80):
        qd = DD[f"v8_{bt}_{m}_duoi"].values - DD.du_doan_v8.values; qt = DD[f"v8_{bt}_{m}_tren"].values - DD.du_doan_v8.values
        say(f"C7 v8 {bt} {m}%: q {qd.mean():+.6f} / {qt.mean():+.6f}; độ dao động {np.ptp(qd):.1e} / {np.ptp(qt):.1e}")
        assert np.ptp(qd) <= 1e-12 and np.ptp(qt) <= 1e-12; kh[f"v8_{bt}_{m}"] = [float(qd[0]), float(qt[0])]
(D / "khoang.json").write_text(json.dumps(kh, indent=1), encoding="utf-8"); ghi("khoang.json", "cache/w4/tap_khoa/nd_du_doan.parquet")

# ---------- C8. phân vị cho cảnh báo (chỉ phần CV) ----------
cv = b[cvm].assign(area=np.exp(b.ln_area[cvm]))
rows = []
for loai, g in cv.groupby("loai"):
    for c in ["area", "frontage_width", "road_width", "floor_count", "bedroom_count", "bathroom_count", "y"]:
        v = g[c].dropna(); rows.append(dict(loai=loai, cot=c, n=len(v), p005=v.quantile(0.005) if len(v) else np.nan, p995=v.quantile(0.995) if len(v) else np.nan))
PV = pd.DataFrame(rows); PV.to_csv(D / "phan_vi_cv.csv", index=False, encoding="utf-8-sig"); ghi("phan_vi_cv.csv", "load_p1 phần CV", len(PV))
say(PV.to_string(index=False))

# ---------- độ tin cậy theo phường và theo cách định vị (bảng tổng hợp đã có) ----------
tp = pd.read_csv(ROOT / "results/w4/tap_khoa/theo_phuong.csv", encoding="utf-8-sig"); tp = tp[(tp.tap == "nhà đất") & (tp.mo_hinh == "v8")]
tp = tp.merge(cv.groupby("phuong").size().rename("n_cv").reset_index(), on="phuong", how="left")
tp.to_csv(D / "theo_phuong.csv", index=False, encoding="utf-8-sig"); ghi("theo_phuong.csv", "results/w4/tap_khoa/theo_phuong.csv + số tin CV", len(tp))
cn = pd.read_csv(ROOT / "results/w4/mo/cham_nd.csv", encoding="utf-8-sig"); cn = cn[(cn.mo_hinh == "v8") & (cn.nhom.isna() | cn.nhom.astype(str).str.startswith(("định vị", "loại")))]
cn[["nhom", "n", "R2", "MdAPE", "MdPE"]].to_csv(D / "chi_so_v8.csv", index=False, encoding="utf-8-sig"); ghi("chi_so_v8.csv", "results/w4/mo/cham_nd.csv", len(cn))

# ---------- C10. bảng tra tập khóa (không có văn bản; SHAP theo nhóm từ ma trận đã lưu) ----------
bst = lgb.Booster(model_file=str(D / "mo_hinh_v8.txt"))
XKm = XK[FE].copy()
for i, c in enumerate(["loai", "huong"]): XKm[c] = pd.Categorical(XKm[c].astype(str), categories=bst.pandas_categorical[i])
t0 = time.time(); phi = bst.predict(XKm, pred_contrib=True, num_threads=2)
lech = np.abs(phi.sum(1) - DD.du_doan_v8.values).max(); say(f"C10 SHAP tập khóa: {time.time() - t0:.0f} giây; |tổng SHAP − dự đoán đã lưu| lớn nhất {lech:.1e}")
assert lech <= 1e-6
P = pd.DataFrame(phi[:, :-1], columns=FE)
SK = pd.read_parquet(ROOT / "data/processed/df_scope_p1.parquet", columns=["district_name", "ward_name", "street_name", "area", "published_at"]).iloc[np.flatnonzero(khm)]
bk = b[khm]
T = pd.DataFrame({"id": bk.id.values, "loai": bk.loai.values, "quan": SK.district_name.map(NFC).values, "phuong": bk.phuong.values,
                  "duong": SK.street_name.map(NFC).values, "dien_tich": SK.area.values, "mat_tien": bk.frontage_width.values,
                  "thang": SK.published_at.dt.strftime("%m/%Y").values,
                  "dinh_vi": np.where(bk.dac_trung_muc_phuong.values == 1, "chỉ biết phường", "tới đoạn đường"),
                  "gia_rao_m2": np.exp(bk.y.values), "du_doan_v8": DD.du_doan_v8.values,
                  "u0_90_duoi": DD.v8_U0_90_duoi.values, "u0_90_tren": DD.v8_U0_90_tren.values, "hang_so": phi[:, -1]})
for g, cs in L.NHOM.items(): T["shap|" + g] = P[cs].sum(axis=1).values
assert not set(T.columns) & {"name", "description", "van_ban", "project_name"}
T.to_parquet(D / "tap_khoa_tra.parquet", index=False); ghi("tap_khoa_tra.parquet", "df_scope_p1 (tập khóa, không văn bản) + nd_du_doan + SHAP nhóm", len(T))

# ---------- C11. ranh phường (GeoJSON WGS84) ----------
try:
    import geopandas as gpd
    w = gpd.read_file(ROOT / "data/interim/wards_danang_47.gpkg").to_crs(4326)
    w = w[["ten_moi_2025", "geometry"]].rename(columns={"ten_moi_2025": "phuong"}); w["geometry"] = w.geometry.simplify(0.0002)
    w.to_file(D / "phuong.geojson", driver="GeoJSON"); ghi("phuong.geojson", "data/interim/wards_danang_47.gpkg", len(w))
    say(f"  phường trong bản đồ mà không có trong theo_phuong: {sorted(set(w.phuong) - set(tp.phuong))}")
except Exception as e:
    say(f"  LỖI ranh phường (không chặn lõi): {type(e).__name__}: {e}")

# ---------- đoạn mã, phiên bản, mô hình nhúng ----------
for k, v in L.DOAN_MD5.items(): MAN.append(dict(file=f"doan:{k}", md5=v, nguon={"che": "src/w4/w4_2b_che.py", "tab": "src/w2/p1_tab_features.py",
                                                                              "nhan": "src/w4/w6_shap_v8.py"}[k], so_dong=None))
MAN.append(dict(file="phien_ban:sklearn", md5=sklearn.__version__, nguon="phiên bản lúc xuất", so_dong=None))
MAN.append(dict(file="phien_ban:lightgbm", md5=lgb.__version__, nguon="phiên bản lúc xuất", so_dong=None))
try:
    snap = L.thu_muc_nhung()
    for f in sorted(snap.rglob("*")):
        if f.is_file(): MAN.append(dict(file=f"nhung:{f.relative_to(snap).as_posix()}", md5=L.md5_file(f), nguon=f"snapshot {snap.name}", so_dong=None))
    say(f"  mô hình nhúng: snapshot {snap.name}")
except Exception as e:
    say(f"  LỖI chốt md5 mô hình nhúng: {type(e).__name__}: {e}")
pd.DataFrame(MAN).to_csv(D / "MANIFEST_POC.csv", index=False, encoding="utf-8-sig")
say(f"MANIFEST_POC.csv: {len(MAN)} dòng. Xong.")
LOG.close()
