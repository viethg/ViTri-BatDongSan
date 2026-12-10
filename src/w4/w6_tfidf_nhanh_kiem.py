# Kiểm TF-IDF nhanh (decision_log điểm 362): dựng ma trận đếm toàn phần CV TP. HCM một lần (lưu cache), rồi tính lại điểm Ridge h8 của fold ngoài 0
# (5 fold trong + tin kiểm tra) bằng cách mới, so với điểm đã lưu của cách cũ (cache/w4/hcm_h8/diem_h8_f0.npz). Ngưỡng: lệch ≤ 1e-6.
# Chạy: python src/w4/w6_tfidf_nhanh_kiem.py → cache/w4/hcm_h8/kho_dem_cv.npz; results/w4/log_tfidf_nhanh.txt
import sys, time, unicodedata
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, scipy.sparse as sp, psutil
from eval_lib import ROOT
import w6_tfidf_nhanh as TN

LOG = open(ROOT / "results/w4/log_tfidf_nhanh.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | kiểm TF-IDF nhanh (điểm 362) =====")
F = pd.read_parquet(ROOT / "results/w4/hcm_folds.parquet"); Gp = pd.read_parquet(ROOT / "results/w4/hcm_groups.parquet")
d = pd.read_parquet(ROOT / "data/processed/df_scope_hcm.parquet", columns=["id", "y"])
cv = (F.tap == "cv").values; ids = F.id.values[cv]; y = d.y.values[cv]; nhom = Gp.nhom_don_vi.values[cv]; fold = F.fold_don_vi_s42.values[cv]
assert (d.id.values == F.id.values).all() and (Gp.id.values == F.id.values).all()
CA = ROOT / "cache/w4/hcm_h8"
fz = CA / "kho_dem_cv.npz"
if fz.exists():
    z = np.load(fz, allow_pickle=True); C = sp.csr_matrix((z["data"], z["indices"], z["indptr"]), shape=tuple(z["shape"])); P = C.copy(); P.data = z["pos"]
    kho = dict(C=C, names=z["names"], P=P); say("Nạp kho đếm đã lưu.")
else:
    vb = pd.read_parquet(ROOT / "cache/w4/hcm/h7_van_ban_che.parquet"); assert (vb.id.values == ids).all()
    txt = np.array([unicodedata.normalize("NFC", t).lower() for t in vb.van_ban.values], dtype=object); del vb
    t0 = time.time(); kho = TN.dem(txt); del txt; C = kho["C"]
    np.savez(fz, data=C.data, indices=C.indices, indptr=C.indptr, shape=np.array(C.shape), pos=kho["P"].data, names=kho["names"])
    say(f"Đếm toàn phần CV: {C.shape[0]:,} văn bản × {C.shape[1]:,} cụm (≥ 20 văn bản), nnz {C.nnz:,}; {time.time() - t0:.0f} giây; "
        f"bộ nhớ đỉnh {psutil.Process().memory_info().peak_wset / 2 ** 30:.2f} GB")
tr, te = np.flatnonzero(fold != 0), np.flatnonzero(fold == 0)
t0 = time.time(); s_tr, s_te = TN.diem_mot(kho, y, nhom, tr, te); t = time.time() - t0
z = np.load(CA / "diem_h8_f0.npz"); assert (z["tr"] == tr).all() and (z["te"] == te).all()
l1, l2 = np.abs(s_tr - z["s_tr"]).max(), np.abs(s_te - z["s_te"]).max()
say(f"Fold ngoài 0 (6 lần khớp): {t:.0f} giây (cách cũ khoảng 420 giây). Lệch lớn nhất so với cách cũ: tin học {l1:.2e}, tin kiểm tra {l2:.2e} → "
    + ("ĐẠT (≤ 1e-6)" if max(l1, l2) <= 1e-6 else "KHÔNG ĐẠT: không dùng cách mới"))
LOG.close()
