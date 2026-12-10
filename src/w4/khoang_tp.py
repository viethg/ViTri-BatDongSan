# Đo (decision_log điểm 404): khoảng dự đoán 90% và 80% cho h8s (TP. HCM) và hn_7e (Hà Nội). Không học lại, không đổi mô hình; hằng số chỉ từ PHẦN CV.
# Cách tính: r = y − dự đoán ngoài fold s42 trên phần CV; q_dưới, q_trên = g2_b1_lib.phan_vi(r, α) (hiệu chỉnh mẫu hữu hạn, như T0/U0); khoảng = dự đoán + [q_dưới; q_trên].
# KHÁC Đà Nẵng: T0/U0 của Đà Nẵng lấy phần dư trong tập học bằng GroupKFold(4) riêng (học lại trên 3/4 tập học); ở đây dùng thẳng phần dư OOF s42.
# Báo (a) CV cùng mẫu (≈ danh nghĩa theo cách dựng); (b) CV chéo fold (hằng số từ 4 fold s42, áp vào fold còn lại); (c) tập khóa (dự đoán đã lưu + hằng số toàn phần CV).
# KTC 95%: bootstrap 1.000 lần theo nhóm đơn vị, seed 42. Ghi hằng số vào poc/data_hcm|data_hn/khoang.json và cập nhật md5 trong MANIFEST_POC.csv.
# Chạy: python src/w4/khoang_tp.py → results/w4/tap_khoa/khoang_tp.csv, log_khoang_tp.txt
import sys, json, hashlib, time
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w2")
import numpy as np, pandas as pd
from eval_lib import ROOT
import g2_b1_lib as G

OUT = ROOT / "results/w4/tap_khoa"; LOG = open(OUT / "log_khoang_tp.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | khoảng 90/80% cho h8s, hn_7e (điểm 404) =====")
CFG = [("hcm", "TP. HCM", "h8s", "results/w4/oof_hcm/h8s__fold_don_vi_s42.parquet", "data/processed/df_scope_hcm.parquet", "results/w4/hcm_folds.parquet",
        "results/w4/hcm_groups.parquet", "du_doan_h8s"),
       ("hn", "Hà Nội", "hn_7e", "results/w4/hn/oof/hn_7e__fold_don_vi_s42.parquet", "data/processed/df_scope_hn.parquet", "results/w4/hn/hn_folds.parquet",
        "results/w4/hn/hn_groups.parquet", "du_doan_hn_7e")]
K = pd.read_csv(OUT / "chi_so_ktc.csv", encoding="utf-8-sig"); K["nhom"] = K.nhom.fillna("")
rows = []
for tp, ten, mo, f_oof, f_sc, f_fo, f_gr, cot in CFG:
    d = pd.read_parquet(ROOT / f_sc, columns=["id", "y"]); F = pd.read_parquet(ROOT / f_fo, columns=["id", "tap", "fold_don_vi_s42"])
    Gr = pd.read_parquet(ROOT / f_gr, columns=["id", "nhom_don_vi"])
    assert (F.id.values == d.id.values).all() and (Gr.id.values == d.id.values).all()
    d = d.assign(tap=F.tap.values, fold=F.fold_don_vi_s42.values, nhom=Gr.nhom_don_vi.values).set_index("id")
    o = pd.read_parquet(ROOT / f_oof); cv = d.loc[o.id.values]; assert (cv.tap == "cv").all() and np.allclose(o.y.values, cv.y.values)
    assert len(o) == int((d.tap == "cv").sum())
    r = o.y.values - o.pred.values; fo = cv.fold.values
    D = pd.read_parquet(ROOT / f"cache/w4/tap_khoa/{tp}_du_doan.parquet"); kh = d.loc[D.id.values]; assert (kh.tap == "khoa").all() and len(D) == int((d.tap == "khoa").sum())
    yk, pk = kh.y.values, D[cot].values
    r2k = 1 - ((yk - pk) ** 2).sum() / ((yk - yk.mean()) ** 2).sum(); r2s = K[(K.tap == ten) & (K.mo_hinh == mo) & (K.nhom == "")].R2.iloc[0]
    say(f"{ten} ({mo}): phần CV {len(o):,} tin; tập khóa {len(D):,} tin; R² tập khóa từ dự đoán đã lưu {r2k:.4f} (bảng chấm {r2s:.4f})"); assert abs(r2k - r2s) < 1e-6
    KH = {}
    for muc in (90, 80):
        a = 1 - muc / 100; qd, qt = G.phan_vi(r, a); KH[f"{mo}_OOF_{muc}"] = [float(qd), float(qt)]
        # (b) chéo fold
        Lb, Ub, Wb, qs = np.empty(len(r)), np.empty(len(r)), np.empty(len(r)), []
        for f in sorted(np.unique(fo)):
            m = fo == f; qdf, qtf = G.phan_vi(r[~m], a); qs.append(f"{qdf:+.4f}/{qtf:+.4f}")
            Lb[m] = o.pred.values[m] + qdf; Ub[m] = o.pred.values[m] + qtf; Wb[m] = G.do_rong_pct(qdf, qtf, 1.0)
        for cach, yy, L, U, wd, nhom, qtxt in [
            ("CV cùng mẫu", o.y.values, o.pred.values + qd, o.pred.values + qt, np.full(len(r), G.do_rong_pct(qd, qt, 1.0)), cv.nhom.values, f"{qd:+.4f}/{qt:+.4f}"),
            ("CV chéo fold", o.y.values, Lb, Ub, Wb, cv.nhom.values, ";".join(qs)),
            ("tập khóa", yk, pk + qd, pk + qt, np.full(len(yk), G.do_rong_pct(qd, qt, 1.0)), kh.nhom.values, f"{qd:+.4f}/{qt:+.4f}")]:
            c = G.chi_so(yy, L, U, a); g, W = G.ma_tran_bs(nhom)
            phu = G.bs_tb(((L <= yy) & (yy <= U)).astype(float), g, W); wk = G.bs_tb(G.winkler(L, U, yy, a), g, W); rong = float(np.median(wd))
            rows.append(dict(tp=ten, mo_hinh=mo, muc=muc, cach=cach, n=len(yy), phu=c["phu"], phu_lo=np.percentile(phu, 2.5), phu_hi=np.percentile(phu, 97.5),
                             hut_duoi=c["hut_duoi"], hut_tren=c["hut_tren"], do_rong_tv_pct=rong, winkler=c["winkler"],
                             winkler_lo=np.percentile(wk, 2.5), winkler_hi=np.percentile(wk, 97.5), q=qtxt))
            say(f"  {mo} {muc}% {cach:13s}: n {len(yy):,} | độ phủ {100 * c['phu']:.1f}% [{100 * np.percentile(phu, 2.5):.1f}; {100 * np.percentile(phu, 97.5):.1f}] | "
                f"hụt dưới {100 * c['hut_duoi']:.1f}%, hụt trên {100 * c['hut_tren']:.1f}% | độ rộng trung vị {rong:.1f}% giá | Winkler {c['winkler']:.4f} | q {qtxt}")
    # PoC: hằng số + độ phủ đo được (để app ghi đúng)
    R = pd.DataFrame(rows); R = R[R.mo_hinh == mo]
    for muc in (90, 80):
        for cach, k in [("CV chéo fold", "phu_cv_cheo"), ("tập khóa", "phu_khoa")]:
            KH[f"{k}_{muc}"] = float(R[(R.muc == muc) & (R.cach == cach)].phu.iloc[0])
    KH["cach_tinh"] = "phân vị phần dư ngoài fold s42 trên phần CV (decision_log điểm 404)"
    Dp = ROOT / f"poc/data_{tp}"; (Dp / "khoang.json").write_text(json.dumps(KH, ensure_ascii=False, indent=1), encoding="utf-8")
    man = pd.read_csv(Dp / "MANIFEST_POC.csv", encoding="utf-8-sig"); i = man.index[man.file == "khoang.json"]; assert len(i) == 1
    man.loc[i, "md5"] = hashlib.md5((Dp / "khoang.json").read_bytes()).hexdigest(); man.loc[i, "nguon"] = "src/w4/khoang_tp.py (điểm 404): phân vị phần dư OOF s42, phần CV"
    man.to_csv(Dp / "MANIFEST_POC.csv", index=False, encoding="utf-8-sig"); say(f"  đã ghi poc/data_{tp}/khoang.json và cập nhật MANIFEST_POC.csv: {KH}")
pd.DataFrame(rows).to_csv(OUT / "khoang_tp.csv", index=False, encoding="utf-8-sig")
say(f"Xong {time.strftime('%H:%M')}")
LOG.close()
