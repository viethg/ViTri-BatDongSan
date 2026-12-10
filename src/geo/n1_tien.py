# geo_n N1: thước đo điểm (MdAPE, PPE10, sai số tiền trung vị, giá cả căn trung vị) cho MỌI OOF đã lưu của các bộ; đối chiếu MdAPE với
# a0_thuoc_do.csv, g2_bang.csv, d1_thua_ba_tp.csv (lệch ≤ 0,05 điểm % — lệch thì dừng). Không học mô hình.
# Chạy: python src/geo/n1_tien.py → results/geo/n1_tien_tat_ca.csv, n1_doi_chieu.csv, n_log.txt
import sys, re, glob
sys.path.insert(0, "src/geo")
from n_lib import *

log = Log(KQ / "n_log.txt")
log(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | n1_tien =====")
BO = {}
for ma in ["dn", "hcm", "hn", "kg"]:
    t0 = time.time(); BO[ma] = NAP[ma]()
    b = BO[ma]
    log(f"Nạp {b.ten}: {len(b.df)} tin phần CV; diện tích: {b.nguon_dt}; giá cả căn trung vị {np.median(b.df.gia_can):.0f} triệu đồng "
        f"(diện tích trung vị {np.median(b.df.dien_tich):.0f} m²) ({time.time() - t0:.0f} giây)")

PCT = {"002": 2.0, "005": 5.0, "010": 10.0, "025": 25.0, "050": 50.0, "100": 100.0}


def kb_tu_muc(m):
    return "S1" if m == 100.0 else "S3"


# ---------- liệt kê OOF: (bộ, tình huống, mức %, seed chia, bậc, họ, file) ----------
DS = []
def them(bo, kb, muc, seed, bac, ho, f):
    DS.append(dict(bo=bo, tinh_huong=kb, muc_pct=muc, fold_seed=seed, bac=bac, ho=ho, file=f.replace("\\", "/")))

for f in sorted(glob.glob("results/geo/a_oof/*.parquet")):
    t = Path(f).stem; m = re.match(r"(.+)__(S1|S2|S3_10|S3_02)$", t); bac, kb = m.groups()
    them("dn", kb.split("_")[0], {"S3_10": 10.0, "S3_02": 2.0}.get(kb, 100.0), 42, bac, "geo_a (V6_PARAMS)", f)
for f in sorted(glob.glob("results/geo/j_oof/j1_*.parquet")):
    t = Path(f).stem; m = re.match(r"j1_(J\d)__(S1|S2|S3_10|S3_02)$", t); bac, kb = m.groups()
    them("dn", kb.split("_")[0], {"S3_10": 10.0, "S3_02": 2.0}.get(kb, 100.0), 42, bac, "geo_j (V6_PARAMS)", f)
for f in sorted(glob.glob("results/geo/e_oof/*.parquet")):
    t = Path(f).stem; m = re.match(r"(.+)__(S1|S2|S3_10|S3_02|V8)(?:_s(\d+))?$", t); bac, kb, s = m.groups()
    them("dn", {"V8": "S1"}.get(kb, kb.split("_")[0]), {"S3_10": 10.0, "S3_02": 2.0}.get(kb, 100.0), int(s or 42), bac, "geo_e (PARAMS_V4; v8: V6)", f)
for f in sorted(glob.glob("results/geo/f_oof/*__*.parquet")):
    t = Path(f).stem; m = re.match(r"(dn|hcm|hn)_(.+)__(S1|S2)(?:_s(\d+))?$", t); tp, bac, kb, s = m.groups()
    them(tp, kb, 100.0, int(s or 42), bac, "geo_f", f)
for f in sorted(glob.glob("results/geo/g_oof/*_p*.parquet")):
    t = Path(f).stem; m = re.match(r"(hcm|hn)_(S1|S2)_(\w\d)_p(\d{3})(?:_s(\d+))?$", t); tp, kb, bac, p, s = m.groups()
    muc = PCT[p]; them(tp, "S2" if kb == "S2" else kb_tu_muc(muc), muc, int(s or 42), bac, "geo_g", f)
for f in sorted(glob.glob("results/geo/d_oof/*_p*.parquet")):
    t = Path(f).stem; m = re.match(r"(hcm|hn|kg)_(\w\d)_p(\d{3})(?:_s(\d+))?$", t); tp, bac, p, s = m.groups()
    muc = PCT[p]; them(tp, kb_tu_muc(muc), muc, int(s or 42), bac, "geo_d", f)
for f in sorted(glob.glob("results/geo/i_oof/*_T*.parquet")):
    t = Path(f).stem; tp, bac = t.split("_")
    them(tp, "thanh_pho_moi", 100.0, 42, bac, "geo_i (dự đoán thô, chưa hiệu chỉnh)", f)
for f in sorted(glob.glob("results/w4/thua/oof/w6_thua_*__fold_don_vi_s42.parquet")):
    t = Path(f).stem; m = re.match(r"w6_thua_(\w\d)_p(\d{3})__", t); bac, p = m.groups()
    them("dn", "S3", PCT[p], 42, bac, "tuần 4 độ thưa (PARAMS_V4)", f)
W2 = {"w4_2a_L0": "L0", "w4_2a_K1": "K1", "w4_2a_K2": "K2", "w4_2a_K3": "K3", "w4_2a_K4": "K4", "v4": "v4", "v5": "v5 (=K5)",
      "w3_t9_v4_a06": "v4 + ảnh 0,6 m (DINOv3)", "w3_t1_v4_pca": "v4 + ảnh 10 m (ResNet)", "w3_t2_v4_dv3": "v4 + ảnh 10 m (DINOv3)", "w6_7e": "v8"}
for tag, bac in W2.items():
    for col, kb in [("fold_don_vi_s42", "S1"), ("fold_phuong", "S2")]:
        f = f"results/w2/oof_p1/{tag}__{col}.parquet"
        if Path(f).exists():
            them("dn", kb, 100.0, 42, bac, "tuần 2–4 (oof_p1)", f)

log(f"Số file OOF liệt kê: {len(DS)}")
rows = []
for i, r in enumerate(DS):
    b = BO[r["bo"]]
    try:
        p = b.doc(r["file"], cho_phep_thieu=True)
    except Exception as e:
        log(f"  BỎ {r['file']}: {e}"); rows.append({**r, "loi": str(e)}); continue
    rows.append({**r, **diem(b.df.y.values, p, b.df.dien_tich.values)})
T = pd.DataFrame(rows)
ghi_csv(T, KQ / "n1_tien_tat_ca.csv")
log(f"Đã đo {T.MdAPE.notna().sum()} / {len(T)} OOF; số dòng thiếu dự đoán (n < số tin): {(T.n < T.bo.map(lambda m: len(BO[m].df))).sum()}")

# ---------- đối chiếu ----------
dc = []
a0 = pd.read_csv(KQ / "a0_thuoc_do.csv")
for x in a0.itertuples():
    q = T[T.file == f"results/geo/a_oof/a0_{x.mo_hinh}__{x.kich_ban}.parquet"]
    dc.append(dict(bang="a0_thuoc_do.csv", o=f"{x.kich_ban} {x.mo_hinh}", MdAPE_bang=x.MdAPE, MdAPE_tinh=q.MdAPE.iloc[0], PPE10_bang=x.PPE10, PPE10_tinh=q.PPE10.iloc[0]))
g2 = pd.read_csv(KQ / "g2_bang.csv"); g2 = g2[g2.tap == "tat_ca"]
for x in g2.itertuples():
    for bac in ["L0", "K1", "K2", "K3", "K5"]:
        kbf = "S2" if x.kich_ban == "S2" else "S1"
        f = f"results/geo/g_oof/{x.ma}_{kbf}_{bac}_p{int(x.muc_pct):03d}.parquet"
        q = T[T.file == f]
        dc.append(dict(bang="g2_bang.csv", o=f"{x.ma} {x.kich_ban} {x.muc_pct:g}% {bac}", MdAPE_bang=getattr(x, f"MdAPE_{bac}"),
                       MdAPE_tinh=q.MdAPE.iloc[0] if len(q) else np.nan))
d1 = pd.read_csv(KQ / "d1_thua_ba_tp.csv")
for x in d1.itertuples():
    for bac in ["L0", "K1", "K3", "K5"]:
        v = getattr(x, f"MdAPE_{bac}")
        if not np.isfinite(v):
            continue
        if x.ma == "dn":
            f = (f"results/w2/oof_p1/{'v5' if bac == 'K5' else 'w4_2a_' + bac}__fold_don_vi_s42.parquet" if x.muc_pct == 100
                 else f"results/w4/thua/oof/w6_thua_{bac}_p{int(x.muc_pct):03d}__fold_don_vi_s42.parquet")
        else:
            f = f"results/geo/d_oof/{x.ma}_{bac}_p{int(x.muc_pct):03d}.parquet"
        q = T[T.file == f]
        dc.append(dict(bang="d1_thua_ba_tp.csv", o=f"{x.ma} {x.muc_pct:g}% {bac}", MdAPE_bang=v, MdAPE_tinh=q.MdAPE.iloc[0] if len(q) else np.nan))
DC = pd.DataFrame(dc); DC["lech"] = (DC.MdAPE_tinh - DC.MdAPE_bang).abs()
ghi_csv(DC, KQ / "n1_doi_chieu.csv")
for bg, g in DC.groupby("bang", sort=False):
    log(f"Đối chiếu {bg}: {len(g)} ô, thiếu file {g.MdAPE_tinh.isna().sum()}, lệch MdAPE lớn nhất {g.lech.max():.2e} điểm %"
        + (f", PPE10 lệch lớn nhất {(g.PPE10_tinh - g.PPE10_bang).abs().max():.2e}" if "PPE10_bang" in g and g.PPE10_bang.notna().any() else ""))
xau = DC[(DC.lech > 0.05) | DC.MdAPE_tinh.isna()]
if len(xau):
    log("LỆCH > 0,05 điểm % hoặc thiếu file → DỪNG:"); log(xau.to_string()); sys.exit(1)
log("Đối chiếu đạt (mọi ô lệch ≤ 0,05 điểm %).")
