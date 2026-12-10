# Phép ĐO kiểm trung thực v8/7e (decision_log điểm 350; không đổi luật giữ). Phần CV nhà đất, fold_don_vi_s42.
#   quet : TF-IDF + Ridge (cấu hình 7e, alpha 3) khớp trên toàn phần CV; liệt kê mọi n-gram chứa từ giá / số viết bằng chữ, kèm số tin và hệ số.
#   bo_gia: chạy lại 7e-txt sau khi bỏ mọi n-gram đó khỏi từ vựng (bỏ cột, rồi mới chuẩn hóa l2), so với v7.
#   gia  : xáo văn bản giữa các tin (default_rng(42).permutation), chạy lại đúng pipeline 7e-txt (PCA văn bản của v7 giữ nguyên), so với v7.
# Chạy: python src/w4/kiem_7e_trung_thuc.py quet|bo_gia|gia → results/w4/7e_kiem_*.csv, log_7e_kiem.txt
import sys, time, re, unicodedata
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import normalize
from eval_lib import iter_folds_p1, bootstrap_p1, metrics, SEED, ROOT
from features import V6, V6_PARAMS
import w4_7_lib as L

MODE = sys.argv[1]; assert MODE in ("quet", "bo_gia", "gia")
LOG = open(ROOT / "results/w4/log_7e_kiem.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | {MODE} (điểm 350) =====")

TOK = r"(?u)<số>|<đv>|\b\w+\b"; A = 3.0
GIA = {"tỷ", "tỉ", "triệu", "tr", "củ", "giá", "nghìn", "ngàn"}
SO_CHU = {"một", "hai", "ba", "bốn", "tư", "năm", "sáu", "bảy", "bẩy", "tám", "chín", "mười", "mươi", "trăm", "rưỡi", "mốt", "lăm"}
def la_gia(ng):
    t = ng.split(" ")
    return bool(set(t) & (GIA | SO_CHU)) or "thương lượng" in ng
def tfidf(norm="l2"):
    return TfidfVectorizer(lowercase=True, token_pattern=TOK, ngram_range=(1, 3), min_df=20, max_df=0.5, max_features=50000,
                           sublinear_tf=True, norm=norm, dtype=np.float32)

D, V = L.nap(); b = D.b; cv = D.cv; y = D.y
vb = pd.read_parquet(ROOT / "cache/w4/2b_van_ban_che.parquet").set_index("scope_row").loc[b.scope_row.values[cv]]
assert (vb.id.values == b.id.values[cv]).all()
txt = np.array([None] * len(b), dtype=object)
txt[cv] = [unicodedata.normalize("NFC", t).lower() for t in vb.van_ban.values]

if MODE == "quet":
    vec = tfidf(); X = vec.fit_transform(txt[cv]); rd = Ridge(alpha=A).fit(X, y[cv])
    ng = vec.get_feature_names_out(); so_tin = np.asarray((X > 0).sum(0)).ravel()
    m = np.array([la_gia(t) for t in ng])
    Q = pd.DataFrame({"cum_tu": ng[m], "so_tin": so_tin[m], "he_so": rd.coef_[m]}).sort_values("he_so", key=np.abs, ascending=False)
    Q.to_csv(ROOT / "results/w4/7e_kiem_quet.csv", index=False, encoding="utf-8-sig")
    say(f"Từ vựng: {len(ng):,} cụm; cụm chứa từ giá / số bằng chữ: {m.sum():,}")
    for w in sorted(GIA | SO_CHU) + ["thương lượng"]:
        k = np.array([(w in t.split(" ")) if w != "thương lượng" else (w in t) for t in ng])
        say(f"  '{w}': {k.sum():4d} cụm, |hệ số| lớn nhất {np.abs(rd.coef_[k]).max() if k.any() else 0:.3f}")
    say(f"Tổng |hệ số| của các cụm này / tổng |hệ số| toàn từ vựng: {np.abs(rd.coef_[m]).sum() / np.abs(rd.coef_).sum():.1%}")
    say("20 cụm có |hệ số| lớn nhất:")
    for r in Q.head(20).itertuples():
        say(f"    {r.cum_tu:30s} số tin {r.so_tin:6,}  hệ số {r.he_so:+.3f}")
    LOG.close(); sys.exit(0)

# ---------- bo_gia / gia: điểm Ridge lồng nhau như 7e, rồi LightGBM v7 + điểm ----------
if MODE == "gia":
    t2 = txt.copy(); idx = np.flatnonzero(cv); t2[idx] = txt[idx][np.random.default_rng(SEED).permutation(len(idx))]; txt = t2
    say("Đã xáo văn bản giữa các tin phần CV (seed 42); PCA văn bản của v7 giữ nguyên.")
def khop_cham(a_idx, c_idx):
    if MODE == "bo_gia":
        vec = tfidf(norm=None); Xa = vec.fit_transform(txt[a_idx]); Xc = vec.transform(txt[c_idx])
        giu = ~np.array([la_gia(t) for t in vec.get_feature_names_out()])
        Xa, Xc = normalize(Xa[:, giu]), normalize(Xc[:, giu])
    else:
        vec = tfidf(); Xa = vec.fit_transform(txt[a_idx]); Xc = vec.transform(txt[c_idx])
    return Ridge(alpha=A).fit(Xa, y[a_idx]).predict(Xc)
folds = list(iter_folds_p1(b, L.COL)); p = np.full(len(b), np.nan); t0 = time.time()
for f, tr, te in folds:
    s_tr = np.full(len(tr), np.nan)
    for a_i, c_i in GroupKFold(5, shuffle=True, random_state=SEED).split(tr, groups=b.nhom_don_vi.values[tr]):
        s_tr[c_i] = khop_cham(tr[a_i], tr[c_i])
    s_te = khop_cham(tr, te)
    Ltr, Lte = D.loc_feats(L.COL, f, tr, te)
    Xtr, Xte = L.khung(D, V, b, V6, tr, te, Ltr, Lte)
    p[te] = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr.assign(txt_ridge=s_tr), y[tr]).predict(Xte.assign(txt_ridge=s_te))
    say(f"fold {f} xong ({time.time() - t0:.0f} giây)")
yc = y[cv]; bcv = b[cv].reset_index(drop=True)
P = {"v7": L.oof_luu(D, "w4_2b_D_txt"), MODE: p[cv]}
bs = bootstrap_p1(yc, P, bcv, "don_vi", base="v7").set_index("mô_hình")
d = metrics(yc, P[MODE])["R2"] - metrics(yc, P["v7"])["R2"]
lo, hi = bs.loc[MODE, "dR2_lo"], bs.loc[MODE, "dR2_hi"]
md = metrics(yc, P[MODE])["MdAPE_pct"] - metrics(yc, P["v7"])["MdAPE_pct"]
if MODE == "bo_gia":
    kl = "RÒ RỈ GIÁ: dừng, báo người dùng" if d < 0.0173 - 0.003 else "không thấy rò rỉ giá (thấp hơn 7e-txt không quá 0,003)"
else:
    kl = "đạt (|ΔR²| ≤ 0,002)" if abs(d) <= 0.002 else "KHÔNG đạt (|ΔR²| > 0,002): báo người dùng"
say(f"{MODE} − v7: ΔR² {d:+.4f} [{lo:+.4f}; {hi:+.4f}] | ΔMdAPE {md:+.2f} điểm → {kl}")
pd.DataFrame([dict(phep=MODE, dR2=d, lo=lo, hi=hi, dMdAPE=md, doc=kl)]).to_csv(ROOT / f"results/w4/7e_kiem_{MODE}.csv", index=False, encoding="utf-8-sig")
LOG.close()
