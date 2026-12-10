# geo_v (docs/giao_viec/20261207_geo_v.md; khai báo trước decision_log.md điểm 484): ảnh vệ tinh 0,6 m ở kịch bản S2
# (phường chưa có tin rao), nhà đất Đà Nẵng, CHỈ PHẦN CV (phân tích sau; tập kiểm tra cuối chỉ dùng cột tap của load_p1 để loại).
# Một phép so: L3a = L3 + 32 cột PCA DINOv3 ảnh 0,6 m (a06_pc00_tb … a06_pc31_tb, data/interim/sat_anh06_p1.parquet, đúng 32 cột của
# phép E1 tuần 3) so với L3 (đặc điểm BĐS + mức giá khu vực trong fold + tọa độ + OSM). Ba cách chia phường: gốc (seed 42) và seed 43, 44
# (cùng fold với results/geo/h1_fold_phuong.csv). Nền = OOF có sẵn (a_oof/a0_L3__S2, h_oof/h1_L3__S2_s43|s44); script chạy lại L3 một lần
# để kiểm đường code (v_L3_kiem), không dùng làm nền trừ khi lệch.
# Chạy: python src/geo/v_anh06_s2.py  → results/geo/v_oof/, v_bang.csv, log_v.txt.  GEO_THU=1: chạy thử (results/geo/v_thu/).
import sys
sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd
import a_lib as A
from a_lib import Du, Log, ghi_csv, danh_gia, KB, L0, THU, ROOT, metrics, git_commit, time
from features import XY, OSM_P1, V6_PARAMS

KQ = A.OUT / "v_thu" if THU else A.OUT
A.OOF = KQ / "v_oof"; A.OOF.mkdir(parents=True, exist_ok=True)
log = Log(KQ / "log_v.txt")
log(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | geo_v ảnh 0,6 m ở S2 | thử={THU} | git {git_commit()} =====")
T0 = time.time()

A06 = [f"a06_pc{i:02d}_tb" for i in range(32)]
COLS_L3 = L0 + XY + OSM_P1
# cách chia: (seed, mã kịch bản, OOF nền có sẵn, n_jobs của lần chạy nền)
CHIA = [(42, "S2", A.OUT / "a_oof/a0_L3__S2.parquet", 6),
        (43, "S2_s43", A.OUT / "h_oof/h1_L3__S2_s43.parquet", 2),
        (44, "S2_s44", A.OUT / "h_oof/h1_L3__S2_s44.parquet", 2)]
for s in (43, 44):
    KB[f"S2_s{s}"] = dict(col=f"fold_phuong_s{s}", scheme="phuong", muc=1.0, ten=f"S2 khu chưa có tin, lần chia phường {s}")

# ---------- dữ liệu + 32 cột ảnh 0,6 m ----------
D = Du(); b = D.b
t = pd.read_parquet(ROOT / "data/interim/sat_anh06_p1.parquet", columns=["scope_row", "id"] + A06).sort_values("scope_row").reset_index(drop=True)
assert (t.scope_row.values == b.scope_row.values).all() and (t.id.values == b.id.values).all()
for c in A06:
    b[c] = t[c].values
thieu_tin = b.loc[D.cv, A06].isna().any(axis=1)
dv = pd.DataFrame({"dv": b.nhom_don_vi.values[D.cv], "thieu": thieu_tin.values}).groupby("dv").thieu.max()
so_phuong = pd.Series(b.phuong.values[D.cv]).nunique()
log(f"Phần CV: {int(D.cv.sum()):,} tin, {len(dv):,} nhóm đơn vị, {so_phuong} phường. 32 cột ảnh 0,6 m: thiếu {thieu_tin.mean():.2%} tin, {dv.mean():.2%} nhóm đơn vị.")
if max(thieu_tin.mean(), dv.mean()) > 0.05:
    log("ĐIỂM DỪNG: tỉ lệ thiếu > 5% → dừng."); sys.exit(2)

# ---------- cách chia phường seed 43, 44: cùng hàm với h_lib.them_fold_phuong; đối chiếu bảng đã ghi (không ghi lại bảng đó) ----------
from p1_lib import greedy_folds
ph = b.phuong.values[D.cv]
FP = pd.read_csv(A.OUT / "h1_fold_phuong.csv", encoding="utf-8-sig")
for s in (43, 44):
    v = np.full(len(b), -1); v[D.cv] = greedy_folds(ph, k=5, seed=s, shuffle=True); b[f"fold_phuong_s{s}"] = v
    moi = pd.DataFrame({"phuong": ph, "fold": v[D.cv]}).drop_duplicates().set_index("phuong").fold
    cu = FP[FP.seed == s].set_index("phuong").fold
    assert len(moi) == len(cu) == so_phuong and (moi.loc[cu.index].values == cu.values).all(), f"fold phường seed {s} không khớp h1_fold_phuong.csv"
    log(f"  fold_phuong_s{s}: khớp h1_fold_phuong.csv ({len(cu)} phường); số tin mỗi fold {pd.Series(v[D.cv]).value_counts().sort_index().to_dict()}")

# ---------- mô hình ----------
P = {}
for seed, kb, f_nen, nj in CHIA:
    A.PARAMS = dict(V6_PARAMS, n_jobs=nj)
    if THU:
        A.PARAMS["n_estimators"] = 30
    nen = pd.read_parquet(f_nen)
    khop = len(nen) == len(D.bcv) and (nen.scope_row.values == D.bcv.scope_row.values).all() and np.abs(nen.y.values - D.yc).max() < 1e-9 and np.isfinite(nen.pred.values).all()
    log(f"\n--- {KB[kb]['ten']} (seed {seed}, n_jobs {nj}) --- OOF nền {f_nen.name}: {len(nen):,} dòng, khớp từng dòng với phần CV: {khop}")
    moi = A.chay(D, kb, "v_L3a", COLS_L3 + A06, True, log=log, ghi_chu=f"geo_v L3a = L3 + 32 PCA DINOv3 ảnh 0,6 m, {KB[kb]['ten']}")
    kiem = A.chay(D, kb, "v_L3_kiem", COLS_L3, True, log=log, ghi_chu=f"geo_v chạy lại L3 để kiểm đường code, {KB[kb]['ten']}")
    mm = np.isfinite(kiem)
    lech = float(np.abs(kiem[mm] - nen.pred.values[mm]).max()) if khop else np.nan
    log(f"  Kiểm đường code: L3 chạy lại so với OOF nền đã lưu: lệch lớn nhất {lech:.2e} (ln giá/m²)")
    dung_lai = (not khop) or (not THU and lech > 1e-6)
    if dung_lai:
        log("  → OOF nền không khớp từng dòng hoặc không tái lập được: DÙNG L3 CHẠY LẠI làm nền cho cách chia này.")
    P[seed] = dict(kb=kb, moi=moi, nen=kiem if dung_lai else nen.pred.values, nen_la="L3 chạy lại (v_oof/v_L3_kiem)" if dung_lai else f"OOF có sẵn {f_nen.parent.name}/{f_nen.name}",
                   lech=lech, so_cot_moi=len(COLS_L3 + A06) + 4, so_cot_nen=len(COLS_L3) + 4)
log(f"\nXong phần mô hình ({time.time() - T0:.0f} giây).")

# ---------- đánh giá: danh_gia (bootstrap 1.000 lần theo phường, so theo cặp) + thước đo tiền (n_lib.boot, cùng ma trận trọng số) ----------
import n_lib as N          # nạp sau phần mô hình (n_lib đặt OMP_NUM_THREADS mặc định)
dt = np.exp(D.bcv.ln_area.values)
rows = []
for seed, kb, _, _ in CHIA:
    q = P[seed]; mm = np.isfinite(q["moi"]) & np.isfinite(q["nen"])
    y, cum = D.yc[mm], D.cum(kb)[mm]; PP = {"L3a": q["moi"][mm], "L3": q["nen"][mm]}
    M, H = danh_gia(y, cum, PP, [("L3a", "L3")]); h = H.iloc[0]; M = M.set_index("mo_hinh")
    Mt, Ht = N.boot(y, dt[mm], cum, PP, [("L3a", "L3")]); ht = Ht[("L3a", "L3")]
    assert abs(ht["dMdAPE"] - h.dMdAPE) < 1e-9 and abs(ht["dMdAPE_lo"] - h.dMdAPE_lo) < 1e-9
    gia = Mt["L3"]["gia_can_md"]
    rows.append(dict(cach_chia=seed, kich_ban=kb, n=int(mm.sum()), so_phuong=int(pd.Series(cum).nunique()), so_cot_nen=q["so_cot_nen"], so_cot_moi=q["so_cot_moi"],
                     so_cot_anh=len(A06), MdAPE_nen=M.loc["L3", "MdAPE"], MdAPE_moi=M.loc["L3a", "MdAPE"],
                     dMdAPE=h.dMdAPE, dMdAPE_lo=h.dMdAPE_lo, dMdAPE_hi=h.dMdAPE_hi, p_MdAPE=h.p_MdAPE,
                     PPE10_nen=M.loc["L3", "PPE10"], PPE10_moi=M.loc["L3a", "PPE10"], dPPE10=h.dPPE10, dPPE10_lo=h.dPPE10_lo, dPPE10_hi=h.dPPE10_hi,
                     R2_nen=M.loc["L3", "R2"], R2_moi=M.loc["L3a", "R2"], dR2=h.dR2, dR2_lo=h.dR2_lo, dR2_hi=h.dR2_hi,
                     tien_nen=Mt["L3"]["tien"], tien_moi=Mt["L3a"]["tien"], dtien=ht["dtien"], dtien_lo=ht["dtien_lo"], dtien_hi=ht["dtien_hi"],
                     gia_can_md=gia, dtien_xap_xi=h.dMdAPE / 100 * gia, dtien_xap_xi_lo=h.dMdAPE_lo / 100 * gia, dtien_xap_xi_hi=h.dMdAPE_hi / 100 * gia,
                     doc_KTC=N.doc_ktc(h.dMdAPE_lo, h.dMdAPE_hi), nen=q["nen_la"], lech_L3_chay_lai=q["lech"]))
    r = rows[-1]
    log(f"  seed {seed} ({kb}): n {r['n']:,}, {r['so_phuong']} phường | MdAPE {r['MdAPE_nen']:.2f}% → {r['MdAPE_moi']:.2f}% | ΔMdAPE {r['dMdAPE']:+.2f} [{r['dMdAPE_lo']:+.2f}; {r['dMdAPE_hi']:+.2f}] điểm % (p {r['p_MdAPE']:.2g})"
        f" | ΔPPE10 {r['dPPE10']:+.2f} [{r['dPPE10_lo']:+.2f}; {r['dPPE10_hi']:+.2f}] | ΔR² {r['dR2']:+.4f} [{r['dR2_lo']:+.4f}; {r['dR2_hi']:+.4f}]"
        f" | Δ tiền (hiệu hai trung vị) {r['dtien']:+.0f} [{r['dtien_lo']:+.0f}; {r['dtien_hi']:+.0f}] triệu/căn; quy đổi ΔMdAPE × {gia:,.0f} = {r['dtien_xap_xi']:+.0f} [{r['dtien_xap_xi_lo']:+.0f}; {r['dtien_xap_xi_hi']:+.0f}] triệu/căn")
R = pd.DataFrame(rows)

# ---------- luật "to" (n4_luat.py; điểm 484): KTC 95% Δ MdAPE ở cách chia gốc không chứa 0 VÀ ở seed 43, 44 KTC không chứa 0, cùng dấu.
# Ô này không thuộc họ Holm nào của thí nghiệm gốc → không có điều kiện Holm. ----------
r0 = R.iloc[0]; ly = []
if r0.dMdAPE_lo <= 0 <= r0.dMdAPE_hi:
    ly.append("KTC chứa 0")
for x in R.iloc[1:].itertuples():
    if x.dMdAPE_lo <= 0 <= x.dMdAPE_hi or np.sign(x.dMdAPE) != np.sign(r0.dMdAPE):
        ly.append(f"không lặp lại ở seed {x.cach_chia} ({x.dMdAPE:+.2f} [{x.dMdAPE_lo:+.2f}; {x.dMdAPE_hi:+.2f}])")
luat_n4 = ("giúp" if r0.dMdAPE < 0 else "làm kém") if not ly else "không qua luật gốc"
nhan = "giảm sai số rõ" if luat_n4 == "giúp" else "không khác 0 hoặc không lặp lại"
# cách đọc lỏng hơn của câu chữ điểm 484 (seed 43, 44 chỉ cần cùng dấu): ghi kèm để thấy nhãn có phụ thuộc cách đọc không
long_ = (not (r0.dMdAPE_lo <= 0 <= r0.dMdAPE_hi)) and r0.dMdAPE < 0 and all(np.sign(x.dMdAPE) == np.sign(r0.dMdAPE) for x in R.iloc[1:].itertuples())
R["nhan_luat"] = nhan; R["doc_luat_n4"] = luat_n4; R["ly_do_luat"] = "; ".join(ly) if ly else ("đạt mọi điều kiện" if luat_n4 == "giúp" else "KTC không chứa 0 và lặp lại ở seed 43, 44 nhưng theo chiều TĂNG sai số")
R["nhan_neu_chi_can_cung_dau"] = "giảm sai số rõ" if long_ else "không khác 0 hoặc không lặp lại"
ghi_csv(R, KQ / "v_bang.csv")
log(f"\nLuật 'to': {luat_n4} → nhãn ô: {nhan}. Lý do: {R.ly_do_luat.iloc[0]}. (Nếu seed 43, 44 chỉ cần cùng dấu: {R.nhan_neu_chi_can_cung_dau.iloc[0]}.)")
log(f"So với ước đoán điểm 484 (Δ MdAPE −0,6 … +0,4, ước điểm −0,1, KTC chứa 0): Δ đo {r0.dMdAPE:+.2f} → {'trong' if -0.6 <= r0.dMdAPE <= 0.4 else 'NGOÀI'} khoảng; "
    f"KTC [{r0.dMdAPE_lo:+.2f}; {r0.dMdAPE_hi:+.2f}] {'chứa' if r0.dMdAPE_lo <= 0 <= r0.dMdAPE_hi else 'KHÔNG chứa'} 0; nửa bề rộng KTC {(r0.dMdAPE_hi - r0.dMdAPE_lo) / 2:.2f} điểm %.")
log(f"Xong geo_v ({time.time() - T0:.0f} giây). Bảng: {KQ / 'v_bang.csv'}")
