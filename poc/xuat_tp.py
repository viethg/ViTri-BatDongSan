# PoC: xuất dữ liệu cho TP. HCM (h8s) và Hà Nội (hn_7e) vào poc/data_hcm/, poc/data_hn/ (ngoài git). Như poc/xuat_du_lieu.py (Đà Nẵng).
# Chạy: C:\Users\ADMIN\miniconda3\python.exe poc/xuat_tp.py hcm|hn
# Chỉ học/gộp trên PHẦN CV: bộ mã hóa mức giá khu vực (LocationEncoder), PCA vector câu (TP. HCM; như cham_tap_khoa: PCA(32, random_state=42) trên
# cache/w4/hcm/h7_vec_che.npy), phân vị cho cảnh báo. Bảng tra đơn vị = mọi (quận, phường, đường) gặp trong df_scope (như Đà Nẵng).
# Không đọc file id tập khóa (tập khóa = cột tap của file fold). Không ghi văn bản tin. Log: results/w4/poc/log_xuat_<tp>.txt
import sys, time, json, shutil, pickle
sys.path.insert(0, "poc")
import numpy as np, pandas as pd, pyarrow.parquet as pq
import lib_poc as L
from eval_lib import LocationEncoder, NFC, SEED, ROOT

TP = sys.argv[1]; assert TP in ("hcm", "hn")
C = {"hcm": dict(mo="h8s", ten="TP. HCM", folds="results/w4/hcm_folds.parquet", tab="data/interim/hcm_tab_features.parquet"),
     "hn": dict(mo="hn_7e", ten="Hà Nội", folds="results/w4/hn/hn_folds.parquet", tab="data/interim/hn_tab_features.parquet")}[TP]
D = L.TP_DIR[TP]; D.mkdir(parents=True, exist_ok=True); TK = ROOT / "cache/w4/tap_khoa"
LOG = open(ROOT / f"results/w4/poc/log_xuat_{TP}.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, file=LOG, flush=True)
    try: print(s, flush=True)
    except Exception: pass
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} | xuất dữ liệu PoC {C['ten']} =====")
MAN = []
def ghi(ten, nguon, n=None):
    MAN.append(dict(file=ten, md5=L.md5_file(D / ten), nguon=nguon, so_dong=n)); say(f"  đã ghi {D.name}/{ten}" + (f" ({n:,} dòng)" if n is not None else ""))

mn = pd.read_csv(TK / f"manifest_{TP}.csv", encoding="utf-8-sig").set_index("file")
TT_ = {"hcm": "hcm_h8s", "hn": "hn_7e"}[TP]
F_MO, F_RG, F_X, F_DD = f"{TT_}_lightgbm.txt", f"{TT_}_ridge.parquet", f"{TT_}_dac_trung.parquet", f"{TP}_du_doan.parquet"
for f in (F_MO, F_RG, F_X, F_DD):
    ok = L.md5_file(TK / f) == mn.loc[f, "md5"]; say(f"md5 {f}: {'khớp' if ok else 'KHÔNG KHỚP'}"); assert ok
shutil.copyfile(TK / F_MO, D / "mo_hinh.txt"); ghi("mo_hinh.txt", f"cache/w4/tap_khoa/{F_MO}")
shutil.copyfile(TK / F_RG, D / "ridge.parquet"); ghi("ridge.parquet", f"cache/w4/tap_khoa/{F_RG}")
import lightgbm as lgb, sklearn
XK = pd.read_parquet(TK / F_X); FE = [c for c in XK.columns if c != "id"]
assert lgb.Booster(model_file=str(D / "mo_hinh.txt")).feature_name() == FE
(D / "schema.json").write_text(json.dumps({c: str(XK[c].dtype) for c in FE}, ensure_ascii=False), encoding="utf-8"); ghi("schema.json", F_X)

d = pq.read_table(ROOT / f"data/processed/df_scope_{TP}.parquet", columns=["id", "quan", "phuong_ten", "phuong", "don_vi", "street_name", "property_type_name", "area", "y"]).to_pandas()
F = pd.read_parquet(ROOT / C["folds"], columns=["id", "tap"]); assert (F.id.values == d.id.values).all()
cvm = (F.tap == "cv").values; khm = (F.tap == "khoa").values; del F
assert (d.id.values[khm] == XK.id.values).all(), "thứ tự tập khóa khác ma trận đã lưu"
say(f"df_scope_{TP}: {len(d):,} tin; phần CV {cvm.sum():,}; tập khóa {khm.sum():,}")

# ---------- mức giá khu vực (như cham_tap_khoa.loc: LocationEncoder().fit(b.iloc[tr], y[tr]) với tr = toàn phần CV) ----------
b = pd.DataFrame({"quan": d.quan.values, "phuong": d.phuong.values, "unit_cv": d.don_vi.values})
enc = LocationEncoder().fit(b.iloc[np.flatnonzero(cvm)], d.y.values[cvm])
js = {"mu": float(enc.mu), "maps": {k: [col, {str(g): float(v) for g, v in m.items()}] for k, (col, m) in enc.maps.items()},
      "counts": {str(k): int(v) for k, v in enc.counts.items()}}
(D / "muc_gia_khu_vuc.json").write_text(json.dumps(js, ensure_ascii=False), encoding="utf-8"); ghi("muc_gia_khu_vuc.json", "LocationEncoder trên phần CV")

# ---------- PCA vector câu (chỉ TP. HCM) ----------
if TP == "hcm":
    from sklearn.decomposition import PCA
    ids = pd.read_parquet(ROOT / "cache/w4/hcm/h7_van_ban_che.parquet", columns=["id"]).id.values
    E = np.load(ROOT / "cache/w4/hcm/h7_vec_che.npy", mmap_mode="r")
    perm = pd.Series(np.arange(len(ids)), index=ids).loc[d.id.values[cvm]].values
    V = np.asarray(E[perm], dtype=np.float32); del E
    t0 = time.time(); pca = PCA(32, random_state=SEED).fit(V)
    say(f"PCA: {V.shape[0]:,} × 768 ({time.time() - t0:.0f} giây); bộ giải {pca._fit_svd_solver}; tỉ lệ phương sai {pca.explained_variance_ratio_.sum():.4f}"); del V
    with open(D / "pca_van_ban.pkl", "wb") as fh: pickle.dump(pca, fh)
    ghi("pca_van_ban.pkl", "PCA(32, random_state=42) trên cache/w4/hcm/h7_vec_che.npy (phần CV)")

# ---------- danh sách chọn = bảng tra đơn vị ----------
d["ten"] = d.street_name.map(NFC); d["cv"] = cvm.astype(int)
ds = d.groupby(["quan", "phuong_ten", "phuong", "don_vi"]).agg(ten=("ten", lambda s: s.value_counts().index[0]), n_tin=("cv", "size"), n_tin_cv=("cv", "sum")).reset_index()
ds["n_unit_train"] = ds.don_vi.map(js["counts"]).fillna(0).astype(int); ds["muc_vi_tri"] = "duong_phuong"
ds.to_parquet(D / "danh_sach_chon.parquet", index=False); ghi("danh_sach_chon.parquet", f"df_scope_{TP}: quận × phường × đường", len(ds))

# ---------- phân vị (phần CV), độ tin cậy theo phường, chỉ số tập khóa ----------
tf = pd.read_parquet(ROOT / C["tab"], columns=["id", "frontage_width", "road_width", "floor_count", "bedroom_count", "bathroom_count"])
assert (tf.id.values == d.id.values).all()
cv = tf[cvm].assign(area=d.area.values[cvm], y=d.y.values[cvm], loai=d.property_type_name.values[cvm]); rows = []
for loai, g in cv.groupby("loai"):
    for c in ["area", "frontage_width", "road_width", "floor_count", "bedroom_count", "bathroom_count", "y"]:
        v = g[c].dropna(); rows.append(dict(loai=loai, cot=c, n=len(v), p005=v.quantile(0.005) if len(v) else np.nan, p995=v.quantile(0.995) if len(v) else np.nan))
pd.DataFrame(rows).to_csv(D / "phan_vi_cv.csv", index=False, encoding="utf-8-sig"); ghi("phan_vi_cv.csv", "phần CV", len(rows))
tp_ = pd.read_csv(ROOT / "results/w4/tap_khoa/theo_phuong.csv", encoding="utf-8-sig"); tp_ = tp_[(tp_.tap == C["ten"]) & (tp_.mo_hinh == C["mo"])]
khoa_ph = (d.quan.astype(str) + " | " + d.phuong.astype(str))                       # khóa phường như cham_tap_khoa.theo_phuong (TP. HCM, Hà Nội)
tp_ = tp_.merge(khoa_ph[cvm].value_counts().rename("n_cv").rename_axis("phuong").reset_index(), on="phuong", how="left")
tp_["phuong_hien"] = tp_.phuong.str.split("|").str[-1].str.strip() + " (" + tp_.phuong.str.split(" | ").str[0] + ")"
tp_.to_csv(D / "theo_phuong.csv", index=False, encoding="utf-8-sig"); ghi("theo_phuong.csv", "results/w4/tap_khoa/theo_phuong.csv", len(tp_))
cn = pd.read_csv(ROOT / f"results/w4/mo/cham_{TP}.csv", encoding="utf-8-sig"); cn = cn[(cn.mo_hinh == C["mo"]) & cn.nhom.isna()]
cn[["nhom", "n", "R2", "MdAPE", "MdPE"]].to_csv(D / "chi_so_v8.csv", index=False, encoding="utf-8-sig"); ghi("chi_so_v8.csv", f"results/w4/mo/cham_{TP}.csv (mô hình {C['mo']})", len(cn))
(D / "khoang.json").write_text("{}", encoding="utf-8"); ghi("khoang.json", "chưa có khoảng dự đoán cho mô hình này")

for k in ("che", "tab", "nhan", f"pham_vi_{TP}"): MAN.append(dict(file=f"doan:{k}", md5=L.DOAN_MD5[k], nguon="đoạn mã lấy nguyên văn", so_dong=None))
MAN += [dict(file="phien_ban:sklearn", md5=sklearn.__version__, nguon="phiên bản lúc xuất", so_dong=None),
        dict(file="phien_ban:lightgbm", md5=lgb.__version__, nguon="phiên bản lúc xuất", so_dong=None)]
pd.DataFrame(MAN).to_csv(D / "MANIFEST_POC.csv", index=False, encoding="utf-8-sig")
L.nap.cache_clear(); L.nap(TP); say(f"MANIFEST_POC.csv: {len(MAN)} dòng; lib_poc.nap('{TP}') nạp được. Xong.")
