# Thế hệ 2, B1, bước 1: sai số trong của tập học (31 lần học v6). Đặc tả: docs/w2/specs/B1_khoang_du_doan.md mục 4, bước 1.
#   1. Kiểm tái lập: hoc_va_doan(T_0, K_0, "don_vi") phải khớp OOF đã lưu của v6 cho fold 0 (lệch lớn nhất < 1e-6; > 1e-3 thì dừng).
#   2. r_nhom (10 lần học): mỗi cặp fold {k, j}, học trên 3 fold còn lại (scheme "don_vi"), đoán fold j (cho fold ngoài k) và fold k (cho fold ngoài j).
#   3. r_thuong (20 lần học): mỗi fold ngoài k, chia T_k thành 4 fold bằng GroupKFold(4, shuffle=True, random_state=42) theo nhom_tai_san,
#      học trên 3 fold, đoán fold còn lại (scheme "ngau_nhien").
# Chỉ PHẦN CV (43.187 tin); mọi chỉ số học/đoán là vị trí dòng trong bảng đã lọc.
# Chạy từ thư mục dự án:
#   python src/w2/g2_b1_sai_so_trong.py --tai_lap   chỉ chạy phép kiểm tái lập (1 lần học), nhật ký results/w2/log_g2_b1_tai_lap.txt
#   python src/w2/g2_b1_sai_so_trong.py             chạy đủ 31 lần học, nhật ký results/w2/log_g2_b1_sai_so_trong.txt
# Đầu ra (chạy đủ): results/w2/oof_g2/b1_sai_so_trong.parquet (+ .json md5 đầu vào và mã commit)
import sys, time, itertools
sys.path.insert(0, "src/lib")
from pathlib import Path
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.model_selection import GroupKFold
from eval_lib import load_p1, read_oof, location_features_p1, save_oof, SEED
from features import V6, V6_PARAMS, CAT_P1
from g2_b1_lib import Log, vn, so

CHI_TAI_LAP = "--tai_lap" in sys.argv
COL = "fold_don_vi_s42"
say = Log("results/w2/log_g2_b1_tai_lap.txt" if CHI_TAI_LAP else "results/w2/log_g2_b1_sai_so_trong.txt")
T0 = time.time()

# ---------- dữ liệu: chỉ phần CV ----------
b_all = load_p1(with_osm=True, with_sat=False)
b = b_all[b_all.tap == "cv"].reset_index(drop=True)
assert len(b) == 43187
del b_all
for c in CAT_P1:
    b[c] = b[c].astype("category")
y = b.y.values
fold = b[COL].values
CV = (b.tap == "cv").values
say(f"Phần CV: {so(len(b))} tin; fold {COL}: " + ", ".join(f"{f}: {so(int((fold == f).sum()))}" for f in range(5)))


def hoc_va_doan(tr, te, scheme):
    """Như Data.run_gbm (src/lib/p1_model_lib.py) cho một fold: mức giá khu vực trong fold + features.V6, LightGBM V6_PARAMS."""
    assert CV[tr].all() and CV[te].all(), "chỉ số ngoài phần CV"
    t = time.time()
    Ltr, Lte = location_features_p1(b.iloc[tr], b.iloc[te], y[tr], scheme)
    Xtr, Xte = b.iloc[tr][V6].join(Ltr), b.iloc[te][V6].join(Lte)
    m = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr, y[tr])
    p = m.predict(Xte)
    return p, time.time() - t


def khong_chung(tr, te, col):
    return not set(b[col].values[tr]) & set(b[col].values[te])


# ---------- 1. kiểm tái lập ----------
luu = read_oof(f"results/w2/oof_p1/v6__{COL}.parquet").set_index("scope_row").loc[b.scope_row]
assert np.allclose(luu.y.values, y)
yhat_ngoai = luu.pred.values                                         # giá đoán của tin kiểm tra K_k (bước 1.4): OOF đã lưu, không học lại
tr0, te0 = np.flatnonzero(fold != 0), np.flatnonzero(fold == 0)
p0, sec = hoc_va_doan(tr0, te0, "don_vi")
lech = np.abs(p0 - yhat_ngoai[te0])
say(f"\n1. Kiểm tái lập (fold 0, {so(len(tr0))} tin học, {so(len(te0))} tin kiểm tra, {vn(sec, 1)} giây): "
    f"lệch tuyệt đối lớn nhất {lech.max():.3e}; trung bình {lech.mean():.3e}; số tin lệch > 1e-6: {so(int((lech > 1e-6).sum()))}")
if lech.max() > 1e-3:
    say("DỪNG: lệch trên 1e-3 (tiêu chí dừng sớm, đặc tả B1 mục 6).")
    sys.exit(2)
say("   " + ("Đạt (< 1e-6)." if lech.max() < 1e-6 else "Lệch trong (1e-6; 1e-3]: báo mức lệch, không dừng."))
if CHI_TAI_LAP:
    say(f"\nXong (chỉ kiểm tái lập) trong {vn(time.time() - T0, 1)} giây.")
    sys.exit(0)

# ---------- 2. r_nhom: 10 lần học ----------
say("\n2. r_nhom: mỗi cặp fold {k, j}, học trên 3 fold còn lại (mức giá khu vực theo kiểu đơn vị chưa thấy)")
dong = []                                                            # (fold_ngoai, vị trí dòng, fold_trong_nhom, yhat_nhom)
for k, j in itertools.combinations(range(5), 2):
    tr = np.flatnonzero(~np.isin(fold, [k, j]))
    te = np.flatnonzero(np.isin(fold, [k, j]))
    assert khong_chung(tr, te, "nhom_don_vi"), "nhóm đơn vị có mặt ở cả tập học và tập dự đoán"
    p, sec = hoc_va_doan(tr, te, "don_vi")
    for ngoai, trong in [(k, j), (j, k)]:                             # tin của fold j phục vụ fold ngoài k, và ngược lại
        m = fold[te] == trong
        dong.append(pd.DataFrame({"fold_ngoai": ngoai, "pos": te[m], "fold_trong_nhom": trong, "yhat_nhom": p[m]}))
    say(f"   cặp {{{k}, {j}}}: học {so(len(tr))} tin, đoán {so(len(te))} tin, {vn(sec, 1)} giây")
NH = pd.concat(dong, ignore_index=True)

# ---------- 3. r_thuong: 20 lần học ----------
say("\n3. r_thuong: trong mỗi T_k, GroupKFold(4, shuffle=True, random_state=42) theo nhóm tài sản (mức giá khu vực theo kiểu ngẫu nhiên)")
dong = []
for k in range(5):
    Tk = np.flatnonzero(fold != k)
    sp = GroupKFold(4, shuffle=True, random_state=SEED).split(Tk, groups=b.nhom_tai_san.values[Tk])
    for i, (a, c) in enumerate(sp):
        tr, te = Tk[a], Tk[c]
        assert khong_chung(tr, te, "nhom_tai_san"), "nhóm tài sản có mặt ở cả tập học và tập dự đoán"
        p, sec = hoc_va_doan(tr, te, "ngau_nhien")
        dong.append(pd.DataFrame({"fold_ngoai": k, "pos": te, "fold_trong_thuong": i, "yhat_thuong": p}))
        say(f"   fold ngoài {k}, fold trong {i}: học {so(len(tr))} tin, đoán {so(len(te))} tin, {vn(sec, 1)} giây")
TH = pd.concat(dong, ignore_index=True)

# ---------- ghép, kiểm, lưu ----------
for D in (NH, TH):
    assert not D.duplicated(["fold_ngoai", "pos"]).any(), "một (fold ngoài, tin học) có hơn một sai số"
S = NH.merge(TH, on=["fold_ngoai", "pos"], how="outer", validate="1:1")
for k in range(5):
    Tk = set(np.flatnonzero(fold != k))
    got = S.pos[S.fold_ngoai == k]
    assert set(got) == Tk and len(got) == len(Tk), f"fold ngoài {k}: thiếu hoặc thừa tin học"
    assert (fold[got.values] != k).all()
assert S[["yhat_nhom", "yhat_thuong", "fold_trong_nhom", "fold_trong_thuong"]].notna().all().all()
assert (S.fold_trong_nhom.values != S.fold_ngoai.values).all() and (fold[S.pos.values] == S.fold_trong_nhom.values).all()
S["r_nhom"] = y[S.pos.values] - S.yhat_nhom
S["r_thuong"] = y[S.pos.values] - S.yhat_thuong
say(f"\nĐủ: {so(len(S))} dòng (fold ngoài × tin học); mỗi dòng đúng một r_nhom và một r_thuong.")

say("\nĐộ lệch chuẩn sai số theo fold ngoài (kỳ vọng: r_thuong hẹp hơn r_nhom; r_nhom hơi rộng hơn sai số ngoài):")
r_ngoai = y - yhat_ngoai
for k in range(5):
    m = S.fold_ngoai == k
    say(f"   fold ngoài {k}: r_nhom {vn(S.r_nhom[m].std())} | r_thuong {vn(S.r_thuong[m].std())} (n {so(int(m.sum()))} tin học) | "
        f"sai số ngoài {vn(r_ngoai[fold == k].std())} (n {so(int((fold == k).sum()))} tin kiểm tra)")
say(f"   gộp: r_nhom {vn(S.r_nhom.std())} | r_thuong {vn(S.r_thuong.std())} | sai số ngoài {vn(r_ngoai.std())}")

out = pd.DataFrame({"fold_ngoai": S.fold_ngoai.astype("int8").values, "scope_row": b.scope_row.values[S.pos.values],
                    "fold_trong_nhom": S.fold_trong_nhom.astype("int8").values, "fold_trong_thuong": S.fold_trong_thuong.astype("int8").values,
                    "yhat_nhom": S.yhat_nhom.astype("float32").values, "r_nhom": S.r_nhom.astype("float32").values,
                    "yhat_thuong": S.yhat_thuong.astype("float32").values, "r_thuong": S.r_thuong.astype("float32").values})
out = out.sort_values(["fold_ngoai", "scope_row"]).reset_index(drop=True)
Path("results/w2/oof_g2").mkdir(exist_ok=True)
save_oof(out, "results/w2/oof_g2/b1_sai_so_trong.parquet")
say(f"Lưu results/w2/oof_g2/b1_sai_so_trong.parquet ({so(len(out))} dòng).")
say(f"\nXong trong {vn((time.time() - T0) / 60, 1)} phút.")
