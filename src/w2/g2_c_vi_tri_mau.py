# Thế hệ 2, C2.2 bước 1–2: rút 150 tin phần CV để đọc tay, ghi hai file đọc tay và một file khóa. Đặc tả: docs/w2/specs/C_trong_don_vi.md phần C2.2.
#   - 50 tin mỗi lớp dự đoán (MT, KIET, KHONG_RO), seed 42, chỉ phần CV (tap == "cv").
#   - Không lấy tin đã có trong các file đọc tay cũ của results/w2/audit/ (mọi id dạng r<số> xuất hiện trong các file đó).
#   - Không lấy tin thuộc "vùng phát triển" (scope_row chia hết cho 5): vùng này người viết regex đã đọc để kiểm luật, nên mẫu đọc tay
#     chỉ rút từ vùng còn lại để vẫn là thước đo độc lập (người viết không chỉnh regex theo mẫu này và không đọc nó).
#   - Thứ tự 150 tin xáo ngẫu nhiên (seed 42).
# Hai file đọc tay KHÔNG chứa kết quả của bộ phân loại:
#   results/w2/audit/g2_vi_tri_doc.txt   (id, tiêu đề, mô tả; văn bản gốc)
#   results/w2/audit/g2_vi_tri_nhan.csv  (id và các cột nhãn để trống: vi_tri_nhan, do_rong_nhan, do_sau_nhan, ghi_chu; cùng thứ tự)
# Kết quả của bộ phân loại cho 150 tin này nằm riêng ở results/w2/audit/g2_vi_tri_khoa.csv (id, lớp dự đoán, độ rộng, độ sâu) để chấm ở bước 4; người đọc nhãn không mở file này.
# Chạy từ thư mục dự án (sau khi chạy src/w2/g2_c_vi_tri.py): python src/w2/g2_c_vi_tri_mau.py
# Nhật ký: results/w2/log_g2_c_vi_tri_mau.txt. Không in nội dung tin nào.
import sys, re, glob, os
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import load_p1
from g2_b1_lib import Log, so

SEED = 42
N_MOI_LOP = 50
LOP = ["MT", "KIET", "KHONG_RO"]
say = Log("results/w2/log_g2_c_vi_tri_mau.txt")

b = load_p1(with_osm=False)
assert len(b) == 51511
vt = pd.read_parquet("data/interim/vi_tri_vi_mo_p1.parquet")
assert (vt.scope_row.values == b.scope_row.values).all() and (vt.id.values == b.id.values).all()
b["vi_tri"], b["do_rong"], b["do_sau"] = vt.vi_tri.values, vt.do_rong_hem_m.values, vt.do_sau_hem_m.values
b = b[b.tap == "cv"].reset_index(drop=True)                     # chỉ phần CV từ dòng này
assert len(b) == 43187 and (b.tap == "cv").all()

# id trong các file đọc tay cũ (không tính ba file của chính bước này, để chạy lại cho cùng kết quả)
cu = set()
for f in glob.glob("results/w2/audit/*") + glob.glob("src/w2/audit/*.py"):   # trước 22/11/2026: W2/audit/* (gồm cả script audit_1111*.py)
    if os.path.basename(f).startswith("g2_vi_tri_") or os.path.isdir(f):
        continue
    try:
        cu |= set(re.findall(r"\br\d+\b", open(f, encoding="utf-8-sig").read()))
    except UnicodeDecodeError:
        pass
say(f"Id dạng r<số> trong các file đọc tay cũ của results/w2/audit/: {so(len(cu))}; trong số đó thuộc phần CV: {so(b.id.isin(cu).sum())}")
loai_cu = b.id.isin(cu).values
loai_pt = (b.scope_row % 5 == 0).values
say(f"Loại khỏi vùng rút mẫu: tin có trong file đọc tay cũ {so(loai_cu.sum())}; tin thuộc vùng phát triển regex (scope_row chia hết cho 5) {so(loai_pt.sum())}; "
    f"hợp {so((loai_cu | loai_pt).sum())}/{so(len(b))}")
pool = b[~(loai_cu | loai_pt)].sort_values("scope_row").reset_index(drop=True)

rng = np.random.default_rng(SEED)
parts = []
for c in LOP:
    p = pool[pool.vi_tri == c]
    assert len(p) >= N_MOI_LOP, (c, len(p))
    say(f"Lớp {c}: {so((b.vi_tri == c).sum())} tin CV; vùng rút mẫu {so(len(p))}; rút {N_MOI_LOP}")
    parts.append(p.iloc[np.sort(rng.choice(len(p), N_MOI_LOP, replace=False))])
mau = pd.concat(parts).iloc[lambda d: rng.permutation(len(d))].reset_index(drop=True)      # xáo thứ tự
assert len(mau) == 150 and mau.id.is_unique and (mau.tap == "cv").all() and not mau.id.isin(cu).any()
assert mau.vi_tri.value_counts().reindex(LOP).tolist() == [N_MOI_LOP] * 3

# văn bản gốc (chỉ của 150 tin này)
raw = pd.read_parquet("data/raw/danang_raw.parquet", columns=["name", "description"])
assert isinstance(raw.index, pd.RangeIndex)
ten, mo = raw.name.values[mau.raw_row.values], raw.description.values[mau.raw_row.values]
del raw

os.makedirs("results/w2/audit", exist_ok=True)
with open("results/w2/audit/g2_vi_tri_doc.txt", "w", encoding="utf-8") as f:
    f.write("Mẫu 150 tin để đọc tay vị trí vi mô. Thứ tự ngẫu nhiên. Mỗi tin: id, TIÊU ĐỀ, MÔ TẢ (văn bản gốc).\n"
            "Nhãn ghi vào results/w2/audit/g2_vi_tri_nhan.csv theo đúng id.\n\n")
    for i, (id_, t, m) in enumerate(zip(mau.id, ten, mo), 1):
        f.write(f"=== {i} | {id_}\nTIÊU ĐỀ: {t if isinstance(t, str) else ''}\nMÔ TẢ: {m if isinstance(m, str) else ''}\n\n")
pd.DataFrame({"id": mau.id, "vi_tri_nhan": "", "do_rong_nhan": "", "do_sau_nhan": "", "ghi_chu": ""}).to_csv(
    "results/w2/audit/g2_vi_tri_nhan.csv", index=False, encoding="utf-8-sig")
pd.DataFrame({"id": mau.id, "vi_tri_du_doan": mau.vi_tri, "do_rong_du_doan": mau.do_rong, "do_sau_du_doan": mau.do_sau}).to_csv(
    "results/w2/audit/g2_vi_tri_khoa.csv", index=False, encoding="utf-8-sig")

# kiểm hai file đọc tay: không chứa kết quả của bộ phân loại, không chứa tin của tập kiểm tra cuối, cùng thứ tự với nhau
nhan = pd.read_csv("results/w2/audit/g2_vi_tri_nhan.csv", encoding="utf-8-sig")
khoa = pd.read_csv("results/w2/audit/g2_vi_tri_khoa.csv", encoding="utf-8-sig")
doc = open("results/w2/audit/g2_vi_tri_doc.txt", encoding="utf-8").read()
ids_doc = re.findall(r"^=== \d+ \| (r\d+)$", doc, flags=re.M)
assert list(nhan.columns) == ["id", "vi_tri_nhan", "do_rong_nhan", "do_sau_nhan", "ghi_chu"]
assert nhan[["vi_tri_nhan", "do_rong_nhan", "do_sau_nhan", "ghi_chu"]].isna().all().all()
assert ids_doc == nhan.id.tolist() == khoa.id.tolist() and len(ids_doc) == 150
assert not set(ids_doc) & set(b.id[b.tap != "cv"]) and set(ids_doc) <= set(b.id)
assert doc.count("\n=== ") + doc.startswith("=== ") == 150 and doc.count("\nTIÊU ĐỀ: ") == 150 and doc.count("\nMÔ TẢ: ") == 150   # đúng 3 trường mỗi tin, không trường nào khác
doi_lop = int((khoa.vi_tri_du_doan.values[1:] != khoa.vi_tri_du_doan.values[:-1]).sum())
say(f"\nĐã ghi 150 tin: {so(len(doc))} ký tự trong g2_vi_tri_doc.txt.")
say("Kiểm: hai file đọc tay cùng thứ tự id với file khóa; file nhãn chỉ có id và 4 cột trống; file đọc tay chỉ có id, tiêu đề, mô tả; không tin nào của tập kiểm tra cuối.")
say(f"Kiểm xáo trộn: số lần lớp dự đoán đổi giữa hai tin liền nhau {doi_lop}/149 (xáo ngẫu nhiên kỳ vọng khoảng 99; xếp theo lớp sẽ là 2).")
say(f"Mẫu theo loại hình: " + ", ".join(f"{k} {v}" for k, v in mau.loai.value_counts().items()) + f"; chỉ biết phường (xy_muc_phuong = 1): {int(mau.xy_muc_phuong.sum())}")
say(f"Trong lớp KIET của mẫu: có độ rộng {int(mau[mau.vi_tri == 'KIET'].do_rong.notna().sum())}/50, có độ sâu {int(mau[mau.vi_tri == 'KIET'].do_sau.notna().sum())}/50 (số của file khóa; không in nội dung).")
say("Không in nội dung tin nào.")
