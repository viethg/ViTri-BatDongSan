# Phép quyết định gộp khai phá vào v8 (decision_log điểm 354). Phần CV nhà đất, V6_PARAMS.
#   chinh: 0) kiểm chuyển code: đoạn nguyên văn; tiêu đề che tính lại = cache khai phá; v7 + T06/T07/T08 qua code mới
#             khớp OOF đủ chuẩn của khai phá ở s42 (≤ 1e-9); v8 qua code mới khớp OOF 7e (≤ 1e-9).
#          1) QĐ v9 = v8 + T06 + T07 + T08 so với v8 (s42; bootstrap theo cặp 1.000 lần theo nhóm đơn vị, seed 42).
#             Giữ khi KTC 95% của ΔR² > 0 VÀ ΔR² ≥ 0,005.
#          2) PT: v8 + T06, v8 + T07, v8 + T08, mỗi phép so với v8. Cả 4 phép: ΔMdAPE, ΔMAE, ΔPPE10/20 [KTC], phân rã giữa/trong.
#   them : CHỈ khi v9 được giữ (đọc results/w4/gop.csv): quét cụm từ giá trên từ vựng tiêu đề (T08); phép giả xáo văn bản
#          cho phần thêm của v9; độ bền s43–s46 (điểm Ridge 7e đã lưu).
# Chạy: python src/w4/w6_gop_phep_thu.py chinh|them → results/w4/gop*.csv, log_gop.txt; OOF results/w2/oof_p1/w6_v9*, w6_v8_T0*.
import sys, time, ast
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd
from eval_lib import iter_folds_p1, bootstrap_p1, metrics, read_oof, git_commit, SEED, ROOT
from features import V6_PARAMS
import w6_gop_lib as G
from w6_phan_ra import phan_ra

MODE = sys.argv[1]; assert MODE in ("chinh", "them")
LOG = open(ROOT / "results/w4/log_gop.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
COMMIT = git_commit()
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | {MODE} | điểm 354 | commit {COMMIT} =====")

TH = ["T06", "T07", "T08"]
assert G.kiem_nguyen_van(); say("Đoạn nguyên văn T06–T08 trong w6_gop_lib.py trùng mã khai phá.")
ctx = G.Ctx(); D = ctx.D; yc = ctx._y[ctx.cv]; bcv = ctx.bcv
DC = G.them_dieu_che(ctx)


def luu(tag, col, pc, note):
    p = np.full(len(ctx.b), np.nan); p[ctx.cv] = pc; D.save_run(tag, col, p, note)


def oof_kp(t, col):
    d = pd.read_parquet(G.KP / f"ket_qua/du/{t}__{col}.parquet")
    assert (d.scope_row.values == bcv.scope_row.values).all(); return d.pred.values


def oof(tag, col):
    d = read_oof(f"results/w2/oof_p1/{tag}__{col}.parquet").set_index("scope_row").loc[bcv.scope_row]
    assert np.allclose(d.y.values, yc) and d.pred.notna().all(); return d.pred.values


cl = pd.factorize(bcv.nhom_don_vi.values)[0]; KC = cl.max() + 1
W = np.random.default_rng(SEED).multinomial(KC, np.ones(KC) / KC, size=1000).astype(float)      # cùng bộ trọng số với bootstrap_p1
def cs(p, w):
    ape = np.abs(np.exp(p - yc) - 1) * 100; o = np.argsort(ape); cw = np.cumsum(w[o])
    return dict(MdAPE=ape[o][np.searchsorted(cw, cw[-1] / 2)], MAE=np.average(np.abs(np.exp(p) - np.exp(yc)), weights=w),
                PPE10=np.average(ape < 10, weights=w) * 100, PPE20=np.average(ape < 20, weights=w) * 100)


def so_sanh(P, base, ten, loai, chi_so=True):
    bs = bootstrap_p1(yc, {base: P[base], ten: P[ten]}, bcv, "don_vi", base=base).set_index("mô_hình")
    d = metrics(yc, P[ten])["R2"] - metrics(yc, P[base])["R2"]
    r = dict(mo_hinh=ten, nen=base, loai=loai, R2_nen=metrics(yc, P[base])["R2"], R2=metrics(yc, P[ten])["R2"], dR2=d,
             dR2_lo=bs.loc[ten, "dR2_lo"], dR2_hi=bs.loc[ten, "dR2_hi"])
    if chi_so:
        one = np.ones(len(yc)); a, b0 = cs(P[ten], one), cs(P[base], one)
        BA = pd.DataFrame([cs(P[ten], w[cl]) for w in W]); BB = pd.DataFrame([cs(P[base], w[cl]) for w in W])
        for m in ["MdAPE", "MAE", "PPE10", "PPE20"]:
            r |= {f"{m}_nen": b0[m], m: a[m], f"d{m}": a[m] - b0[m],
                  f"d{m}_lo": np.percentile(BA[m] - BB[m], 2.5), f"d{m}_hi": np.percentile(BA[m] - BB[m], 97.5)}
    return r


def in_dong(r):
    s = f"{r['mo_hinh']:12s} ({r['loai']}) R² {r['R2_nen']:.4f} → {r['R2']:.4f} | ΔR² {r['dR2']:+.4f} [{r['dR2_lo']:+.4f}; {r['dR2_hi']:+.4f}]"
    if "dMdAPE" in r:
        s += "".join(f" | Δ{m} {r[f'd{m}']:+.2f} [{r[f'd{m}_lo']:+.2f}; {r[f'd{m}_hi']:+.2f}]" for m in ["MdAPE", "MAE", "PPE10", "PPE20"])
    return s + f" → {r['ket_luan']}"


C42 = "fold_don_vi_s42"
if MODE == "chinh":
    # ---------- 0. kiểm chuyển code ----------
    td = G.tieu_de_che(ctx)                                    # tính lại ở cache/w4/gop (kèm assert hàm che tái tạo văn bản đã che)
    kp = pd.read_parquet(G.KP / "cache/tieu_de_che.parquet")
    assert (kp.scope_row.values == ctx.b.scope_row.values[ctx.pos_cv]).all() and (kp.tieu_de.values == td[ctx.pos_cv]).all()
    say(f"Tiêu đề che tính lại trùng cache khai phá ({len(kp):,} tin).")
    memo = {}; kiem = []; P = {}
    for t in TH:
        t0 = time.time(); p = G.chay_mo_hinh(ctx, C42, them=[t], memo=memo); lech = np.abs(p - oof_kp(t, C42)).max()
        kiem.append(dict(phep=f"v7 + {t} so với OOF khai phá", lech_max=lech)); say(f"Kiểm v7 + {t}: lệch lớn nhất {lech:.2e} ({time.time() - t0:.0f} giây)")
        assert lech <= 1e-9, f"v7 + {t} không khớp khai phá — dừng"
    S42 = G.nap_diem(ctx.b, C42)
    t0 = time.time(); P["v8"] = G.chay_mo_hinh(ctx, C42, S=S42, dc_cols=DC); lech = np.abs(P["v8"] - oof("w6_7e", C42)).max()
    kiem.append(dict(phep="v8 so với OOF 7e", lech_max=lech)); say(f"Kiểm v8: lệch lớn nhất so với OOF 7e {lech:.2e} ({time.time() - t0:.0f} giây)")
    assert lech <= 1e-9, "v8 không khớp 7e — dừng"
    pd.DataFrame(kiem).to_csv(ROOT / "results/w4/gop_kiem.csv", index=False, encoding="utf-8-sig")

    # ---------- 1–2. QĐ v9 và 3 PT ----------
    for ten, them in [("v9", TH), ("v8+T06", ["T06"]), ("v8+T07", ["T07"]), ("v8+T08", ["T08"])]:
        t0 = time.time(); P[ten] = G.chay_mo_hinh(ctx, C42, S=S42, dc_cols=DC, them=them, memo=memo)
        luu("w6_" + ten.replace("+", "_"), C42, P[ten], f"W6 gộp khai phá (điểm 354): {ten} = v8 + {' + '.join(them)}, V6_PARAMS")
        say(f"{ten}: R² {metrics(yc, P[ten])['R2']:.4f} ({time.time() - t0:.0f} giây)")
    rows = []
    for ten in ["v9", "v8+T06", "v8+T07", "v8+T08"]:
        r = so_sanh(P, "v8", ten, "QĐ" if ten == "v9" else "PT")
        if ten == "v9":
            r["ket_luan"] = "GIỮ → v9" if (r["dR2_lo"] > 0 and r["dR2"] >= 0.005) else "KHÔNG GIỮ → v8 là mô hình cuối"
        else:
            r["ket_luan"] = "có đóng góp" if r["dR2_lo"] > 0 else ("làm kém" if r["dR2_hi"] < 0 else "không phân biệt được với 0")
        rows.append(r)
    T = pd.DataFrame(rows); T.to_csv(ROOT / "results/w4/gop.csv", index=False, encoding="utf-8-sig")
    say("\n=== So với v8 (KTC 95%, bootstrap theo cặp 1.000 lần theo nhóm đơn vị, seed 42) ===")
    for r in rows: say(in_dong(r))
    s_pt = sum(r["dR2"] for r in rows[1:])
    say(f"Tổng ΔR² ba PT riêng lẻ {s_pt:+.4f}; v9 {rows[0]['dR2']:+.4f} (ước đoán ghi trước +0,002 đến +0,005).")
    M, H = phan_ra(bcv, yc, {k: P[k] for k in ["v8", "v9", "v8+T06", "v8+T07", "v8+T08"]}, base="v8")
    M.to_csv(ROOT / "results/w4/gop_phan_ra.csv", index=False, encoding="utf-8-sig"); H.to_csv(ROOT / "results/w4/gop_phan_ra_hieu.csv", index=False, encoding="utf-8-sig")
    say("Phân rã giữa/trong đơn vị (G*):")
    for x in M.itertuples():
        say(f"  {x.mo_hinh:8s} giữa {x.giua:.4f} [{x.giua_lo:.4f}; {x.giua_hi:.4f}] | trong {x.trong:.4f} [{x.trong_lo:.4f}; {x.trong_hi:.4f}] | phần giữa {x.phan_giua_pct:.1f}%")
    for x in H.itertuples():
        say(f"  {x.so_sanh}: Δgiữa {x.d_giua:+.4f} [{x.d_giua_lo:+.4f}; {x.d_giua_hi:+.4f}] | Δtrong {x.d_trong:+.4f} [{x.d_trong_lo:+.4f}; {x.d_trong_hi:+.4f}]")

else:
    T = pd.read_csv(ROOT / "results/w4/gop.csv", encoding="utf-8-sig")
    assert T.loc[T.mo_hinh == "v9", "ket_luan"].iloc[0].startswith("GIỮ"), "v9 không được giữ: không chạy phần 'them'"
    P = {"v8": oof("w6_7e", C42), "v9": oof("w6_v9", C42)}

    # ---------- 4a. quét cụm từ giá trên từ vựng tiêu đề (cấu hình T08, như phép quét của 7e) ----------
    src = (ROOT / "src/w4/kiem_7e_trung_thuc.py").read_text(encoding="utf-8"); tree = ast.parse(src); ns = {}
    for n in tree.body:                                         # GIA, SO_CHU, la_gia nguyên văn từ phép kiểm 7e
        if (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in ("GIA", "SO_CHU") for t in n.targets)) or (isinstance(n, ast.FunctionDef) and n.name == "la_gia"):
            exec(compile(ast.Module(body=[n], type_ignores=[]), "kiem_7e", "exec"), ns)
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import Ridge
    td = G.tieu_de_che(ctx)
    vec = TfidfVectorizer(token_pattern=G.TOKEN, lowercase=True, ngram_range=(1, 3), min_df=10, max_df=0.5, max_features=30000, sublinear_tf=True, dtype=np.float32)
    X = vec.fit_transform(td[ctx.pos_cv]); rd = Ridge(alpha=3.0).fit(X, yc)
    ng = vec.get_feature_names_out(); so_tin = np.asarray((X > 0).sum(0)).ravel()
    m = np.array([ns["la_gia"](t) for t in ng]); DV = {"tỷ", "tỉ", "triệu", "tr", "củ", "nghìn", "ngàn"}
    mdv = np.array([bool(set(t.split(" ")) & DV) for t in ng])
    Q = pd.DataFrame({"cum_tu": ng[m], "so_tin": so_tin[m], "he_so": rd.coef_[m], "co_don_vi_gia": mdv[m]}).sort_values("he_so", key=np.abs, ascending=False)
    Q.to_csv(ROOT / "results/w4/gop_quet_tieu_de.csv", index=False, encoding="utf-8-sig")
    ti_dv = np.abs(rd.coef_[mdv]).sum() / np.abs(rd.coef_).sum()
    say(f"Từ vựng tiêu đề: {len(ng):,} cụm; cụm chứa từ giá / số bằng chữ: {m.sum():,} ({np.abs(rd.coef_[m]).sum() / np.abs(rd.coef_).sum():.1%} tổng |hệ số|)")
    say(f"Cụm chứa đơn vị giá (tỷ, tỉ, triệu, tr, củ, nghìn, ngàn): {mdv.sum():,}, {ti_dv:.2%} tổng |hệ số| → "
        + ("NGHI RÒ RỈ (≥ 1%): báo người dùng, v9 chưa là mô hình cuối" if ti_dv >= 0.01 else "dưới 1%: không thấy rò rỉ giá"))
    for w in sorted(DV):
        k = np.array([w in t.split(" ") for t in ng]); say(f"  '{w}': {k.sum():4d} cụm, |hệ số| lớn nhất {np.abs(rd.coef_[k]).max() if k.any() else 0:.3f}")
    say("20 cụm có |hệ số| lớn nhất trong nhóm từ giá / số bằng chữ:")
    for r in Q.head(20).itertuples(): say(f"    {r.cum_tu:30s} số tin {r.so_tin:6,}  hệ số {r.he_so:+.3f}")

    # ---------- 4b. phép giả: xáo văn bản và tiêu đề (cùng một hoán vị) chỉ cho phần thêm T06–T08 ----------
    t0 = time.time(); pi = np.random.default_rng(SEED).permutation(len(ctx.pos_cv))
    ctx.van_ban[ctx.pos_cv] = ctx.van_ban[ctx.pos_cv][pi]
    td2 = td.copy(); td2[ctx.pos_cv] = td[ctx.pos_cv][pi]; ctx._cache["tieu_de"] = td2
    for k in [k for k in ctx._cache if isinstance(k, tuple) and k[0] == "tfidf"]: del ctx._cache[k]
    P["v9-giả"] = G.chay_mo_hinh(ctx, C42, S=G.nap_diem(ctx.b, C42), dc_cols=DC, them=TH, memo={})
    luu("w6_v9_gia", C42, P["v9-giả"], "W6 gộp (điểm 354): phép giả, xáo văn bản + tiêu đề cho T06–T08 (seed 42); phần v8 giữ nguyên")
    r = so_sanh(P, "v8", "v9-giả", "giả", chi_so=False)
    r["ket_luan"] = "đạt (|ΔR²| ≤ 0,002)" if abs(r["dR2"]) <= 0.002 else "KHÔNG đạt (|ΔR²| > 0,002): báo người dùng"
    pd.DataFrame([r]).to_csv(ROOT / "results/w4/gop_gia.csv", index=False, encoding="utf-8-sig"); say(in_dong(r) + f" ({time.time() - t0:.0f} giây)")
    ctx = G.Ctx(); DC = G.them_dieu_che(ctx)                    # nạp lại văn bản gốc

    # ---------- 4c. độ bền s43–s46 ----------
    ben = []
    for s in [43, 44, 45, 46]:
        col = f"fold_don_vi_s{s}"; t0 = time.time(); S = G.nap_diem(ctx.b, col); memo = {}
        Q = {"v8": G.chay_mo_hinh(ctx, col, S=S, dc_cols=DC), "v9": G.chay_mo_hinh(ctx, col, S=S, dc_cols=DC, them=TH, memo=memo)}
        luu("w6_v8", col, Q["v8"], "W6 gộp (điểm 354): v8 (= 7e), độ bền"); luu("w6_v9", col, Q["v9"], "W6 gộp (điểm 354): v9, độ bền")
        r = dict(lan_chia=col, **so_sanh(Q, "v8", "v9", "độ bền", chi_so=False)); r["ket_luan"] = ""; ben.append(r)
        pd.DataFrame(ben).to_csv(ROOT / "results/w4/gop_ben.csv", index=False, encoding="utf-8-sig")
        say(f"{col}: " + in_dong(r) + f" ({time.time() - t0:.0f} giây)")
    B = pd.DataFrame(ben)
    say(f"Độ bền: ΔR² trung bình {B.dR2.mean():+.4f} (nhỏ nhất {B.dR2.min():+.4f}); KTC > 0 ở {(B.dR2_lo > 0).sum()}/4; ≥ 0,005 ở {(B.dR2 >= 0.005).sum()}/4; "
        + ("ΔR² ≤ 0 ở ≥ 2/4: báo người dùng trước khi coi v9 là mô hình cuối" if (B.dR2 <= 0).sum() >= 2 else "không có cảnh báo"))
say(f"Kết thúc {time.strftime('%H:%M')}")
LOG.close()
