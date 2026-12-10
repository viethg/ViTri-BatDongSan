# Đo tốc độ một lần khớp điểm Ridge TP. HCM (decision_log điểm 362; không đổi kết quả nào). Fold ngoài 0, fold trong 0 của fold_don_vi_s42.
# Tách thời gian: (1) tách cụm + đếm (CountVectorizer, n-gram 1–3) trên tin khớp; (2) lọc từ vựng (min_df, max_df, max_features) + IDF; (3) áp lên tin chấm;
# (4) Ridge alpha 3: khớp; (5) dự đoán. Đo cả bộ nhớ đỉnh của tiến trình.
# Chạy: python src/w4/w6_h8_do_toc_do.py → results/w4/log_h8_toc_do.txt
import sys, time, unicodedata
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, psutil
from sklearn.model_selection import GroupKFold
from sklearn.feature_extraction.text import CountVectorizer, TfidfTransformer
from sklearn.linear_model import Ridge
from eval_lib import SEED, ROOT
import w6_7e_lib as E7

LOG = open(ROOT / "results/w4/log_h8_toc_do.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
pr = psutil.Process()
gb = lambda: pr.memory_info().rss / 2 ** 30
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | đo tốc độ một lần khớp (điểm 362) =====")
F = pd.read_parquet(ROOT / "results/w4/hcm_folds.parquet"); Gp = pd.read_parquet(ROOT / "results/w4/hcm_groups.parquet")
d = pd.read_parquet(ROOT / "data/processed/df_scope_hcm.parquet", columns=["id", "y"])
cv = (F.tap == "cv").values; ids = F.id.values[cv]; y = d.y.values[cv]; nhom = Gp.nhom_don_vi.values[cv]; fold = F.fold_don_vi_s42.values[cv]
vb = pd.read_parquet(ROOT / "cache/w4/hcm/h7_van_ban_che.parquet"); assert (vb.id.values == ids).all()
txt = np.array([unicodedata.normalize("NFC", t).lower() for t in vb.van_ban.values], dtype=object); del vb
tr = np.flatnonzero(fold != 0)
a_i, c_i = next(GroupKFold(5, shuffle=True, random_state=SEED).split(tr, groups=nhom[tr])); A, C = tr[a_i], tr[c_i]
say(f"Tin khớp {len(A):,}, tin chấm {len(C):,}; bộ nhớ đầu {gb():.2f} GB")

v = E7.tfidf(); p = v.get_params()
cvz = CountVectorizer(lowercase=True, token_pattern=p["token_pattern"], ngram_range=p["ngram_range"], dtype=np.int64)
t0 = time.time(); raw = cvz.fit_transform(txt[A]); t1 = time.time()
say(f"(1) tách cụm + đếm mọi n-gram 1–3: {t1 - t0:.0f} giây; {raw.shape[1]:,} cụm, nnz {raw.nnz:,}; bộ nhớ {gb():.2f} GB")
del raw, cvz
t0 = time.time(); X = v.fit_transform(txt[A]); t1 = time.time(); Xc = v.transform(txt[C]); t2 = time.time()
say(f"TfidfVectorizer cấu hình 7e: khớp (tách cụm + lọc + IDF) {t1 - t0:.0f} giây; áp lên tin chấm {t2 - t1:.0f} giây; bộ nhớ {gb():.2f} GB")
t0 = time.time(); m = Ridge(alpha=3.0).fit(X, y[A]); t1 = time.time(); s = m.predict(Xc); t2 = time.time()
say(f"Ridge: khớp {t1 - t0:.0f} giây; dự đoán {t2 - t1:.1f} giây; bộ nhớ đỉnh {pr.memory_info().peak_wset / 2 ** 30:.2f} GB")
z = np.load(ROOT / "cache/w4/hcm_h8/diem_h8_f0.npz"); assert (z["tr"] == tr).all()
say(f"Kiểm: điểm vừa tính khớp điểm h8 đã lưu ở fold trong 0: lệch lớn nhất {np.abs(s - z['s_tr'][c_i]).max():.2e}")
LOG.close()
