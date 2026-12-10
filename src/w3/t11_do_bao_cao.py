# T11. Phép đo cho báo cáo tuần 3 (decision_log điểm 187–194). KHÔNG phải phép thử; KHÔNG học mô hình nào.
# Chỉ phần CV (43.187 tin), lần chia s42; chỉ đọc OOF và đặc trưng đã lưu; không sửa file W2.
#   1 nen      : trung bình, trung vị giá/m²; phương sai ln(giá/m²); kiểm MSE = (1 − R²) × phương sai (v3, v4, v6)
#   2 cot      : số cột v0–v6, cột thêm ở mỗi bước
#   3 xac_nhan : cột lấy log; mức giá khu vực trên một fold s42; bootstrap
#   4 lech     : tin |y − OOF v6| > ln 5 → cache/w3/t11_lech_lon_ln5.csv (CHỈ LƯU CỤC BỘ, cache/w3/ không vào git)
#   5 pl_a     : tỉ lệ thiếu, khoảng giá trị của 53 cột OSM và 23 cột phổ + địa hình trên phần CV; vài số đếm từ file nguồn OSM
#   6 du_doan  : MdAPE và độ lệch có dấu trung vị theo 10 nhóm giá/m² DỰ ĐOÁN, đặt cạnh 10 nhóm giá rao (results/w3/hinh_w3_9.csv)
# Chạy từ thư mục gốc: PYTHONIOENCODING=utf-8 C:\Users\ADMIN\miniconda3\python.exe src/w3/t11_do_bao_cao.py
import sys, json
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import load_p1, read_oof, metrics, cluster_p1, location_features_p1, iter_folds_p1, SEED, ROOT
import features as FT

OUT = ROOT / "results/w3"
LOG = open(OUT / "log_t11.txt", "w", encoding="utf-8")
COL = "fold_don_vi_s42"


def say(s=""):
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def vn(x, k=4):
    return f"{x:,.{k}f}".replace(",", "_").replace(".", ",").replace("_", ".").replace("-", "−")


b_all = load_p1(with_osm=True, with_sat=True)
cvm = (b_all.tap == "cv").values
B = b_all[cvm].reset_index(drop=True)
assert len(B) == 43187
gia = np.exp(B.y.values)                                   # giá/m² rao, triệu đồng/m²


def oof(tag):
    d = read_oof(f"results/w2/oof_p1/{tag}__{COL}.parquet").set_index("scope_row").loc[B.scope_row]
    assert np.allclose(d.y.values, B.y.values) and d.pred.notna().all(), tag
    return d.pred.values


NHOM = {"Chung": np.ones(len(B), bool), "Nhà (Nhà + Biệt thự/Nhà liền kề)": B.loai.isin(["Nhà", "Biệt thự/Nhà liền kề"]).values,
        "Đất": (B.loai == "Đất").values, "Shophouse": (B.loai == "Shophouse").values}
assert sum(m.sum() for k, m in NHOM.items() if k != "Chung") == len(B)

# ============ 1. Thống kê nền ============
say("=== 1. Thống kê nền (phần CV) ===")
rows = []
for k, m in NHOM.items():
    rows.append(dict(nhom=k, n=int(m.sum()), gia_tb=gia[m].mean(), gia_tv=np.median(gia[m]), gia_min=gia[m].min(), gia_max=gia[m].max(),
                     ln_tb=B.y.values[m].mean(), ln_phuong_sai=B.y.values[m].var()))
T1 = pd.DataFrame(rows)
for r in T1.itertuples():
    say(f"  {r.nhom}: n {r.n:,} | giá/m² trung bình {vn(r.gia_tb, 2)}, trung vị {vn(r.gia_tv, 2)} triệu đồng/m² "
        f"(nhỏ nhất {vn(r.gia_min, 2)}, lớn nhất {vn(r.gia_max, 1)}) | phương sai ln(giá/m²) {vn(r.ln_phuong_sai, 4)}")
VAR = B.y.values.var()                                     # chia N, như mẫu số của R² trong eval_lib.metrics
say(f"Phương sai ln(giá/m²), chia N: {VAR:.6f}; chia N − 1: {B.y.values.var(ddof=1):.6f}")
rows = []
for t in ["v3", "v4", "v6"]:
    p = oof(t); r = B.y.values - p
    R2 = metrics(B.y.values, p)["R2"]; mse = (r ** 2).mean()
    rows.append(dict(mo_hinh=t, R2=R2, mot_tru_R2=1 - R2, MSE=mse, MSE_tu_R2=(1 - R2) * VAR, MSE_tu_R2_052=(1 - R2) * 0.52))
    assert np.isclose(mse, (1 - R2) * VAR, rtol=1e-12)
T1b = pd.DataFrame(rows)
for r in T1b.itertuples():
    say(f"  {r.mo_hinh}: R² {r.R2:.6f} | 1 − R² {r.mot_tru_R2:.6f} | MSE {r.MSE:.6f} | (1 − R²) × phương sai {r.MSE_tu_R2:.6f} | (1 − R²) × 0,52 {r.MSE_tu_R2_052:.6f}")
pd.concat([T1.assign(bang="gia"), T1b.assign(bang="mse")]).to_csv(OUT / "t11_nen.csv", index=False, encoding="utf-8-sig")

# ============ 2. Số cột v0–v6 ============
say("\n=== 2. Số cột v0–v6 (src/lib/features.py) ===")
V = {"v0": FT.V0, "v1": FT.V1, "v2": FT.V2, "v3": FT.V3, "v4": FT.V4, "v5": FT.V5, "v6": FT.V6}
LOC = ["te_quan", "te_phuong", "te_unit", "n_unit_train"]      # eval_lib.LocationEncoder.transform
rows, truoc = [], []
for k, c in V.items():
    them, bo = [x for x in c if x not in truoc], [x for x in truoc if x not in c]
    loc = FT.LADDER[k]["loc"] if k in FT.LADDER else True
    rows.append(dict(ban=k, so_cot=len(c), them_muc_gia=4 if loc else 0, so_cot_them=len(them), so_cot_bo=len(bo),
                     cot_them=", ".join(them), cot_bo=", ".join(bo)))
    say(f"  {k}: {len(c)} cột" + (" + 4 cột mức giá khu vực" if loc else "") + f" | thêm {len(them)}: {', '.join(them) if len(them) <= 20 else ', '.join(them[:6]) + ', …'}"
        + (f" | bỏ {len(bo)}: {', '.join(bo)}" if bo else ""))
    truoc = c
T2 = pd.DataFrame(rows)
T2.to_csv(OUT / "t11_cot.csv", index=False, encoding="utf-8-sig")
say(f"  v6 cùng danh sách cột với v4: {FT.V6 == FT.V4}; co_toa_can_ho có trong: {[k for k, c in V.items() if 'co_toa_can_ho' in c]}")
say(f"  tham số v6: {FT.V6_PARAMS}")
reg = pd.read_csv(ROOT / "results/w2/registry.csv")
rg = reg[(reg.lan_chia == COL) & reg.bac.isin(["v0", "v1", "v2", "v3", "v4", "v5", "v6"])].drop_duplicates("bac", keep="last")
for r in rg.itertuples():
    say(f"  registry {r.bac}: R² {r.R2:.6f} | ghi chú: {str(r.ghi_chu)[:60]}")

# ============ 3. Xác nhận ============
say("\n=== 3. Xác nhận từ code ===")
say("  Cột có biến đổi log trong v6: " + ", ".join(c for c in FT.V6 if c.startswith("ln_")) +
    "; mt_tren_can_dt = mặt tiền / √diện tích (không log). y = ln(giá / diện tích / 1e6).")
# mức giá khu vực ở fold đầu của s42 (kịch bản chính): kiểm te_unit so với te_phuong, n_unit_train
f0, tr, te = next(iter_folds_p1(b_all, COL))
Ltr, Lte = location_features_p1(b_all.iloc[tr], b_all.iloc[te], b_all.y.values[tr], "don_vi")
for nm, L in [("tập học (ngoài fold trong)", Ltr), ("tập kiểm tra", Lte)]:
    say(f"  fold {f0}, {nm}: n {len(L):,} | te_unit = te_phuong ở {np.isclose(L.te_unit, L.te_phuong).mean():.2%} tin | "
        f"n_unit_train = 0 ở {(L.n_unit_train == 0).mean():.2%} tin | te_phuong khác te_quan ở {(~np.isclose(L.te_phuong, L.te_quan)).mean():.2%} tin")
say(f"  mu (trung bình y tập học fold {f0}) = {b_all.y.values[tr].mean():.6f}")

# ============ 4. Tin lệch lớn ============
say("\n=== 4. Tin có |ln giá rao − ln giá v6| > ln 5 ===")
p6 = oof("v6"); r6 = B.y.values - p6
mk = np.abs(r6) > np.log(5)
d = pd.read_parquet(ROOT / "data/processed/df_scope_p1.parquet", columns=["id", "name", "area"]).reset_index(names="scope_row")
X = B.loc[mk, ["scope_row", "id", "unit_cv", "loai"]].merge(d, on=["scope_row", "id"], how="left")
assert len(X) == mk.sum() and X.name.notna().all()
X["gia_m2_rao"] = gia[mk]; X["gia_m2_du_doan_v6"] = np.exp(p6[mk]); X["ti_so_rao_tren_du_doan"] = X.gia_m2_rao / X.gia_m2_du_doan_v6
X = X.rename(columns={"id": "ma_tin", "unit_cv": "don_vi", "loai": "loai_hinh", "area": "dien_tich_m2", "name": "tieu_de"})
X = X[["ma_tin", "scope_row", "don_vi", "loai_hinh", "dien_tich_m2", "gia_m2_rao", "gia_m2_du_doan_v6", "ti_so_rao_tren_du_doan", "tieu_de"]]
X.sort_values("ti_so_rao_tren_du_doan").to_csv(ROOT / "cache/w3/t11_lech_lon_ln5.csv", index=False, encoding="utf-8-sig")
say(f"  Số tin: {len(X)} (báo cáo ghi 87) | rao > 5 × dự đoán: {int((X.ti_so_rao_tren_du_doan > 5).sum())} | rao < dự đoán / 5: {int((X.ti_so_rao_tren_du_doan < 0.2).sum())}")
say(f"  Theo loại hình: {X.loai_hinh.value_counts().to_dict()} | số đơn vị: {X.don_vi.nunique()}")
say(f"  Đã lưu CỤC BỘ cache/w3/t11_lech_lon_ln5.csv (không vào git; tiêu đề không ghi vào nhật ký này)")

# ============ 5. Số liệu cho Phụ lục A ============
say("\n=== 5. Cột OSM và phổ + địa hình trên phần CV ===")
rows = []
for nhom, cols in [("OSM", FT.OSM_P1), ("Phổ + địa hình", FT.SAT_IDX)]:
    for c in cols:
        v = B[c].astype(float)
        rows.append(dict(nhom=nhom, cot=c, thieu_pct=v.isna().mean() * 100, nho_nhat=v.min(), trung_vi=v.median(), lon_nhat=v.max(),
                         so_gia_tri_khac_nhau=v.nunique(), bang_0_pct=(v == 0).mean() * 100))
T5 = pd.DataFrame(rows)
T5.to_csv(OUT / "t11_pl_a.csv", index=False, encoding="utf-8-sig")
say(f"  Số cột: OSM {len(FT.OSM_P1)}, phổ + địa hình {len(FT.SAT_IDX)} | cột có giá trị thiếu: " +
    ", ".join(f"{r.cot} {vn(r.thieu_pct, 2)}%" for r in T5[T5.thieu_pct > 0].itertuples()))
say(f"  Tin dùng đặc trưng mức phường (dac_trung_muc_phuong = 1): {int(B.dac_trung_muc_phuong.sum()):,} ({B.dac_trung_muc_phuong.mean():.2%})")
for c in ["ti_le_phu_cong_trinh_250m", "ti_le_phu_cong_trinh_500m", "ti_le_dat_xanh_500m", "cap_duong", "do_cao_m", "do_doc_tb_500m", "mat_do_dan_so"]:
    r = T5.set_index("cot").loc[c]
    say(f"  {c}: nhỏ nhất {r.nho_nhat:.4g}, trung vị {r.trung_vi:.4g}, lớn nhất {r.lon_nhat:.4g}, bằng 0 ở {vn(r.bang_0_pct, 2)}% tin")
say(f"  cap_duong, phân bố trên tin phần CV: {B.cap_duong.value_counts(dropna=False).sort_index().to_dict()}")
# file nguồn OSM (không phải thống kê trên tin)
FD = ROOT / "data/external/osm/features"
pois = json.load(open(FD / "pois.json", encoding="utf-8"))["elements"]
tg = pd.DataFrame([e.get("tags", {}) for e in pois])
say(f"  pois.json: {len(pois):,} đối tượng; theo loại OSM: {pd.Series([e['type'] for e in pois]).value_counts().to_dict()}")
ad = tg[tg.get("aeroway").eq("aerodrome")] if "aeroway" in tg else tg.iloc[:0]
say(f"  aeroway=aerodrome: {len(ad)} đối tượng; iata: {ad.get('iata').tolist() if 'iata' in ad else None}")
nhom_hoc = tg.get("amenity").isin(["school", "university", "college", "kindergarten"])
say(f"  Trường (amenity=school, dùng cho kc_truong_m): {int(tg.get('amenity').eq('school').sum())}; nhóm giáo dục: {int(nhom_hoc.sum())}")
cho = tg.get("amenity").eq("marketplace") | tg.get("shop").isin(["supermarket", "mall", "department_store", "convenience"])
say(f"  Nhóm chợ/siêu thị (dùng cho kc_cho_m): {int(cho.sum())}, trong đó shop=convenience {int(tg.get('shop').eq('convenience').sum())}, amenity=marketplace {int(tg.get('amenity').eq('marketplace').sum())}")
say(f"  amenity, 8 giá trị nhiều nhất (tất cả đều vào n_poi_500m): {tg.get('amenity').value_counts().head(8).to_dict()}")
rd = json.load(open(ROOT / "data/external/osm/osm_named_highways_danang.json", encoding="utf-8"))["elements"]
hw = pd.Series([e["tags"].get("highway") for e in rd if e["type"] == "way"])
say(f"  osm_named_highways_danang.json: {len(hw):,} way, mọi way có tên: {all('name' in e['tags'] for e in rd if e['type'] == 'way')}; highway: {hw.value_counts().head(12).to_dict()}")
import geopandas as gpd
w = gpd.read_file(ROOT / "data/interim/wards_danang_47.gpkg")
say(f"  wards_danang_47.gpkg: {len(w)} phường; population = 0 ở {int((w.population == 0).sum())} phường; tổng population {w.population.sum():,.0f}")
for nm in ["buildings", "landuse", "water"]:
    el = json.load(open(FD / f"{nm}.json", encoding="utf-8"))["elements"]
    say(f"  {nm}.json: {len(el):,} đối tượng; theo loại OSM: {pd.Series([e['type'] for e in el]).value_counts().to_dict()}")

# ============ 6. Sai số theo 10 nhóm giá dự đoán ============
say("\n=== 6. v6: MdAPE và độ lệch có dấu trung vị theo 10 nhóm giá/m² dự đoán ===")


def wmedian(v, w):        # chép từ src/w3/t10_thang_goc.py
    o = np.argsort(v); v = v[o]; w = w[:, o]
    c = np.cumsum(w, axis=1); half = c[:, -1:] / 2
    return v[np.argmax(c >= half, axis=1)]


du = np.exp(p6)
cl_all = pd.factorize(cluster_p1(B, "don_vi"))[0]; Kc = cl_all.max() + 1
Wm = np.random.default_rng(SEED).multinomial(Kc, np.ones(Kc) / Kc, size=1000).astype(float)   # cùng bộ lấy mẫu lại với T10, Hình 10
say(f"  Nhóm đơn vị (đơn vị lấy mẫu lại) trong phần CV: {Kc:,}; đơn vị: {B.unit_cv.nunique():,}")
ape = np.abs(du / gia - 1) * 100; lech = (du / gia - 1) * 100
rows = []
for theo, base in [("du_doan", du), ("rao", gia)]:
    nhom = pd.qcut(base, 10, labels=False)
    for g in range(10):
        m = nhom == g; w = Wm[:, cl_all[m]]
        bs_a = np.concatenate([wmedian(ape[m], w[s:s + 100]) for s in range(0, 1000, 100)])
        bs_l = np.concatenate([wmedian(lech[m], w[s:s + 100]) for s in range(0, 1000, 100)])
        rows.append(dict(theo=theo, nhom=g + 1, n=int(m.sum()), moc_min=base[m].min(), moc_max=base[m].max(),
                         MdAPE=np.median(ape[m]), MdAPE_lo=np.percentile(bs_a, 2.5), MdAPE_hi=np.percentile(bs_a, 97.5),
                         lech_tv=np.median(lech[m]), lech_lo=np.percentile(bs_l, 2.5), lech_hi=np.percentile(bs_l, 97.5)))
T6 = pd.DataFrame(rows)
h9 = pd.read_csv(OUT / "hinh_w3_9.csv", encoding="utf-8-sig")
r_ = T6[T6.theo == "rao"].reset_index(drop=True)
assert np.allclose(r_[["MdAPE", "MdAPE_lo", "MdAPE_hi", "lech_tv", "lech_lo", "lech_hi"]].values,
                   h9[["MdAPE", "MdAPE_lo", "MdAPE_hi", "lech_tv", "lech_lo", "lech_hi"]].values), "nhóm giá rao không khớp hinh_w3_9.csv"
say("  (kiểm: 10 nhóm giá rao tính lại khớp results/w3/hinh_w3_9.csv)")
T6.to_csv(OUT / "t11_theo_gia_du_doan.csv", index=False, encoding="utf-8-sig")
for theo, ten in [("du_doan", "giá dự đoán"), ("rao", "giá rao")]:
    say(f"  Theo {ten}:")
    for r in T6[T6.theo == theo].itertuples():
        say(f"    nhóm {r.nhom:2d} ({vn(r.moc_min, 1)}–{vn(r.moc_max, 1)} triệu đồng/m², n {r.n:,}): MdAPE {vn(r.MdAPE, 1)}% [{vn(r.MdAPE_lo, 1)}; {vn(r.MdAPE_hi, 1)}] | "
            f"độ lệch trung vị {vn(r.lech_tv, 1)}% [{vn(r.lech_lo, 1)}; {vn(r.lech_hi, 1)}]")
say("Xong T11.")
LOG.close()
