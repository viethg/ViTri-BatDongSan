# Thư viện geo_h (docs/giao_viec/20261206_geo_h.md; nhật ký docs/geo/NHAT_KY_geo_h.md).
# Dùng lại a_lib (chỉ ĐỌC, không sửa): đổi các thư mục ghi sang results/geo/h_oof, h_diem (không ghi đè file a_*),
# n_jobs 2 (ba tab cùng chạy), chờ RAM trống ≥ 1,5 GB trước bước nặng; thêm kịch bản lần chia 43, 44.
import sys, os, time
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd
import a_lib as A
from a_lib import (Du, Log, ghi_parquet, ghi_json, ghi_csv, danh_gia, doc_ktc, holm, h_txt_pca, h_ridge, h_cot, _tfidf,
                   KB, NHOM_KB, L0, THU, SEED, ROOT, metrics, git_commit)
from features import V6, XY, OSM_P1, SAT_P1, V6_PARAMS

OUT = ROOT / "results/geo"
BASE = OUT / "h_thu" if THU else OUT
A.OOF = BASE / "h_oof"; A.DIEM = BASE / "h_diem"; A.KQ = BASE
KQ = BASE; OOF = A.OOF; DIEM = A.DIEM
for _d in (KQ, OOF, DIEM):
    _d.mkdir(parents=True, exist_ok=True)
A.PARAMS = dict(V6_PARAMS, n_jobs=2)
if THU:
    A.PARAMS["n_estimators"] = 30
PARAMS = A.PARAMS

# kịch bản thêm: lần chia đơn vị seed 43, 44 (fold_don_vi_s43/44 có sẵn trong folds_p1); lần chia phường seed 43, 44 (tạo ở them_fold_phuong)
for s in (43, 44):
    KB[f"S1_s{s}"] = dict(col=f"fold_don_vi_s{s}", scheme="don_vi", muc=1.0, ten=f"S1 có lịch sử giá, lần chia {s}")
    KB[f"S3_10_s{s}"] = dict(col=f"fold_don_vi_s{s}", scheme="don_vi", muc=0.10, ten=f"S3 độ thưa 10%, lần chia {s}")
    KB[f"S3_02_s{s}"] = dict(col=f"fold_don_vi_s{s}", scheme="don_vi", muc=0.02, ten=f"S3 độ thưa 2%, lần chia {s}")
    KB[f"S2_s{s}"] = dict(col=f"fold_phuong_s{s}", scheme="phuong", muc=1.0, ten=f"S2 khu chưa có tin, lần chia phường {s}")


def them_fold_phuong(D, seeds=(43, 44), log=print):
    """Lần chia phường khác: p1_lib.greedy_folds(phuong, k=5, seed=s, shuffle=True) — CÙNG hàm đã tạo fold_don_vi_s43..s46
    (xáo thứ tự phường theo seed, rồi lần lượt đưa mỗi phường vào fold đang có ít tin nhất), chỉ trên phần CV.
    fold_phuong gốc (seed 42) tạo bằng cùng hàm với shuffle=False (phường lớn trước). Ghi bảng phường → fold ra h1_fold_phuong.csv."""
    from p1_lib import greedy_folds
    cv = D.cv; ph = D.b.phuong.values[cv]; rows = []
    for s in seeds:
        c = f"fold_phuong_s{s}"
        if c in D.b.columns:
            continue
        v = np.full(len(D.b), -1); v[cv] = greedy_folds(ph, k=5, seed=s, shuffle=True); D.b[c] = v
        t = pd.DataFrame({"phuong": ph, "fold": v[cv]}).drop_duplicates()
        assert t.groupby("phuong").fold.nunique().max() == 1
        so = pd.Series(v[cv]).value_counts().sort_index()
        log(f"  {c}: {t.phuong.nunique()} phường; số tin mỗi fold {so.to_dict()}; số phường mỗi fold {t.fold.value_counts().sort_index().to_dict()}")
        rows.append(t.assign(seed=s))
        # so với fold_phuong gốc: tỉ lệ cặp phường cùng fold ở cả hai lần chia (đo mức khác nhau của lần chia)
        g0 = pd.DataFrame({"phuong": ph, "f0": D.b.fold_phuong.values[cv]}).drop_duplicates().merge(t, on="phuong")
        cung = (g0.f0.values[:, None] == g0.f0.values[None, :]); cung1 = (g0.fold.values[:, None] == g0.fold.values[None, :])
        iu = np.triu_indices(len(g0), 1)
        log(f"    cặp phường cùng fold ở lần chia gốc mà vẫn cùng fold ở {c}: {cung1[iu][cung[iu]].mean():.0%}")
    if rows:
        f = KQ / "h1_fold_phuong.csv"
        cu = pd.read_csv(f, encoding="utf-8-sig") if f.exists() else pd.DataFrame()
        ghi_csv(pd.concat([cu, *rows]).drop_duplicates(["phuong", "seed"]), f)


def cho_ram(log=print, nguong_gb=1.5, cho_giay=300):
    """Trước bước nặng: RAM trống < 1,5 GB thì chờ 5 phút rồi thử lại (giao việc geo_h)."""
    import psutil
    n = 0
    while psutil.virtual_memory().available / 1e9 < nguong_gb:
        if n % 6 == 0:
            log(f"  RAM trống {psutil.virtual_memory().available / 1e9:.2f} GB < {nguong_gb} GB → chờ {cho_giay // 60} phút")
        n += 1; time.sleep(cho_giay)
    return n


def chay(D, kb, ten, cols, loc=True, them=(), log=print, ghi_chu=""):
    """a_lib.chay (ghi vào results/geo/h_oof/) có chờ RAM trước khi khớp."""
    if not (OOF / f"{ten}__{kb}.parquet").exists():
        cho_ram(log)
    return A.chay(D, kb, ten, cols, loc, them=them, log=log, ghi_chu=ghi_chu)


def diem_ridge(D, kb, bien_the, nhan, log=print, xao=False):
    cho_ram(log)
    return A.diem_ridge(D, kb, bien_the, nhan, log=log, xao=xao)


def diem_ridge_7e(D, kb, seed):
    """Điểm Ridge v8 đã lưu cho lần chia đơn vị seed (cache/w4/7e_diem_ridge__fold_don_vi_s<seed>.parquet), như a_lib.diem_ridge_s1_cu."""
    d = pd.read_parquet(ROOT / f"cache/w4/7e_diem_ridge__fold_don_vi_s{seed}.parquet"); out = {}
    for f, tr, te in D.folds(kb):
        h = d[(d.fold == f) & (d.vai_tro == "hoc")]; k = d[(d.fold == f) & (d.vai_tro == "kiem_tra")]
        assert (h.scope_row.values == D.b.scope_row.values[tr]).all() and (k.scope_row.values == D.b.scope_row.values[te]).all()
        out[f] = (h.diem.values, k.diem.values)
    return out


def diem_ridge_long(D, kb, bt_fold, nhan, log=print, xao=False):
    """Như a_lib.diem_ridge nhưng tập cụm của mỗi biến thể RIÊNG theo fold ngoài: bt_fold(f) → {tên: None | ("chi", set) | ("bo", set)}.
    (Tập cụm chọn trên phần học của fold ngoài → điểm tin kiểm tra không dùng giá tin kiểm tra.)
    Lưu results/geo/h_diem/<kb>__<nhan>__f<f>.parquet. Trả {tên: {f: (s_tr, s_te)}}."""
    from sklearn.model_selection import GroupKFold
    txt, y = D.txt(), D.y; g = D.b[NHOM_KB[KB[kb]["scheme"]]].values
    out = {}
    for f, tr, te in D.folds(kb):
        bt = bt_fold(f)
        for k in bt:
            out.setdefault(k, {})
        p = DIEM / f"{kb}__{nhan}__f{f}.parquet"
        if p.exists():
            d = pd.read_parquet(p)
            if set(bt) <= set(d.columns):
                h, k_ = d[d.vai_tro == "hoc"], d[d.vai_tro == "kiem_tra"]
                assert (h.scope_row.values == D.b.scope_row.values[tr]).all() and (k_.scope_row.values == D.b.scope_row.values[te]).all()
                for k in bt:
                    out[k][f] = (h[k].values, k_[k].values)
                continue
        cho_ram(log); t0 = time.time()
        t_use = txt
        if xao:
            t_use = txt.copy(); rng = np.random.default_rng(SEED); t_use[tr] = txt[tr][rng.permutation(len(tr))]
        s_tr = {k: np.full(len(tr), np.nan) for k in bt}
        for a_i, c_i in GroupKFold(5, shuffle=True, random_state=SEED).split(tr, groups=g[tr]):
            r = A._khop_cham(t_use, y, tr[a_i], tr[c_i], bt)
            for k in bt:
                s_tr[k][c_i] = r[k]
        s_te = A._khop_cham(t_use, y, tr, te, bt)
        d = pd.concat([pd.DataFrame({"scope_row": D.b.scope_row.values[tr], "vai_tro": "hoc", **{k: s_tr[k] for k in bt}}),
                       pd.DataFrame({"scope_row": D.b.scope_row.values[te], "vai_tro": "kiem_tra", **{k: s_te[k] for k in bt}})])
        assert np.isfinite(d[list(bt)].values).all()
        ghi_parquet(d, p, {"kb": kb, "nhan": nhan, "fold": int(f), "bien_the": list(bt), "so_cum": {k: (None if v is None else len(v[1])) for k, v in bt.items()},
                           "alpha": 3.0, "xao": xao, "chon_cum": "lồng trong fold ngoài", "git": git_commit()})
        for k in bt:
            out[k][f] = (s_tr[k], s_te[k])
        log(f"  Ridge {kb} {nhan} fold {f}: {len(bt)} biến thể, {time.time() - t0:.0f} giây")
    return out


def bootstrap_r2_mang(yc, cum, P: dict, B=1000, seed=SEED):
    """Mảng R² bootstrap (B) cho từng dự đoán, rút multinomial theo cụm như a_lib.danh_gia (cùng W khi cùng cum, seed)."""
    cl = pd.factorize(cum)[0]; Kc = cl.max() + 1
    W = np.random.default_rng(seed).multinomial(Kc, np.ones(Kc) / Kc, size=B).astype(float)
    n = np.bincount(cl, minlength=Kc).astype(float); sy = np.bincount(cl, yc, Kc); syy = np.bincount(cl, yc * yc, Kc)
    N, SY, SYY = W @ n, W @ sy, W @ syy; sst = SYY - SY ** 2 / N
    return {k: 1 - (W @ np.bincount(cl, (yc - np.asarray(p)) ** 2, Kc)) / sst for k, p in P.items()}
