# Thế hệ 2, C2.2: rút thêm 45 tin "mặt tiền + số" (nhóm A) vào mẫu đọc tay vị trí vi mô. Prompt: docs/w2/specs/prompt_C_mau_nhom_A.md; sổ: decision_log.md điểm 66–67.
# Không học mô hình; không sửa bộ phân loại; không gán nhãn; không in nội dung tin hay nội dung file khóa. Chỉ phần CV.
#   1. assert bộ phân loại chưa đổi: chạy lại phan_loai_vi_tri và mt_kem_so trên phần CV, khớp data/interim/vi_tri_vi_mo_p1.parquet (vi_tri, do_sau_hem_m, mt_kem_so).
#      assert chưa có nhãn nào trong results/w2/audit/g2_vi_tri_nhan.csv.
#   2. Rút 45 tin nhóm A (vi_tri == "MT" và mt_kem_so), seed 44, cùng vùng rút như mẫu cũ (ngoài vùng phát triển regex scope_row % 5 == 0, ngoài các file đọc tay cũ
#      của results/w2/audit/ không kể g2_vi_tri_*), không trùng 150 tin đã rút.
#   3. Ghi lại ba file với 195 tin (150 cũ giữ nguyên id + 45 mới), thứ tự xáo lại bằng seed 44:
#      results/w2/audit/g2_vi_tri_doc.txt, g2_vi_tri_nhan.csv (cùng định dạng cũ, cho người đọc; không chứa kết quả phân loại hay dấu hiệu đợt rút),
#      g2_vi_tri_khoa.csv (id, lớp dự đoán, độ rộng, độ sâu + tang_mau + mt_kem_so; người đọc không mở).
# Chạy lại được: nếu file khóa đã có cột tang_mau thì 150 tin cũ là các dòng tang_mau != "A_them".
# Chạy từ thư mục dự án: python src/w2/g2_c_vi_tri_mau_A.py. Nhật ký: results/w2/log_g2_c_vi_tri_mau_A.txt.
import sys, re, glob, os
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import load_p1
from g2_b1_lib import Log, so
from g2_c_vi_tri import phan_loai_vi_tri, mt_kem_so

SEED = 44
N_THEM = 45
say = Log("results/w2/log_g2_c_vi_tri_mau_A.txt")

# ---------- dữ liệu: chỉ phần CV ----------
b = load_p1(with_osm=False)
assert len(b) == 51511
vt = pd.read_parquet("data/interim/vi_tri_vi_mo_p1.parquet")
assert (vt.scope_row.values == b.scope_row.values).all() and (vt.id.values == b.id.values).all()
cv_mask = (b.tap == "cv").values
b["vi_tri"], b["do_rong"], b["do_sau"], b["mt_kem_so"] = vt.vi_tri.values, vt.do_rong_hem_m.values, vt.do_sau_hem_m.values, vt.mt_kem_so.values
cv = b[cv_mask].reset_index(drop=True)                               # chỉ phần CV từ dòng này
assert len(cv) == 43187 and (cv.tap == "cv").all()
del b

# ---------- assert 1: bộ phân loại chưa đổi ----------
raw = pd.read_parquet("data/raw/danang_raw.parquet", columns=["name", "description"])
assert isinstance(raw.index, pd.RangeIndex)
raw = raw.iloc[cv.raw_row.values]                                      # chỉ các tin gốc của phần CV
kq = pd.DataFrame([phan_loai_vi_tri(t, m) for t, m in zip(raw.name.values, raw.description.values)])
mks = np.array([mt_kem_so(t, m) for t, m in zip(raw.name.values, raw.description.values)])
ok_vt = (kq.vi_tri.values == cv.vi_tri.values).all()
ok_sau = np.array_equal(kq.do_sau_hem_m.astype("float32").values, cv.do_sau.values.astype("float32"), equal_nan=True)
ok_mks = (mks == cv.mt_kem_so.values.astype(bool)).all()
say(f"ASSERT 1 (bộ phân loại chưa đổi), chạy lại trên {so(len(cv))} tin phần CV so với data/interim/vi_tri_vi_mo_p1.parquet: "
    f"vi_tri khớp {ok_vt} ({so((kq.vi_tri.values != cv.vi_tri.values).sum())} tin lệch); do_sau_hem_m khớp {ok_sau}; mt_kem_so khớp {ok_mks} ({so((mks != cv.mt_kem_so.values.astype(bool)).sum())} tin lệch)")
assert ok_vt and ok_sau and ok_mks, "bộ phân loại đã đổi so với file đã lưu"

# ---------- assert 2: chưa có nhãn ----------
nhan_cu = pd.read_csv("results/w2/audit/g2_vi_tri_nhan.csv", encoding="utf-8-sig")
cot_nhan = ["vi_tri_nhan", "do_rong_nhan", "do_sau_nhan", "ghi_chu"]
assert list(nhan_cu.columns) == ["id"] + cot_nhan
chua_nhan = bool(nhan_cu[cot_nhan].isna().all().all())
say(f"ASSERT 2 (chưa có nhãn nào trong g2_vi_tri_nhan.csv): {nhan_cu[cot_nhan].notna().sum().sum()} ô có giá trị trong {so(len(nhan_cu))} dòng → {chua_nhan}")
assert chua_nhan, "đã có nhãn trong g2_vi_tri_nhan.csv; không ghi đè"

# ---------- 150 tin cũ ----------
khoa_cu = pd.read_csv("results/w2/audit/g2_vi_tri_khoa.csv", encoding="utf-8-sig")
if "tang_mau" in khoa_cu.columns:                                     # chạy lại: bỏ 45 tin đợt này
    khoa_cu = khoa_cu[khoa_cu.tang_mau != "A_them"]
    tang_cu = khoa_cu.tang_mau.values
else:
    tang_cu = khoa_cu.vi_tri_du_doan.values                            # tầng của đợt đầu = lớp dự đoán
assert len(khoa_cu) == 150 and khoa_cu.id.is_unique and set(khoa_cu.id) <= set(cv.id)
ids_cu = khoa_cu.id.values
c = cv.set_index("id").loc[ids_cu]
assert (c.vi_tri.values == khoa_cu.vi_tri_du_doan.values).all(), "lớp dự đoán trong file khóa cũ khác file đã lưu"
say(f"150 tin cũ: tầng " + ", ".join(f"{t} {int((tang_cu == t).sum())}" for t in ["MT", "KIET", "KHONG_RO"]) + f"; trong đó nhóm A (MT và mt_kem_so): {int((c.vi_tri.eq('MT') & c.mt_kem_so.astype(bool)).sum())}")

# ---------- rút 45 tin nhóm A ----------
cu = set()
for f in glob.glob("results/w2/audit/*") + glob.glob("src/w2/audit/*.py"):   # trước 22/11/2026: W2/audit/* (gồm cả script audit_1111*.py)
    if os.path.basename(f).startswith("g2_vi_tri_") or os.path.isdir(f):
        continue
    try:
        cu |= set(re.findall(r"\br\d+\b", open(f, encoding="utf-8-sig").read()))
    except UnicodeDecodeError:
        pass
loai_cu = cv.id.isin(cu).values
loai_pt = (cv.scope_row % 5 == 0).values
nhom_A = ((cv.vi_tri == "MT") & cv.mt_kem_so.astype(bool)).values
vung = ~(loai_cu | loai_pt)
da_rut = cv.id.isin(ids_cu).values
pool = cv[nhom_A & vung & ~da_rut].sort_values("scope_row").reset_index(drop=True)
say(f"Nhóm A phần CV: {so(nhom_A.sum())} tin; trong vùng rút (ngoài vùng phát triển {so(loai_pt.sum())} tin và ngoài {so(loai_cu.sum())} tin trong file đọc tay cũ): "
    f"{so((nhom_A & vung).sum())} tin; trong đó đã có trong 150 tin cũ {so((nhom_A & vung & da_rut).sum())}; còn lại để rút: {so(len(pool))}")
assert len(pool) >= N_THEM
rng = np.random.default_rng(SEED)
moi = pool.iloc[np.sort(rng.choice(len(pool), N_THEM, replace=False))]
assert moi.id.is_unique and not moi.id.isin(ids_cu).any() and not moi.id.isin(cu).any() and (moi.scope_row % 5 != 0).all() and (moi.tap == "cv").all()
assert ((moi.vi_tri == "MT") & moi.mt_kem_so.astype(bool)).all()

# ---------- ghép 195 tin, xáo bằng seed 44 ----------
cu_df = cv.set_index("id").loc[ids_cu].reset_index()
cu_df["tang_mau"] = tang_cu
moi = moi.assign(tang_mau="A_them")
mau = pd.concat([cu_df, moi], ignore_index=True).sort_values("scope_row").reset_index(drop=True)   # thứ tự chuẩn trước khi xáo: kết quả không phụ thuộc thứ tự dòng của file khóa cũ
mau = mau.iloc[rng.permutation(len(mau))].reset_index(drop=True)
assert len(mau) == 195 and mau.id.is_unique and (mau.tap == "cv").all() and set(ids_cu) <= set(mau.id)

# văn bản gốc của 195 tin (chỉ phần CV)
raw_all = pd.read_parquet("data/raw/danang_raw.parquet", columns=["name", "description"])
ten, mo = raw_all.name.values[mau.raw_row.values], raw_all.description.values[mau.raw_row.values]
del raw_all

with open("results/w2/audit/g2_vi_tri_doc.txt", "w", encoding="utf-8") as f:
    f.write(f"Mẫu {len(mau)} tin để đọc tay vị trí vi mô. Thứ tự ngẫu nhiên. Mỗi tin: id, TIÊU ĐỀ, MÔ TẢ (văn bản gốc).\n"
            "Nhãn ghi vào results/w2/audit/g2_vi_tri_nhan.csv theo đúng id.\n\n")
    for i, (id_, t, m) in enumerate(zip(mau.id, ten, mo), 1):
        f.write(f"=== {i} | {id_}\nTIÊU ĐỀ: {t if isinstance(t, str) else ''}\nMÔ TẢ: {m if isinstance(m, str) else ''}\n\n")
pd.DataFrame({"id": mau.id, "vi_tri_nhan": "", "do_rong_nhan": "", "do_sau_nhan": "", "ghi_chu": ""}).to_csv("results/w2/audit/g2_vi_tri_nhan.csv", index=False, encoding="utf-8-sig")
pd.DataFrame({"id": mau.id, "vi_tri_du_doan": mau.vi_tri, "do_rong_du_doan": mau.do_rong, "do_sau_du_doan": mau.do_sau,
              "tang_mau": mau.tang_mau, "mt_kem_so": mau.mt_kem_so.astype(bool)}).to_csv("results/w2/audit/g2_vi_tri_khoa.csv", index=False, encoding="utf-8-sig")

# ---------- kiểm ba file vừa ghi ----------
nhan = pd.read_csv("results/w2/audit/g2_vi_tri_nhan.csv", encoding="utf-8-sig")
khoa = pd.read_csv("results/w2/audit/g2_vi_tri_khoa.csv", encoding="utf-8-sig")
doc = open("results/w2/audit/g2_vi_tri_doc.txt", encoding="utf-8").read()
ids_doc = re.findall(r"^=== \d+ \| (r\d+)$", doc, flags=re.M)
assert list(nhan.columns) == ["id"] + cot_nhan and nhan[cot_nhan].isna().all().all()
assert ids_doc == nhan.id.tolist() == khoa.id.tolist() and len(ids_doc) == 195
assert doc.count("\nTIÊU ĐỀ: ") == 195 and doc.count("\nMÔ TẢ: ") == 195 and doc.count("\n=== ") + doc.startswith("=== ") == 195   # đúng 3 trường mỗi tin
assert set(ids_cu) <= set(ids_doc) and not set(ids_doc) & set(cu)
n_A_tong = int((khoa.vi_tri_du_doan.eq("MT") & khoa.mt_kem_so).sum())
dem = khoa.tang_mau.value_counts()
say(f"\nĐã ghi {so(len(mau))} tin ({so(len(doc))} ký tự trong g2_vi_tri_doc.txt).")
say("Số tin theo tang_mau trong file khóa: " + ", ".join(f"{t} {int(dem.get(t, 0))}" for t in ["MT", "KIET", "KHONG_RO", "A_them"]) + " (phải 50, 50, 50, 45)")
say(f"Số tin nhóm A tổng cộng trong 195 tin: {n_A_tong} (phải 50); trong đó từ 150 tin cũ {n_A_tong - int((khoa.tang_mau == 'A_them').sum())}, từ đợt mới {int((khoa.tang_mau == 'A_them').sum())}")
say("Kiểm hai file cho người đọc: g2_vi_tri_nhan.csv chỉ có id và 4 cột nhãn trống; g2_vi_tri_doc.txt chỉ có id, tiêu đề, mô tả (đúng 3 trường mỗi tin); cùng thứ tự id với file khóa; "
    "không chứa lớp dự đoán, cờ mt_kem_so hay tầng mẫu; không tin nào của tập kiểm tra cuối.")
doi = int((khoa.tang_mau.values[1:] != khoa.tang_mau.values[:-1]).sum())
say(f"Kiểm xáo trộn: số lần tang_mau đổi giữa hai tin liền nhau {doi}/194. Không in nội dung tin nào.")
assert (dem.reindex(["MT", "KIET", "KHONG_RO", "A_them"]).values == [50, 50, 50, 45]).all() and n_A_tong == 50
