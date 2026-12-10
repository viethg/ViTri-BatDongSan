# Kiểm rò rỉ h8 TP. HCM (decision_log điểm 359; các phép ĐO, không tính phép thử). Phần CV TP. HCM, fold_don_vi_s42.
#   a     : (1) cổng che số trên văn bản đã che; (2) quét cụm từ giá trên từ vựng TF-IDF (cấu hình 7e, khớp toàn phần CV); (3) gần trùng và tin mẫu
#           (chấm lại OOF h7, h8 đã lưu). Chạy theo thứ tự; mục nào lộ rò rỉ thì dừng (mã thoát 3), không chạy mục sau.
#   txt   : mốc cho mục 4: h7 + điểm Ridge đủ từ vựng (điểm đã lưu ở cache/w4/hcm_h8/diem_h8_f*.npz), không 15 cột điều chế.
#   bo_gia: (4) bỏ mọi cụm từ giá (la_gia của 7e + lóng mục 1) khỏi từ vựng rồi chạy lại phần văn bản; rò rỉ nếu ΔR² thấp hơn mốc 'txt' quá 0,003.
#   (5) phép giả: python src/w4/w6_h8_phep_thu.py gia (đã có).
# Chạy: python src/w4/w6_h8_kiem.py a|txt|bo_gia → results/w4/h8_kiem_*.csv, log_h8_kiem.txt
import sys, time, re, ast, unicodedata
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, lightgbm as lgb
from pathlib import Path
from sklearn.decomposition import PCA
from sklearn.model_selection import GroupKFold
from eval_lib import bootstrap_r2, metrics, LocationEncoder, git_commit, SEED, ROOT
from features import V6_PARAMS
import w6_7e_lib as E7
from w6_phan_ra import phan_ra

MODE = sys.argv[1]; assert MODE in ("a", "txt", "bo_gia")
COL, K = "fold_don_vi_s42", 32
LOG = open(ROOT / "results/w4/log_h8_kiem.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | {MODE} | điểm 359 | commit {git_commit()} =====")
def lay(path, names):
    """Định nghĩa nguyên văn (hàm / gán) từ một script, không chạy phần còn lại."""
    src = Path(ROOT / path).read_text(encoding="utf-8"); tree = ast.parse(src); ns = {"np": np, "re": re}
    nodes = [n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name in names) or
             (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in names for t in n.targets))]
    assert sorted({getattr(n, "name", None) or n.targets[0].id for n in nodes}) == sorted(names), names
    exec(compile(ast.Module(body=nodes, type_ignores=[]), path, "exec"), ns); return ns

# ---- dữ liệu như w6_h8_phep_thu.py (đoạn dựng b của hcm_mo_hinh.py) ----
src = open(ROOT / "src/w4/hcm_mo_hinh.py", encoding="utf-8").read()
dung = src[src.index("d = pd.read_parquet"):src.index("def loc(tr, te, nhom):")]
dung = dung.replace('say(f"Phần CV', '_ = (f"Phần CV').replace('say(f"h1:', '_ = (f"h1:')
g = {"np": np, "pd": pd, "ROOT": ROOT, "NFC": lambda s: unicodedata.normalize("NFC", str(s)).strip(), "BO": ["co_mat_tien", "co_khu_do_thi"]}
exec("from features import V1, V2, CAT_P1\n" + dung, g)
b, F, y, H2 = g["b"], g["F"], g["y"], g["H2"]
vb = pd.read_parquet(ROOT / "cache/w4/hcm/h7_van_ban_che.parquet"); assert (vb.id.values == b.id.values).all()
goc = vb.van_ban.values; txt = np.array([unicodedata.normalize("NFC", t).lower() for t in goc], dtype=object); del vb
fold = F[COL].values
def oof(tag):
    d = pd.read_parquet(ROOT / f"results/w4/oof_hcm/{tag}__{COL}.parquet"); assert (d.id.values == b.id.values).all() and np.allclose(d.y.values, y); return d.pred.values
P = {"h7": oof("h7")}
CACHE = ROOT / "cache/w4/hcm_h8"; CACHE.mkdir(parents=True, exist_ok=True)

ns7 = lay("src/w4/kiem_7e_trung_thuc.py", ["GIA", "SO_CHU", "la_gia"])        # nguyên văn phép quét của 7e
LONG = ["tỏi", "củ", "k", "vuông", "lít"]                                     # lóng (mục 1)
DVG = {"tỷ", "tỉ", "triệu", "tr", "nghìn", "ngàn", "củ", "tỏi", "lít", "k"}    # đơn vị giá (mục 2)
SO_CHU = ns7["SO_CHU"]
def la_gia2(ng):                                                             # mục 4: la_gia của 7e + lóng mục 1
    return ns7["la_gia"](ng) or bool(set(ng.split(" ")) & set(LONG))

def so_sanh(PP, ten, base="h7", mask=None):
    m = np.ones(len(y), bool) if mask is None else mask
    yy = y[m]; bs = bootstrap_r2(yy, {base: PP[base][m], ten: PP[ten][m]}, b.nhom_don_vi.values[m], base=base).set_index("mô_hình")
    r2 = lambda p: 1 - ((yy - p[m]) ** 2).sum() / ((yy - yy.mean()) ** 2).sum()
    return dict(R2_nen=r2(PP[base]), R2=r2(PP[ten]), dR2=r2(PP[ten]) - r2(PP[base]), dR2_lo=bs.loc[ten, "dR2_lo"], dR2_hi=bs.loc[ten, "dR2_hi"])

if MODE == "a":
    # ---------- 1. cổng che số ----------
    Bd, Ed = r"(?<![\wÀ-ỹ])", r"(?![\wÀ-ỹ²])"
    R = {"(a) còn chữ số": re.compile(r"\d"),
         "(b) đơn vị rõ tỷ/tỉ/triệu/m2/m² (mọi chỗ)": re.compile(Bd + r"(?:tỷ|tỉ|triệu|m2|m²)" + Ed, re.I),
         "(b) 'tr' ngay sau <số>": re.compile(r"<số>\s*tr" + Ed, re.I),
         "(c) lóng tỏi/củ/k/vuông/lít ngay sau <số>": re.compile(r"<số>\s*(?:" + "|".join(LONG) + r")" + Ed, re.I)}
    R_bao = {"(mô tả) 'tr' đứng riêng, không sau <số>": re.compile(r"(?<!<số>)(?<!<số> )" + Bd + r"tr" + Ed, re.I)}
    rows, vd = [], []
    for ten, rg in {**R, **R_bao}.items():
        hit = np.array([bool(rg.search(t)) for t in goc]); rows.append(dict(cong=ten, so_van_ban=int(hit.sum()), ti_le=hit.mean()))
        say(f"  {ten}: {hit.sum():,} văn bản ({hit.mean():.3%})")
        for i in np.flatnonzero(hit)[:20]:
            m = rg.search(goc[i]); vd.append(f"{ten} | {goc[i][max(0, m.start() - 40):m.end() + 40]!r}")
    for ten in ["tỏi", "củ", "k", "vuông", "lít"]:
        c = sum(bool(re.search(r"<số>\s*" + ten + Ed, t, re.I)) for t in goc); rows.append(dict(cong=f"(c) <số> {ten}", so_van_ban=c, ti_le=c / len(goc)))
        say(f"    <số> {ten}: {c:,}")
    pd.DataFrame(rows).to_csv(ROOT / "results/w4/h8_kiem_cong.csv", index=False, encoding="utf-8-sig")
    (CACHE / "cong_vi_du.txt").write_text("\n".join(vd), encoding="utf-8")                    # ví dụ phần CV, chỉ trong cache (không vào git)
    n_ab = sum(r["so_van_ban"] for r in rows[:3]); n_c = rows[3]["so_van_ban"]
    if n_ab > 0 or n_c >= 0.001 * len(goc):
        say(f"DỪNG ở mục 1: chữ số/đơn vị rõ {n_ab:,} văn bản (phải 0); lóng sau <số> {n_c:,} ({n_c / len(goc):.3%}; ngưỡng 0,1%). Ví dụ ở {CACHE / 'cong_vi_du.txt'}")
        LOG.close(); sys.exit(3)
    say(f"Mục 1 sạch: chữ số và đơn vị rõ 0; lóng sau <số> {n_c:,} văn bản ({n_c / len(goc):.3%} < 0,1%).")

    # ---------- 2. quét từ vựng ----------
    t0 = time.time(); from sklearn.linear_model import Ridge
    vec = E7.tfidf(); X = vec.fit_transform(txt); rd = Ridge(alpha=3.0).fit(X, y)
    ng = vec.get_feature_names_out(); so_tin = np.asarray((X > 0).sum(0)).ravel(); cf = rd.coef_; tong = np.abs(cf).sum()
    m_gia = np.array([ns7["la_gia"](t) for t in ng])
    toks = [t.split(" ") for t in ng]
    m_dv = np.array([bool(set(t) & DVG) for t in toks])
    so_tu = {"<số>"} | set(SO_CHU)                                           # SO_CHU của 7e: tập từ số viết bằng chữ
    m_lien = np.array([any(t[i] in so_tu and t[i + 1] in DVG for i in range(len(t) - 1)) for t in toks])   # số (chữ số đã che / số bằng chữ) đứng liền đơn vị giá
    Q = pd.DataFrame({"cum_tu": ng, "so_tin": so_tin, "he_so": cf, "la_gia_7e": m_gia, "co_don_vi_gia": m_dv, "so_lien_don_vi": m_lien})
    Q[Q.la_gia_7e | Q.co_don_vi_gia].sort_values("he_so", key=np.abs, ascending=False).to_csv(ROOT / "results/w4/h8_kiem_quet.csv", index=False, encoding="utf-8-sig")
    ti_dv = np.abs(cf[m_dv]).sum() / tong
    say(f"Từ vựng: {len(ng):,} cụm ({time.time() - t0:.0f} giây). Cụm la_gia của 7e (từ giá, số bằng chữ): {m_gia.sum():,}, {np.abs(cf[m_gia]).sum() / tong:.1%} tổng |hệ số| (Đà Nẵng 4,1%)")
    for w in sorted(DVG):
        k = np.array([w in t for t in toks]); say(f"  '{w}': {k.sum():4d} cụm, |hệ số| lớn nhất {np.abs(cf[k]).max() if k.any() else 0:.3f}")
    say(f"Cụm có đơn vị giá: {m_dv.sum():,} ({ti_dv:.2%} tổng |hệ số|); cụm có số đứng liền đơn vị giá: {m_lien.sum():,}")
    for r in Q[Q.co_don_vi_gia].sort_values("he_so", key=np.abs, ascending=False).head(15).itertuples():
        say(f"    {r.cum_tu:30s} số tin {r.so_tin:7,}  hệ số {r.he_so:+.3f}{'  (SỐ LIỀN ĐƠN VỊ)' if r.so_lien_don_vi else ''}")
    say("20 cụm có |hệ số| lớn nhất toàn từ vựng:")
    for r in Q.sort_values("he_so", key=np.abs, ascending=False).head(20).itertuples():
        say(f"    {r.cum_tu:30s} số tin {r.so_tin:7,}  hệ số {r.he_so:+.3f}")
    del X
    if m_lien.any() or ti_dv >= 0.01:
        say(f"DỪNG ở mục 2: {m_lien.sum()} cụm có số liền đơn vị giá; cụm có đơn vị giá chiếm {ti_dv:.2%} |hệ số| (ngưỡng 1%)."); LOG.close(); sys.exit(3)
    say("Mục 2 sạch: không có cụm số liền đơn vị giá; cụm có đơn vị giá < 1% tổng |hệ số|.")

    # ---------- 3. gần trùng và tin mẫu ----------
    gan_trung = lay("src/w4/cham_tap_khoa.py", ["gan_trung"])["gan_trung"]
    V = np.load(ROOT / "cache/w4/hcm/h7_vec_che.npy"); area = np.exp(b.ln_area.values); unit = b.unit_cv.values
    P["h8"] = oof("h8"); DUP = np.zeros(len(b), bool); MAU = np.zeros(len(b), bool); t0 = time.time()
    for f in range(5):
        tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f)
        assert not np.isin(unit[te], unit[tr]).any()
        DUP[te] = gan_trung(V, area, tr, te)
        mm = {}
        for i in tr:
            if len(goc[i]) >= 50: mm.setdefault(goc[i], set()).add(unit[i])
        MAU[te] = [len(goc[i]) >= 50 and len(mm.get(goc[i], set()) - {unit[i]}) > 0 for i in te]
    say(f"Gần trùng (cos ≥ 0,97, diện tích ±1%): {DUP.sum():,} tin; tin mẫu (văn bản đã che ≥ 50 ký tự trùng nguyên văn tin học đơn vị khác): {MAU.sum():,} tin ({time.time() - t0:.0f} giây)")
    sse_tong = ((y - P["h7"]) ** 2).sum() - ((y - P["h8"]) ** 2).sum(); rows, pr = [], []
    for ten, M in [("toàn bộ", np.ones(len(b), bool)), ("gần trùng: CÓ", DUP), ("gần trùng: KHÔNG", ~DUP), ("tin mẫu: CÓ", MAU), ("tin mẫu: KHÔNG", ~MAU)]:
        r = dict(nhom=ten, n=int(M.sum()), **so_sanh(P, "h8", mask=M))
        r["phan_giam_SSE"] = (((y[M] - P["h7"][M]) ** 2).sum() - ((y[M] - P["h8"][M]) ** 2).sum()) / sse_tong
        Mp, Hp = phan_ra(b[M].reset_index(drop=True), y[M], {"h7": P["h7"][M], "h8": P["h8"][M]}, base="h7")
        h = Hp.iloc[0]; r |= dict(d_giua=h.d_giua, d_giua_lo=h.d_giua_lo, d_giua_hi=h.d_giua_hi, d_trong=h.d_trong, d_trong_lo=h.d_trong_lo, d_trong_hi=h.d_trong_hi)
        rows.append(r)
        say(f"  {ten:18s} n {r['n']:7,} | R² {r['R2_nen']:.4f} → {r['R2']:.4f} | ΔR² {r['dR2']:+.4f} [{r['dR2_lo']:+.4f}; {r['dR2_hi']:+.4f}] | phần giảm SSE {r['phan_giam_SSE']:.1%} | "
            f"Δgiữa {r['d_giua']:+.4f} [{r['d_giua_lo']:+.4f}; {r['d_giua_hi']:+.4f}] | Δtrong {r['d_trong']:+.4f} [{r['d_trong_lo']:+.4f}; {r['d_trong_hi']:+.4f}]")
    T = pd.DataFrame(rows); T.to_csv(ROOT / "results/w4/h8_kiem_hoc_thuoc.csv", index=False, encoding="utf-8-sig"); Ti = T.set_index("nhom"); dung = False
    for ten in ["gần trùng", "tin mẫu"]:
        k, c = Ti.loc[ten + ": KHÔNG"], Ti.loc[ten + ": CÓ"]
        say(f"{ten}: nhóm KHÔNG ΔR² {k.dR2:+.4f} → {'≥ 0,02: loại khả năng học thuộc' if k.dR2 >= 0.02 else '< 0,02: KHÔNG loại được'}; "
            f"nhóm CÓ chiếm {c.phan_giam_SSE:.1%} phần giảm SSE → {'≥ 50%: DỪNG' if c.phan_giam_SSE >= 0.5 else '< 50%'}")
        dung |= (k.dR2 < 0.02) or (c.phan_giam_SSE >= 0.5)
    if dung:
        say("DỪNG ở mục 3."); LOG.close(); sys.exit(3)
    say("Mục 3 sạch. Phần A sạch: được chạy phần B (mục 4, 5).")

else:
    # ---------- 4. mốc 'txt' và bỏ cụm từ giá ----------
    from sklearn.linear_model import Ridge
    from sklearn.preprocessing import normalize
    def loc(tr, te):
        sp = GroupKFold(5, shuffle=True, random_state=SEED).split(np.arange(len(tr)), groups=b["nhom_don_vi"].values[tr])
        parts = [LocationEncoder().fit(b.iloc[tr[a]], y[tr[a]]).transform(b.iloc[tr[c]]) for a, c in sp]
        return pd.concat(parts).loc[b.index[tr]], LocationEncoder().fit(b.iloc[tr], y[tr]).transform(b.iloc[te])
    def kc(a_idx, c_idx):                                                  # như 7e kiem bo_gia: bỏ cột rồi mới chuẩn hóa l2
        vec = TfidfV(); Xa = vec.fit_transform(txt[a_idx]); Xc = vec.transform(txt[c_idx])
        giu = ~np.array([la_gia2(t) for t in vec.get_feature_names_out()])
        return Ridge(alpha=3.0).fit(normalize(Xa[:, giu]), y[a_idx]).predict(normalize(Xc[:, giu]))
    def TfidfV():
        v = E7.tfidf(); v.set_params(norm=None); return v
    E = np.load(ROOT / "cache/w4/hcm/h7_vec_che.npy"); TXT = [f"txt_{i:02d}" for i in range(K)]
    p = np.full(len(b), np.nan); t0 = time.time()
    for f in sorted(np.unique(fold)):
        tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f)
        if MODE == "txt":
            z = np.load(CACHE / f"diem_h8_f{f}.npz"); assert (z["tr"] == tr).all() and (z["te"] == te).all(); s_tr, s_te = z["s_tr"], z["s_te"]
        else:
            fz = CACHE / f"diem_bo_gia_f{f}.npz"
            if fz.exists():
                z = np.load(fz); assert (z["tr"] == tr).all(); s_tr, s_te = z["s_tr"], z["s_te"]
            else:
                s_tr = np.full(len(tr), np.nan)
                for a_i, c_i in GroupKFold(5, shuffle=True, random_state=SEED).split(tr, groups=b.nhom_don_vi.values[tr]):
                    s_tr[c_i] = kc(tr[a_i], tr[c_i])
                s_te = kc(tr, te); np.savez(fz, tr=tr, te=te, s_tr=s_tr, s_te=s_te)
        Ltr, Lte = loc(tr, te)
        pca = PCA(K, random_state=SEED).fit(E[tr])
        Xtr = b.iloc[tr][H2].join(Ltr).join(pd.DataFrame(pca.transform(E[tr]), columns=TXT, index=b.index[tr])).assign(txt_ridge=s_tr)
        Xte = b.iloc[te][H2].join(Lte).join(pd.DataFrame(pca.transform(E[te]), columns=TXT, index=b.index[te])).assign(txt_ridge=s_te)
        p[te] = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr, y[tr]).predict(Xte)
        say(f"  fold {f}: xong ({time.time() - t0:.0f} giây)")
    ten = "h8-txt" if MODE == "txt" else "h8-txt-bỏ-giá"
    pd.DataFrame({"id": b.id, "y": y, "pred": p}).to_parquet(ROOT / f"results/w4/oof_hcm/{'h8_txt' if MODE == 'txt' else 'h8_txt_bo_gia'}__{COL}.parquet")
    P[ten] = p; r = dict(mo_hinh=ten, **so_sanh(P, ten))
    if MODE == "bo_gia":
        moc = pd.read_csv(ROOT / "results/w4/h8_kiem_txt.csv", encoding="utf-8-sig").dR2.iloc[0]
        r["moc_txt"] = moc; r["ket_luan"] = "RÒ RỈ GIÁ: dừng, báo người dùng" if r["dR2"] < moc - 0.003 else f"không thấy rò rỉ giá (thấp hơn mốc {moc:+.4f} không quá 0,003)"
    else:
        r["ket_luan"] = "mốc cho mục 4"
    pd.DataFrame([r]).to_csv(ROOT / f"results/w4/h8_kiem_{MODE}.csv", index=False, encoding="utf-8-sig")
    say(f"{ten} − h7: R² {r['R2_nen']:.4f} → {r['R2']:.4f} | ΔR² {r['dR2']:+.4f} [{r['dR2_lo']:+.4f}; {r['dR2_hi']:+.4f}] → {r['ket_luan']}")
say(f"Kết thúc {time.strftime('%H:%M')}")
LOG.close()
