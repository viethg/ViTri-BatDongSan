# Phép B1 (docs/w4/SPEC_DO_ABC.md mục 2; decision_log điểm 413): xuất 30 tin kiểm tay và chấm bộ phân loại vị trí vi mô (C2.2 bước 4). Ban đầu mọi số là TẠM; điểm 420: người dùng kiểm 30 tin, đồng ý 29/30, bỏ chữ "tạm".
# cho tới khi người dùng kiểm xong 30 tin. Bộ phân loại đóng băng; không sửa regex. Không học mô hình.
# Chạy: python src/w4/abc_b1_cham_nhan.py → results/w4/do_abc/{kiem_tay_30.csv, b_nhan_cham.csv, b_nham_lan.csv, log_b1.txt}
import sys
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import load_p1, git_commit, ROOT

OUT = ROOT / "results/w4/do_abc"; OUT.mkdir(parents=True, exist_ok=True)
LOG = open(OUT / "log_b1.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
TRANG_THAI = "người dùng kiểm 30 tin: đồng ý 29/30"     # điểm 420 (28/11): đạt ngưỡng 90%, bỏ chữ "tạm"; trước đó là "tạm"
say(f"===== phép B1 (điểm 413, 420) | commit {git_commit()} | {TRANG_THAI} =====")

N = pd.read_csv(ROOT / "results/w2/audit/g2_vi_tri_nhan.csv", encoding="utf-8")
K = pd.read_csv(ROOT / "results/w2/audit/g2_vi_tri_khoa.csv", encoding="utf-8")
assert len(N) == len(K) == 195 and set(N.id) == set(K.id) and N.vi_tri_nhan.notna().all()
d = N.merge(K, on="id", how="left", validate="1:1")
b = load_p1(); b = b[b.tap == "cv"]; assert len(b) == 43187
assert d.id.isin(b.id).all(), "có tin mẫu ngoài phần CV"
vt = pd.read_parquet(ROOT / "data/interim/vi_tri_vi_mo_p1.parquet").set_index("id")
# bộ phân loại hiện tại (đóng băng) phải trùng file khóa lúc rút mẫu
cur = vt.loc[d.id]
assert (cur.vi_tri.values == d.vi_tri_du_doan.values).all() and (cur.mt_kem_so.values == d.mt_kem_so.values).all(), "bộ phân loại khác file khóa — dừng"
say("Kiểm: lớp và cờ mt_kem_so của bộ phân loại hiện tại trùng file khóa lúc rút mẫu (195/195).")

# ---------------------------------------------------------------- bước 2: 30 tin kiểm tay
chinh = d[d.tang_mau != "A_them"].reset_index(drop=True); assert len(chinh) == 150
rng = np.random.default_rng(42); chon = []
for lop in ["MT", "KIET", "KHONG_RO"]:
    idx = np.flatnonzero(chinh.vi_tri_nhan.values == lop)
    assert len(idx) >= 10, f"lớp {lop} có dưới 10 nhãn"
    chon += list(idx[rng.choice(len(idx), 10, replace=False)])
chon = np.array(chon)[rng.permutation(30)]
raw = pd.read_parquet(ROOT / "data/raw/danang_raw.parquet", columns=["name", "description"])
rr = b.set_index("id").raw_row
t30 = chinh.iloc[chon]
KT = pd.DataFrame({"stt": np.arange(1, 31), "id": t30.id.values,
                   "tieu_de": raw.name.values[rr.loc[t30.id].values], "mo_ta": raw.description.values[rr.loc[t30.id].values],
                   "vi_tri_nhan": t30.vi_tri_nhan.values, "do_rong_nhan": t30.do_rong_nhan.values, "do_sau_nhan": t30.do_sau_nhan.values,
                   "ghi_chu_doc_mu": t30.ghi_chu.values, "dong_y": "", "ghi_chu": ""})
assert not any(c.endswith("du_doan") or c in ("tang_mau", "mt_kem_so") for c in KT.columns)
_f = OUT / "kiem_tay_30.csv"
if _f.exists() and (pd.read_csv(_f, encoding="utf-8-sig", dtype=str, keep_default_na=False).dong_y != "").any():
    # file đã có câu trả lời của người dùng (điểm 420): không ghi đè; chỉ kiểm cùng 30 tin
    assert list(pd.read_csv(_f, encoding="utf-8-sig", dtype=str).id) == list(KT.id), "kiem_tay_30.csv khác mẫu rút lại — dừng"
    say("kiem_tay_30.csv đã có câu trả lời của người dùng: KHÔNG ghi đè (cùng 30 tin, cùng thứ tự).")
else:
    KT.to_csv(_f, index=False, encoding="utf-8-sig")
say(f"Đã ghi results/w4/do_abc/kiem_tay_30.csv: 30 tin (nhãn MT {int((KT.vi_tri_nhan == 'MT').sum())}, KIET {int((KT.vi_tri_nhan == 'KIET').sum())}, "
    f"KHONG_RO {int((KT.vi_tri_nhan == 'KHONG_RO').sum())}); không có cột kết quả bộ phân loại.")

# ---------------------------------------------------------------- bước 3: chấm (C2.2 bước 4)
def wilson(k, n, z=1.959964):
    if n == 0: return (np.nan, np.nan, np.nan)
    p = k / n; den = 1 + z * z / n; c = (p + z * z / (2 * n)) / den; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return p, c - h, c + h
R = []
def ghi(muc, k, n, nguong=None, ghi_chu=""):
    p, lo, hi = wilson(k, n)
    dat = "" if nguong is None else ("ĐẠT" if p >= nguong else "KHÔNG ĐẠT")
    R.append(dict(muc=muc, k=k, n=n, ti_le_pct=p * 100, wilson_lo_pct=lo * 100, wilson_hi_pct=hi * 100,
                  nguong_pct=None if nguong is None else nguong * 100, ket_qua=dat, ghi_chu=ghi_chu, trang_thai=TRANG_THAI))
    say(f"  {muc}: {k}/{n} = {p * 100:.1f}% [Wilson {lo * 100:.1f}; {hi * 100:.1f}]" + (f" | ngưỡng ≥ {nguong * 100:.0f}% → {dat}" if nguong else "") + (f" | {ghi_chu}" if ghi_chu else ""))

say("\n=== Chấm bộ phân loại (C2.2 bước 4; mẫu chính 150 tin, 50 mỗi lớp dự đoán) ===")
for lop in ["MT", "KIET"]:
    s = chinh[chinh.vi_tri_du_doan == lop]; ghi(f"Độ đúng lớp {lop}", int((s.vi_tri_nhan == lop).sum()), len(s), 0.90)
s = chinh[chinh.vi_tri_du_doan == "KHONG_RO"]
for lop in ["MT", "KIET", "KHONG_RO"]:
    ghi(f"Trong 50 tin bộ phân loại gán KHONG_RO: nhãn {lop}", int((s.vi_tri_nhan == lop).sum()), len(s))
# độ rộng, độ sâu: mọi tin (195) có cả hai giá trị
w = d[(d.vi_tri_du_doan == "KIET") & (d.vi_tri_nhan == "KIET") & d.do_rong_du_doan.notna() & d.do_rong_nhan.notna()]
ghi("Độ rộng hẻm lệch ≤ 0,5 m (tin KIET có cả hai giá trị)", int((np.abs(w.do_rong_du_doan - w.do_rong_nhan) <= 0.5).sum()), len(w), 0.80)
for r in w.itertuples():
    if abs(r.do_rong_du_doan - r.do_rong_nhan) > 0.5: say(f"    lệch độ rộng: {r.id} bộ phân loại {r.do_rong_du_doan} m, nhãn {r.do_rong_nhan} m")
q = d[d.do_sau_du_doan.notna() & d.do_sau_nhan.notna()]
ok = np.abs(q.do_sau_du_doan - q.do_sau_nhan) <= np.maximum(5, 0.2 * q.do_sau_nhan)
if len(q) >= 15: ghi("Độ sâu lệch ≤ max(5 m; 20%)", int(ok.sum()), len(q), 0.80)
else: ghi("Độ sâu lệch ≤ max(5 m; 20%)", int(ok.sum()), len(q), None, "dưới 15 tin có cả hai giá trị: chỉ mô tả, không áp ngưỡng")
# nhóm A / nhóm B của lớp MT (điểm 49, 67)
A_ = d[(d.vi_tri_du_doan == "MT") & (d.mt_kem_so == True)]; B_ = chinh[(chinh.vi_tri_du_doan == "MT") & (chinh.mt_kem_so == False)]
say(f"\nNhóm A (MT + mt_kem_so): {len(A_)} tin (mẫu chính {int((A_.tang_mau == 'MT').sum())}, A_them {int((A_.tang_mau == 'A_them').sum())}); nhóm B (mẫu chính): {len(B_)} tin")
kA, kB = int((A_.vi_tri_nhan == "MT").sum()), int((B_.vi_tri_nhan == "MT").sum())
ghi("p_A: độ đúng MT của nhóm A (mặt tiền + số)", kA, len(A_)); ghi("p_B: độ đúng MT của nhóm B", kB, len(B_))
pA, pB = kA / len(A_), kB / len(B_)
say(f"  Ước có trọng số 0,196 × p_A + 0,804 × p_B = {(0.196 * pA + 0.804 * pB) * 100:.1f}%")
ban = "vi_tri_r8" if pA < 0.80 else "vi_tri"
say(f"  Luật điểm 67: p_A = {pA * 100:.1f}% → bản chính của B2 dùng cột `{ban}`" + (" (nhóm A xếp vào KHONG_RO); bản `vi_tri` thành R8" if ban == "vi_tri_r8" else "; `vi_tri_r8` là R8"))
# ma trận nhầm lẫn
NL = pd.crosstab(chinh.vi_tri_du_doan.rename("bo_phan_loai"), chinh.vi_tri_nhan.rename("nhan_doc_mu"))
NL.to_csv(OUT / "b_nham_lan.csv", encoding="utf-8-sig"); say("\nMa trận nhầm lẫn (mẫu chính 150 tin; hàng = bộ phân loại, cột = nhãn):\n" + NL.to_string())
# theo luồng 'tang_mau' A_them: nhãn
say("45 tin A_them (đều được bộ phân loại gán MT): " + ", ".join(f"{k} {v}" for k, v in d[d.tang_mau == "A_them"].vi_tri_nhan.value_counts().items()))
pMT = [r for r in R if r["muc"] == "Độ đúng lớp MT"][0]["ti_le_pct"] / 100; pKI = [r for r in R if r["muc"] == "Độ đúng lớp KIET"][0]["ti_le_pct"] / 100
dat = pMT >= 0.9 and pKI >= 0.9
say(f"\nKẾT LUẬN ({TRANG_THAI}): bộ phân loại {'ĐẠT' if dat else 'KHÔNG ĐẠT'} ngưỡng C2.2 (MT {pMT * 100:.0f}%, KIET {pKI * 100:.0f}%; ngưỡng 90% mỗi lớp). "
    + ("Chạy B2, B3, B4." if dat else "Theo đặc tả mục 2: không sửa regex; B2 chạy như phép mô tả, nhãn 'bộ phân loại chưa đạt'; dừng, không chạy B3, B4.")
    + f" Hệ số R7 = 1 / (p_MT + p_KIET − 1) = {1 / (pMT + pKI - 1):.3f}.")
T = pd.DataFrame(R); T.to_csv(OUT / "b_nhan_cham.csv", index=False, encoding="utf-8-sig")
pd.Series(dict(p_MT=pMT, p_KIET=pKI, p_A=pA, p_B=pB, ban_chinh=ban, dat=dat)).to_json(OUT / "b1_tom_tat.json", force_ascii=False, indent=1)
LOG.close()
