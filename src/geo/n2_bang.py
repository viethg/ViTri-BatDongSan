# geo_n N2: bảng chính cho slide (results/geo/n_bang_slide.csv), phần (a)–(e). Không học mô hình; KTC bootstrap 1.000 lần theo nhóm
# của tình huống (S1/S3: nhóm đơn vị; S2: phường), seed 42, so theo cặp (cùng ma trận trọng số trong một bộ × tình huống).
# Chạy sau n1_tien.py: python src/geo/n2_bang.py
import sys
sys.path.insert(0, "src/geo")
from n_lib import *

log = Log(KQ / "n_log.txt")
log(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | n2_bang =====")
T1 = pd.read_csv(KQ / "n1_tien_tat_ca.csv")
BO = {}
def bo(ma):
    if ma not in BO:
        BO[ma] = NAP[ma]()
    return BO[ma]

ROWS = []
def dong(**k):
    ROWS.append(k)

MUC_KB = {"S1": 100.0, "S3_10": 10.0, "S3_02": 2.0, "S2": 100.0}
TEN_KB = {"S1": "đủ lịch sử giá", "S3_10": "còn 10% lịch sử", "S3_02": "còn 2% lịch sử", "S2": "khu mới (phường chưa có tin)"}


def chay_boot(ma, kb, mo_hinh: dict, cap: list):
    """mo_hinh: {tên: file OOF}. Trả (M, H) của boot."""
    b = bo(ma); t0 = time.time()
    P = {k: b.doc(f) for k, f in mo_hinh.items()}
    M, H = boot(b.df.y.values, b.df.dien_tich.values, b.cum("S2" if kb == "S2" else "S1"), P, cap)
    log(f"  bootstrap {ma} {kb}: {len(P)} mô hình, {len(cap)} hiệu ({time.time() - t0:.0f} giây)")
    return M, H


# =====================================================================================================
# (a) Đà Nẵng, thang A0: L0, L1, L3, L5 × 4 tình huống
# =====================================================================================================
log("\n(a) Đà Nẵng, thang A0")
TEN_L = {"L0": "chỉ đặc điểm BĐS", "L1": "+ mức giá khu vực", "L3": "+ tọa độ + OSM", "L5": "+ nội dung mô tả (= v8)"}
CAP_A = [("L1", "L0"), ("L3", "L1"), ("L5", "L3"), ("L3", "L0")]
a0 = pd.read_csv(KQ / "a0_thuoc_do.csv")
for kb in ["S1", "S3_10", "S3_02", "S2"]:
    F = {l: f"results/geo/a_oof/a0_{l}__{kb}.parquet" for l in TEN_L}
    M, H = chay_boot("dn", kb, F, CAP_A)
    for l in TEN_L:
        r = a0[(a0.kich_ban == kb) & (a0.mo_hinh == l)].iloc[0]
        lk = max(abs(M[l]["MdAPE_lo"] - r.MdAPE_lo), abs(M[l]["MdAPE_hi"] - r.MdAPE_hi))
        if lk > 0.05:
            log(f"  CẢNH BÁO: KTC MdAPE {kb} {l} lệch a0_thuoc_do {lk:.3f}")
        dong(phan="a", bo="dn", tinh_huong=kb, ten_tinh_huong=TEN_KB[kb], muc_pct=MUC_KB[kb], chi_tieu=l, mo_ta=TEN_L[l], **M[l],
             trang_thai="đo", nguon=F[l], ghi_chu="V6_PARAMS (geo_a)")
    for (a, c), h in H.items():
        dong(phan="a", bo="dn", tinh_huong=kb, ten_tinh_huong=TEN_KB[kb], muc_pct=MUC_KB[kb], chi_tieu=f"{a} − {c}",
             mo_ta=f"{TEN_L[a]} so với {TEN_L[c]}", **h, doc_MdAPE=doc_ktc(h["dMdAPE_lo"], h["dMdAPE_hi"]),
             trang_thai="đo", nguon=f"{F[a]} ; {F[c]}", ghi_chu="hiệu tiền = hiệu hai trung vị")

# =====================================================================================================
# (b) Bốn bộ, đường cong độ thưa: MdAPE K1, K5, Δ (K5 − K1) từ bảng có sẵn; tiền tính từ OOF
# =====================================================================================================
log("\n(b) Bốn bộ, đường cong độ thưa")
d1 = pd.read_csv(KQ / "d1_thua_ba_tp.csv"); g2 = pd.read_csv(KQ / "g2_bang.csv"); g2 = g2[g2.tap == "tat_ca"]
DINH_NGHIA_K5 = {"dn": "K5 = v5 (mức giá khu vực + tọa độ + OSM + ảnh), PARAMS_V4", "kg": "K5 = L0 + mức giá phường + tọa độ + OSM (+ vi mô hẻm)",
                 "hcm": "K5 = K1 + tọa độ đơn vị + OSM (+ co_gan_bien)", "hn": "K5 = K1 + tọa độ đơn vị + OSM (+ co_gan_bien)"}


def f_b(ma, bac, muc, kb="S1"):
    p3 = f"{int(muc):03d}"
    if ma == "dn":
        if kb == "S2":
            return f"results/w2/oof_p1/w4_2a_{bac}__fold_phuong.parquet"
        return (f"results/w2/oof_p1/{'v5' if bac == 'K5' else 'w4_2a_' + bac}__fold_don_vi_s42.parquet" if muc == 100
                else f"results/w4/thua/oof/w6_thua_{bac}_p{p3}__fold_don_vi_s42.parquet")
    if ma == "kg":
        return f"results/geo/d_oof/kg_{bac}_p{p3}.parquet"
    return f"results/geo/g_oof/{ma}_{kb}_{bac}_p{p3}.parquet"


for ma in ["dn", "kg", "hcm", "hn"]:
    for muc in [100.0, 25.0, 10.0, 2.0]:
        if ma in ("dn", "kg"):
            r = d1[(d1.ma == ma) & (d1.muc_pct == muc)].iloc[0]; bang = "results/geo/d1_thua_ba_tp.csv"
            mk1, mk5, dd, lo, hi = r.MdAPE_K1, r.MdAPE_K5, r.dMdAPE_K5_K1, r.dMdAPE_lo, r.dMdAPE_hi
        else:
            r = g2[(g2.ma == ma) & (g2.muc_pct == muc) & (g2.kich_ban != "S2")].iloc[0]; bang = "results/geo/g2_bang.csv (tap = tat_ca)"
            mk1, mk5, dd, lo, hi = r.MdAPE_K1, r.MdAPE_K5, r.dMdAPE_K5_K1, r.dMdAPE_K5_K1_lo, r.dMdAPE_K5_K1_hi
        F = {"K1": f_b(ma, "K1", muc), "K5": f_b(ma, "K5", muc)}
        M, H = chay_boot(ma, "S1", F, [("K5", "K1")])
        h = H[("K5", "K1")]
        if abs(h["dMdAPE"] - dd) > 0.05:
            log(f"  LỆCH Δ MdAPE {ma} {muc}: tính {h['dMdAPE']:.3f} so với bảng {dd:.3f} → DỪNG"); sys.exit(1)
        log(f"  {ma} {muc:g}%: KTC Δ MdAPE bảng [{lo:.2f}; {hi:.2f}], bootstrap n2 [{h['dMdAPE_lo']:.2f}; {h['dMdAPE_hi']:.2f}]")
        dong(phan="b", bo=ma, tinh_huong="S1" if muc == 100 else "S3", muc_pct=muc, chi_tieu="K5 − K1", mo_ta=DINH_NGHIA_K5[ma],
             MdAPE_K1=mk1, MdAPE_K5=mk5, dMdAPE=dd, dMdAPE_lo=lo, dMdAPE_hi=hi,
             tien_K1=M["K1"]["tien"], tien_K5=M["K5"]["tien"], dtien=h["dtien"], dtien_lo=h["dtien_lo"], dtien_hi=h["dtien_hi"],
             PPE10_K1=M["K1"]["PPE10"], PPE10_K5=M["K5"]["PPE10"], dPPE10=h["dPPE10"], dPPE10_lo=h["dPPE10_lo"], dPPE10_hi=h["dPPE10_hi"],
             gia_can_md=M["K1"]["gia_can_md"], doc_MdAPE=doc_ktc(lo, hi), trang_thai="đo",
             nguon=f"MdAPE, Δ MdAPE và KTC: {bang}; tiền, PPE10: {F['K1']} ; {F['K5']}", ghi_chu="hiệu tiền = hiệu hai trung vị")
    # K3 − K1 ở S2
    if ma in ("hcm", "hn"):
        r = g2[(g2.ma == ma) & (g2.kich_ban == "S2")].iloc[0]
        dd, lo, hi, nguon_md = r.dMdAPE_K3_K1, r.dMdAPE_K3_K1_lo, r.dMdAPE_K3_K1_hi, "results/geo/g2_bang.csv (S2, tap = tat_ca)"
        F = {"K1": f_b(ma, "K1", 100, "S2"), "K3": f_b(ma, "K3", 100, "S2")}
    elif ma == "dn":
        F = {"K1": f_b("dn", "K1", 100, "S2"), "K3": f_b("dn", "K3", 100, "S2")}; dd = None
        nguon_md = "tính từ OOF tuần 4 (w4_2a, PARAMS_V4, fold_phuong); không có trong d1/g2"
    else:
        dong(phan="b", bo="kg", tinh_huong="S2", muc_pct=100.0, chi_tieu="K3 − K1", mo_ta="OSM (không mức giá) so với mức giá khu vực", trang_thai="chưa đo",
             nguon="đã tìm: results/geo/d_oof/kg_* (chỉ chia theo đơn vị), results/geo/d1_thua_ba_tp.csv, results/geo/c_oof/, results/geo/g2_bang.csv (chỉ hcm, hn)")
        continue
    M, H = chay_boot(ma, "S2", F, [("K3", "K1")]); h = H[("K3", "K1")]
    if dd is None:
        dd, lo, hi = h["dMdAPE"], h["dMdAPE_lo"], h["dMdAPE_hi"]
    elif abs(h["dMdAPE"] - dd) > 0.05:
        log(f"  LỆCH Δ MdAPE K3 − K1 S2 {ma}: {h['dMdAPE']:.3f} so với {dd:.3f} → DỪNG"); sys.exit(1)
    dong(phan="b", bo=ma, tinh_huong="S2", muc_pct=100.0, chi_tieu="K3 − K1", mo_ta="OSM (không mức giá) so với mức giá khu vực",
         MdAPE_K1=M["K1"]["MdAPE"], MdAPE_K3=M["K3"]["MdAPE"], dMdAPE=dd, dMdAPE_lo=lo, dMdAPE_hi=hi,
         tien_K1=M["K1"]["tien"], tien_K3=M["K3"]["tien"], dtien=h["dtien"], dtien_lo=h["dtien_lo"], dtien_hi=h["dtien_hi"],
         dPPE10=h["dPPE10"], dPPE10_lo=h["dPPE10_lo"], dPPE10_hi=h["dPPE10_hi"], gia_can_md=M["K1"]["gia_can_md"],
         doc_MdAPE=doc_ktc(lo, hi), trang_thai="đo", nguon=f"Δ MdAPE: {nguon_md}; tiền: {F['K1']} ; {F['K3']}", ghi_chu="hiệu tiền = hiệu hai trung vị")

# =====================================================================================================
# (c) Nguồn × tình huống (Đà Nẵng; thêm TP. HCM, Hà Nội cho nguồn có đo)
# =====================================================================================================
log("\n(c) Nguồn × tình huống")
A = "results/geo/a_oof/"; E = "results/geo/e_oof/"; W2 = "results/w2/oof_p1/"; FO = "results/geo/f_oof/"; G = "results/geo/g_oof/"
FD = {"S1": "fold_don_vi_s42", "S2": "fold_phuong"}
# (nguồn, cách, tình huống, file nền, file mới, nền mô tả, ghi chú)
# cách: i = đứng riêng so với L0; i_L1 = đứng riêng so với L1 (khi không có bản so với L0); ii = thêm vào khi đã có tọa độ + OSM
C = []
for kb in ["S1", "S2"]:
    C += [
        ("dn", "tọa độ", "i", kb, f"{E}L0__{kb}.parquet", f"{E}K2__{kb}.parquet", "L0", "geo_e/tuần 4 (PARAMS_V4): K2 = L0 + tọa độ"),
        ("dn", "tọa độ", "i_L1", kb, f"{A}a0_L1__{kb}.parquet", f"{A}a0_L2__{kb}.parquet", "L1", "geo_a (V6_PARAMS): L2 = L1 + tọa độ (= L1_toa_do của A2)"),
        ("dn", "tọa độ", "ii", kb, f"{A}a2_L1_osm__{kb}.parquet", f"{A}a0_L3__{kb}.parquet", "L1 + OSM", "geo_a (V6_PARAMS)"),
        ("dn", "OSM", "i", kb, f"{E}L0__{kb}.parquet", f"{E}K3__{kb}.parquet", "L0", "geo_e/tuần 4 (PARAMS_V4): K3 = L0 + OSM"),
        ("dn", "OSM", "i_L1", kb, f"{A}a0_L1__{kb}.parquet", f"{A}a2_L1_osm__{kb}.parquet", "L1", "geo_a (V6_PARAMS)"),
        ("dn", "OSM", "ii", kb, f"{A}a0_L2__{kb}.parquet", f"{A}a0_L3__{kb}.parquet", "L1 + tọa độ", "geo_a (V6_PARAMS)"),
        ("dn", "ảnh vệ tinh 10 m", "i", kb, f"{W2}w4_2a_L0__{FD[kb]}.parquet", f"{W2}w4_2a_K4__{FD[kb]}.parquet", "L0", "tuần 4 (PARAMS_V4): K4 = L0 + ảnh Sentinel-2 (55 cột)"),
        ("dn", "ảnh vệ tinh 10 m", "ii", kb, f"{A}a0_L3__{kb}.parquet", f"{A}a0_L4__{kb}.parquet", "L3 (L1 + tọa độ + OSM)", "geo_a (V6_PARAMS): L4 = L3 + ảnh Sentinel-2"),
        ("dn", "SatCLIP", "i_L1", kb, f"{A}a0_L1__{kb}.parquet", f"{A}a2_L1_satclip__{kb}.parquet", "L1", "geo_a A2 (V6_PARAMS)"),
        ("dn", "SatCLIP", "ii", kb, f"{A}a2_L1_osm__{kb}.parquet", f"{A}a2_L1_osm_satclip__{kb}.parquet", "L1 + OSM (chưa có tọa độ)", "geo_a A2: không có bản trên nền tọa độ + OSM"),
        ("dn", "GeoCLIP", "i_L1", kb, f"{A}a0_L1__{kb}.parquet", f"{A}a2_L1_geoclip__{kb}.parquet", "L1", "geo_a A2 (V6_PARAMS)"),
        ("dn", "GeoCLIP", "ii", kb, f"{A}a2_L1_osm__{kb}.parquet", f"{A}a2_L1_osm_geoclip__{kb}.parquet", "L1 + OSM (chưa có tọa độ)", "geo_a A2: không có bản trên nền tọa độ + OSM"),
        ("dn", "bảng giá đất nhà nước", "i", kb, f"{E}L0__{kb}.parquet", f"{E}L0nn__{kb}.parquet", "L0", "geo_e (PARAMS_V4)"),
        ("dn", "bảng giá đất nhà nước", "i_L1", kb, f"{FO}dn_K1__{kb}.parquet", f"{FO}dn_K1nn__{kb}.parquet", "L1 (K1)", "geo_f phần Đà Nẵng"),
        ("dn", "bảng giá đất nhà nước", "ii", kb, f"{E}K5__{kb}.parquet", f"{E}K5nn__{kb}.parquet", "K5 = v5 (L1 + tọa độ + OSM + ảnh)", "geo_e (PARAMS_V4)"),
        ("dn", "giá đơn vị lân cận", "ii", kb, f"{A}a0_L3__{kb}.parquet", f"results/geo/j_oof/j1_J2__{kb}.parquet", "L3 (L1 + tọa độ + OSM)", "geo_j, biến thể J2 (chọn theo luật điểm 456)"),
        ("dn", "nội dung mô tả", "ii", kb, f"{A}a0_L3__{kb}.parquet", f"{A}a0_L5__{kb}.parquet", "L3 (L1 + tọa độ + OSM)", "geo_a: L5 = v8 = V6 + văn bản; V6 có thêm co_gan_bien, co_khu_do_thi so với L3"),
    ]
    for tp in ["hcm", "hn"]:
        C += [
            (tp, "tọa độ", "i", kb, f"{G}{tp}_{kb}_L0_p100.parquet", f"{G}{tp}_{kb}_K2_p100.parquet", "L0", "geo_g: K2 = L0 + tọa độ đơn vị"),
            (tp, "OSM", "i", kb, f"{G}{tp}_{kb}_L0_p100.parquet", f"{G}{tp}_{kb}_K3_p100.parquet", "L0", "geo_g: K3 = L0 + OSM"),
            (tp, "bảng giá đất nhà nước", "i", kb, f"{FO}{tp}_L0__{kb}.parquet", f"{FO}{tp}_L0nn__{kb}.parquet", "L0", "geo_f"),
            (tp, "bảng giá đất nhà nước", "i_L1", kb, f"{FO}{tp}_K1__{kb}.parquet", f"{FO}{tp}_K1nn__{kb}.parquet", "L1 (K1)", "geo_f"),
        ]
CHUA = [  # (bộ, nguồn, cách, tình huống, file đã tìm)
    ("dn", "ảnh vệ tinh 0,6 m", "i", "S1", "results/w2/oof_p1/w3_t9_* (chỉ có trên nền v4), results/w3/t9_anh06.csv"),
    ("dn", "ảnh vệ tinh 0,6 m", "i", "S2", "results/w2/oof_p1/w3_t9_* (chỉ fold_don_vi_s42), results/w3/t9_anh06.csv"),
    ("dn", "ảnh vệ tinh 0,6 m", "ii", "S2", "results/w2/oof_p1/w3_t9_v4_a06__fold_don_vi_s42 (không có fold_phuong), results/w3/t9_anh06.csv, log_t9_anh06.txt"),
    ("dn", "ảnh vệ tinh 10 m", "i_L1", "S1", "không cần (đã có cách i so với L0)"),
    ("dn", "SatCLIP", "i", "S1", "results/geo/a_oof/a2_* (chỉ có trên nền L1), results/geo/a2_mo_hinh.csv"),
    ("dn", "SatCLIP", "i", "S2", "results/geo/a_oof/a2_* (chỉ có trên nền L1), results/geo/a2_mo_hinh.csv"),
    ("dn", "GeoCLIP", "i", "S1", "results/geo/a_oof/a2_* (chỉ có trên nền L1), results/geo/a2_mo_hinh.csv"),
    ("dn", "GeoCLIP", "i", "S2", "results/geo/a_oof/a2_* (chỉ có trên nền L1), results/geo/a2_mo_hinh.csv"),
    ("dn", "giá đơn vị lân cận", "i", "S1", "results/geo/j_oof/ (J1, J2 chỉ trên nền L3; j_du_L0 là phần dư L0 dùng để dựng J2, không phải mô hình), results/geo/j1_bang.csv"),
    ("dn", "giá đơn vị lân cận", "i", "S2", "như trên"),
    ("dn", "nội dung mô tả", "i", "S1", "results/geo/a_oof/a1_* (trên nền v7/L3), results/w2/oof_p1/w4_2b_* (v7 = v6 + văn bản), results/geo/e_oof/v8*"),
    ("dn", "nội dung mô tả", "i", "S2", "như trên; không có mô hình chỉ L0 + văn bản ở S2"),
]
C = [c for c in C if not (c[1] == "ảnh vệ tinh 10 m" and c[2] == "i_L1")]
# ảnh 0,6 m (ii) S1: nền v4 (tuần 3) — v4 = L1 + tọa độ + OSM
C.append(("dn", "ảnh vệ tinh 0,6 m", "ii", "S1", f"{W2}v4__fold_don_vi_s42.parquet", f"{W2}w3_t9_v4_a06__fold_don_vi_s42.parquet", "v4 (L1 + tọa độ + OSM, tuần 3)", "tuần 3 E1: v4 + 32 PCA DINOv3 ảnh 0,6 m"))
CHUA = [c for c in CHUA if c[2] != "i_L1"]

# kiểm e_oof L0/K2/K3 trùng w4_2a (để biết họ tham số)
for kb in ["S1", "S2"]:
    for m in ["L0", "K2", "K3"]:
        pe = bo("dn").doc(f"{E}{m}__{kb}.parquet"); pw = bo("dn").doc(f"{W2}w4_2a_{m}__{FD[kb]}.parquet")
        log(f"  e_oof {m}__{kb} so với w4_2a_{m}__{FD[kb]}: lệch dự đoán lớn nhất {np.abs(pe - pw).max():.2e}")

# bootstrap gộp theo (bộ, tình huống) → cùng ma trận trọng số
from collections import defaultdict
nhom = defaultdict(list)
for c in C:
    nhom[(c[0], c[3])].append(c)
for (ma, kb), cs in nhom.items():
    F = {}
    for c in cs:
        F[c[4]] = c[4]; F[c[5]] = c[5]
    M, H = chay_boot(ma, kb, F, [(c[5], c[4]) for c in cs])
    for c in cs:
        h = H[(c[5], c[4])]
        dong(phan="c", bo=ma, tinh_huong=kb, ten_tinh_huong=TEN_KB[kb], muc_pct=100.0, nguon_vi_tri=c[1], cach=c[2], chi_tieu="mới − nền", mo_ta=f"nền: {c[6]}",
             MdAPE_nen=M[c[4]]["MdAPE"], MdAPE_moi=M[c[5]]["MdAPE"], tien_nen=M[c[4]]["tien"], tien_moi=M[c[5]]["tien"], **h,
             gia_can_md=M[c[4]]["gia_can_md"], doc_MdAPE=doc_ktc(h["dMdAPE_lo"], h["dMdAPE_hi"]), trang_thai="đo",
             nguon=f"nền {c[4]} ; mới {c[5]}", ghi_chu=c[7] + "; hiệu tiền = hiệu hai trung vị")
for ma, ng, ca, kb, tim in CHUA:
    dong(phan="c", bo=ma, tinh_huong=kb, ten_tinh_huong=TEN_KB[kb], muc_pct=100.0, nguon_vi_tri=ng, cach=ca, chi_tieu="mới − nền", trang_thai="chưa đo", nguon=f"đã tìm: {tim}")

# đối chiếu Δ MdAPE của (c) với bảng nguồn
a2 = pd.read_csv(KQ / "a2_so.csv"); e1 = pd.read_csv(KQ / "e1_bang.csv"); e1 = e1[e1.tap == "toan_bo"]
f2 = pd.read_csv(KQ / "f2_bang.csv"); f2 = f2[f2.tap_tin == "toan_bo"]; j1 = pd.read_csv(KQ / "j1_bang.csv")
t9 = pd.read_csv("results/w3/t9_anh06.csv", encoding="utf-8-sig")
CC = pd.DataFrame([r for r in ROWS if r["phan"] == "c" and r["trang_thai"] == "đo"])
def tim(ng, ca, kb, ma="dn"):
    q = CC[(CC.bo == ma) & (CC.nguon_vi_tri == ng) & (CC.cach == ca) & (CC.tinh_huong == kb)]
    return q.dMdAPE.iloc[0] if len(q) else np.nan
dc = []
for kb in ["S1", "S2"]:
    for ng, ca, ss in [("OSM", "i_L1", "L1_osm − L1"), ("tọa độ", "i_L1", "L1_toa_do − L1"), ("SatCLIP", "i_L1", "L1_satclip − L1"), ("SatCLIP", "ii", "L1_osm_satclip − L1_osm"),
                       ("GeoCLIP", "i_L1", "L1_geoclip − L1"), ("GeoCLIP", "ii", "L1_osm_geoclip − L1_osm")]:
        v = a2[(a2.kich_ban == kb) & (a2.so_sanh == ss)].dMdAPE
        dc.append(("a2_so.csv", f"{kb} {ss}", v.iloc[0] if len(v) else np.nan, tim(ng, ca, kb)))
    for ng, ca, ss in [("bảng giá đất nhà nước", "i", "L0nn − L0"), ("tọa độ", "i", "K2 − L0"), ("OSM", "i", "K3 − L0"), ("bảng giá đất nhà nước", "ii", "K5nn − K5")]:
        v = e1[(e1.ma_kb == kb) & (e1.so_sanh == ss)].dMdAPE
        dc.append(("e1_bang.csv", f"{kb} {ss}", v.iloc[0] if len(v) else np.nan, tim(ng, ca, kb)))
    for tp in ["dn", "hcm", "hn"]:
        for ss, ca in [("K1 + giá NN − K1", "i_L1"), ("L0 + giá NN − L0", "i")]:
            v = f2[(f2.thanh_pho == tp) & (f2.kich_ban == kb) & (f2.so_sanh == ss)].dMdAPE
            if len(v):
                dc.append(("f2_bang.csv", f"{tp} {kb} {ss}", v.iloc[0], tim("bảng giá đất nhà nước", ca, kb, tp)))
    v = j1[(j1.kich_ban == kb) & (j1.mo_hinh == "J2")].MdAPE.iloc[0] - j1[(j1.kich_ban == kb) & (j1.mo_hinh == "L3")].MdAPE.iloc[0]
    dc.append(("j1_bang.csv", f"{kb} J2 − L3", v, tim("giá đơn vị lân cận", "ii", kb)))
r = t9[t9.phep == "E1"].iloc[0]
dc.append(("results/w3/t9_anh06.csv", "E1 (v4 + ảnh 0,6 m) − v4", r.MdAPE_mo_hinh - 13.992112267593448, tim("ảnh vệ tinh 0,6 m", "ii", "S1")))
DC = pd.DataFrame(dc, columns=["bang", "o", "dMdAPE_bang", "dMdAPE_tinh"]); DC["lech"] = (DC.dMdAPE_bang - DC.dMdAPE_tinh).abs()
ghi_csv(DC, KQ / "n2_doi_chieu_c.csv")
log(f"  Đối chiếu Δ MdAPE phần (c) với bảng nguồn: {len(DC)} ô, thiếu {DC.dMdAPE_bang.isna().sum() + DC.dMdAPE_tinh.isna().sum()}, lệch lớn nhất {DC.lech.max():.2e} điểm %")
if (DC.lech > 0.05).any():
    log(DC[DC.lech > 0.05].to_string()); log("LỆCH > 0,05 → DỪNG"); sys.exit(1)

# =====================================================================================================
# (d) Thành phố mới
# =====================================================================================================
log("\n(d) Thành phố mới")
GIA = {ma: float(np.median(bo(ma).df.gia_can)) for ma in ["dn", "hcm", "hn"]}
TEN_TP = {"dn": "Đà Nẵng", "hcm": "TP. HCM (HF)", "hn": "Hà Nội (HF)"}
ib = pd.read_csv(KQ / "i_bang.csv")
for x in ib.itertuples():
    q = T1[T1.file == f"results/geo/i_oof/{x.dich}_{x.bac}.parquet"].iloc[0]
    assert abs(q.MdAPE - x.MdAPE_tho) < 0.05
    dong(phan="d", bo=x.dich, tinh_huong="thanh_pho_moi", chi_tieu=f"geo_i {x.bac} thô", mo_ta=f"{x.huong}; {x.ten_bac}; mượn mô hình, chưa hiệu chỉnh",
         MdAPE=x.MdAPE_tho, PPE10=x.PPE10_tho, tien=q.tien_md, gia_can_md=GIA[x.dich], trang_thai="đo",
         nguon=f"results/geo/i_bang.csv; tiền: results/geo/i_oof/{x.dich}_{x.bac}.parquet")
    dong(phan="d", bo=x.dich, tinh_huong="thanh_pho_moi", chi_tieu=f"geo_i {x.bac} hiệu chỉnh 200 tin", mo_ta=f"{x.huong}; {x.ten_bac}; trung bình các lần rút",
         MdAPE=x.MdAPE_hc, PPE10=x.PPE10_hc, tien_xap_xi=x.MdAPE_hc / 100 * GIA[x.dich], gia_can_md=GIA[x.dich], trang_thai="quy đổi gần đúng",
         nguon="results/geo/i_bang.csv (không có dự đoán theo tin cho bản hiệu chỉnh)", ghi_chu="tiền = MdAPE × giá cả căn trung vị (gần đúng)")
kd = pd.read_csv(KQ / "k_duong_cong_n.csv")
for x in kd.itertuples():
    dong(phan="d", bo=x.dich, tinh_huong="thanh_pho_moi", chi_tieu=f"geo_k n = {x.n_hc}", mo_ta=f"{x.cach}", muc_n=x.n_hc,
         MdAPE=x.MdAPE, PPE10=x.PPE10, dMdAPE=x.dMdAPE_vs_H0, dMdAPE_lo=x.dMdAPE_lo, dMdAPE_hi=x.dMdAPE_hi,
         tien_xap_xi=x.MdAPE / 100 * GIA[x.dich], gia_can_md=GIA[x.dich], trang_thai="quy đổi gần đúng",
         nguon="results/geo/k_duong_cong_n.csv (results/geo/k_o/*.npz không có dự đoán theo tin)", ghi_chu="Δ so với H0; tiền = MdAPE × giá cả căn trung vị (gần đúng)")
mb = pd.read_csv(KQ / "m_bang.csv")
for x in mb.itertuples():
    dong(phan="d", bo=x.dich, tinh_huong="thanh_pho_moi", chi_tieu=f"geo_m n = {x.n} cách {x.cach}", mo_ta=x.ten_cach, muc_n=x.n,
         MdAPE=x.MdAPE, MdAPE_lo=x.MdAPE_lo, MdAPE_hi=x.MdAPE_hi, PPE10=x.PPE10, PPE10_lo=x.PPE10_lo, PPE10_hi=x.PPE10_hi,
         tien_xap_xi=x.MdAPE / 100 * GIA[x.dich], tien_xap_xi_lo=x.MdAPE_lo / 100 * GIA[x.dich], tien_xap_xi_hi=x.MdAPE_hi / 100 * GIA[x.dich],
         gia_can_md=GIA[x.dich], trang_thai="quy đổi gần đúng",
         nguon="results/geo/m_bang.csv (results/geo/m_o/*.npz chỉ lưu thước đo, không có dự đoán theo tin)",
         ghi_chu="tiền = MdAPE × giá cả căn trung vị (gần đúng); KTC tiền = KTC MdAPE × giá trung vị")
# độ lệch của phép quy đổi gần đúng, đo trên các OOF có dự đoán theo tin
T1["xap_xi"] = T1.MdAPE / 100 * T1.gia_can_md; T1["ti_so"] = T1.tien_md / T1.xap_xi
for ma, g in T1[T1.MdAPE.notna()].groupby("bo"):
    log(f"  Tỉ số sai số tiền thật / (MdAPE × giá cả căn trung vị), {ma}: trung vị {g.ti_so.median():.3f}, khoảng [{g.ti_so.min():.3f}; {g.ti_so.max():.3f}] trên {len(g)} OOF")

# =====================================================================================================
# (e) Độ chính xác tọa độ (geo_c, TP. HCM Kaggle)
# =====================================================================================================
log("\n(e) Độ chính xác tọa độ")
cr = pd.read_csv(KQ / "c_bang_theo_R.csv")
gkg = float(np.median(bo("kg").df.gia_can))
for _, x in cr.iterrows():
    dong(phan="e", bo="kg", tinh_huong="S1", chi_tieu=f"R = {x.R_m} m", mo_ta=f"họ nền {x.ho}; E+ (tọa độ + OSM + vi mô hẻm) so với tọa độ xáo; R = bán kính dịch tọa độ ngẫu nhiên",
         muc_R_m=x.R_m, ho=x.ho, n_lan=x.n_lan, MdAPE=x["MdAPE_E+"], MdAPE_min=x["MdAPE_E+_min"], MdAPE_max=x["MdAPE_E+_max"],
         dMdAPE=x["dMdAPE_E+_vs_xao"], dMdAPE_lo=x.dMdAPE_Ep_xao_lo, dMdAPE_hi=x.dMdAPE_Ep_xao_hi,
         con_lai_MdAPE_pct=x.con_lai_MdAPE_pct, con_lai_R2_pct=x.con_lai_R2_pct,
         dtien_xap_xi=x["dMdAPE_E+_vs_xao"] / 100 * gkg, gia_can_md=gkg, trang_thai="đo (tiền: quy đổi gần đúng)",
         nguon="results/geo/c_bang_theo_R.csv", ghi_chu="KTC chỉ có ở R = 0, 25, 50, 100 m (bảng nguồn); Δ tiền = Δ MdAPE × giá cả căn trung vị (gần đúng)")

OUT = pd.DataFrame(ROWS)
lead = ["phan", "bo", "tinh_huong", "ten_tinh_huong", "muc_pct", "nguon_vi_tri", "cach", "chi_tieu", "mo_ta", "trang_thai"]
OUT = OUT[lead + [c for c in OUT.columns if c not in lead]]
ghi_csv(OUT, KQ / "n_bang_slide.csv")
log(f"\nGhi results/geo/n_bang_slide.csv: {len(OUT)} dòng; theo phần: {OUT.phan.value_counts().sort_index().to_dict()}; "
    f"ô chưa đo: {(OUT.trang_thai == 'chưa đo').sum()}")
log("Xong n2.")
