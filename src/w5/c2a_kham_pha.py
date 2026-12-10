# w5 Đợt 2, mục 2: khám phá — CHỈ phần kham_pha. Giao việc docs/giao_viec/20261205_w5_c2a.md mục 2; decision_log.md điểm 436. Không gọi LLM.
# Trong dự án: A6 (a, b, đường cong), A8 (+ từng mức), A9, A10 (+ bản có quang_cao), phụ A11, P6 — mô hình cấp căn như đợt 1 (FE dự án + FE tỉnh × tháng + kiểm soát 1a).
# Giữa dự án: B3 + D1, D1 mọi dự án, B5 (i)(ii), P1, P3, P5 (ngưỡng 20 và 5 tin), đo chung — bước 2 như B ở 1a.
# KTC 95% bootstrap 1.000 lần theo khu, phân tầng tỉnh, seed 42; % = e^β − 1 (A6, B5ii: % khi diện tích gấp đôi = 2^β − 1).
# Chạy: python src/w5/c2a_kham_pha.py [--nb=20: chạy thử, ghi thư mục tạm] → results/w5/c2a_kham_pha.csv, c2a_a6_duong_cong.csv, log_c2a_kham_pha.txt, figures/fig_w5_c2a_a6_dien_tich.png
import json, os, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "src/w5")
import do_dot1_lib as L, do_dot2_lib as L2

SEED = 42
NB = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--nb=")), 1000))
F_OUT, F_CONG, F_LOG, F_FIG = Path("results/w5/c2a_kham_pha.csv"), Path("results/w5/c2a_a6_duong_cong.csv"), Path("results/w5/log_c2a_kham_pha.txt"), Path("figures/fig_w5_c2a_a6_dien_tich.png")
if NB != 1000:
    _t = Path(os.environ.get("TEMP", ".")); F_OUT, F_CONG, F_LOG, F_FIG = (_t / p.name for p in (F_OUT, F_CONG, F_LOG, F_FIG))
LN2 = float(np.log(2))
LUOI = [25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 90, 100, 110, 120, 130, 140, 150, 170]

# (mã, tên, đặc tả cấp căn, [(đại lượng, tên chỉ tiêu, nhân)])
TRONG = [
    ("A6", "(a) diện tích, không phòng ngủ", dict(bien=["log_dt"], bo=["dt", "pn"]), [("log_dt", "diện tích gấp đôi", LN2)]),
    ("A6", "(b) diện tích, có phòng ngủ", dict(bien=["log_dt"], bo=["dt"]), [("log_dt", "diện tích gấp đôi", LN2)]),
    ("A6", "(c) đường cong spline 4 nút, không phòng ngủ", dict(bien=["log_dt"], bo=["dt", "pn"], duong_cong=dict(phan_vi_nut=[5, 35, 65, 95], luoi_m2=LUOI)),
     [("log_dt", "hệ số tuyến tính (không đọc riêng)", LN2)]),
    ("A8", "đầy đủ + cao cấp so với thô + cơ bản", dict(bien=["nt_tot", "nt_kr"]), [("nt_tot", "đầy đủ + cao cấp", 1), ("nt_kr", "không rõ (cờ)", 1)]),
    ("A8", "từng mức, mốc cơ bản", dict(bien=["nt_tho", "nt_day_du", "nt_cao_cap", "nt_kr"]),
     [("nt_tho", "thô", 1), ("nt_day_du", "đầy đủ", 1), ("nt_cao_cap", "cao cấp", 1), ("nt_kr", "không rõ (cờ)", 1)]),
    ("A9", "có sổ so với HĐMB + chờ sổ", dict(bien=["so_co", "so_kr"]), [("so_co", "có sổ", 1), ("so_kr", "không rõ (cờ)", 1)]),
    ("A10", "chủ đầu tư so với bán lại, bỏ quang_cao", dict(bien=["nd_cdt", "nd_kr"], bo=["qc"]), [("nd_cdt", "chủ đầu tư", 1), ("nd_kr", "không rõ (cờ)", 1)]),
    ("A10", "chủ đầu tư so với bán lại, có quang_cao", dict(bien=["nd_cdt", "nd_kr"]), [("nd_cdt", "chủ đầu tư", 1), ("nd_kr", "không rõ (cờ)", 1)]),
    ("A11", "ưu đãi (phụ)", dict(bien=["ud"]), [("ud", "có ưu đãi", 1)]),
    ("P6", "đang xây so với đã bàn giao (phụ)", dict(bien=["tt_xay", "tt_kr"]), [("tt_xay", "đang xây", 1), ("tt_kr", "không rõ (cờ)", 1)]),
]
DA_B3V, DA_ALL, DA_VUNG = "dự án có chủ đầu tư rõ (B3) hoặc V", "tất cả dự án", "dự án tọa độ chính xác, có vùng khớp > 0"
# (mã, tên, đặc tả giữa dự án, [(biến, tên chỉ tiêu, nhân)])
GIUA = [
    ("B3+D1", "cdt_lon và V cùng mô hình (mẫu B3 ∪ V)", dict(bien=["cdt_lon_tru_V", "la_V"], mau_du_an=DA_B3V, n_min=20),
     [("cdt_lon_tru_V", "B3: chủ đầu tư lớn (không V) so với vừa/nhỏ", 1), ("la_V", "D1: V so với vừa/nhỏ", 1)]),
    ("D1", "V so với mọi dự án khác (phụ)", dict(bien=["la_V"], mau_du_an=DA_ALL, n_min=20), [("la_V", "V", 1)]),
    ("B5", "(i) đại đô thị: khu ≥ 3 dự án", dict(bien=["dai_do_thi"], mau_du_an=DA_ALL, n_min=20), [("dai_do_thi", "đại đô thị", 1)]),
    ("B5", "(ii) log diện tích vùng khớp OSM", dict(bien=["log_dt_vung"], mau_du_an=DA_VUNG, n_min=20), [("log_dt_vung", "diện tích vùng gấp đôi", LN2)]),
    ("B5", "(i) đại đô thị, chỉ dự án có vùng khớp (so với ii)", dict(bien=["dai_do_thi"], mau_du_an=DA_VUNG, n_min=20), [("dai_do_thi", "đại đô thị", 1)]),
] + [(ma, f"{ten}, dự án ≥ {n} tin", dict(bien=[b], mau_du_an=DA_ALL, n_min=n), [(b, ten, 1)])
     for ma, b, ten in [("P1", "noxh", "nhà ở xã hội"), ("P3", "tap_the", "tập thể"), ("P5", "nam50", "50 năm")] for n in (20, 5)] + [
    ("CHUNG", "B3 + D1 + B5(i) + P1 + P5 (mẫu B3 ∪ V)", dict(bien=["cdt_lon_tru_V", "la_V", "dai_do_thi", "noxh", "nam50"], mau_du_an=DA_B3V, n_min=20),
     [("cdt_lon_tru_V", "B3", 1), ("la_V", "D1", 1), ("dai_do_thi", "B5(i)", 1), ("noxh", "P1", 1), ("nam50", "P5", 1)]),
    ("CHUNG", "B3 + D1 + B5(i) + P1 + P5 (mọi dự án, cờ ngoài bảng chủ đầu tư)", dict(bien=["cdt_lon_tru_V", "cdt_kr", "la_V", "dai_do_thi", "noxh", "nam50"], mau_du_an=DA_ALL, n_min=20),
     [("cdt_lon_tru_V", "B3", 1), ("cdt_kr", "ngoài bảng (cờ)", 1), ("la_V", "D1", 1), ("dai_do_thi", "B5(i)", 1), ("noxh", "P1", 1), ("nam50", "P5", 1)]),
    ("CHUNG", "B3 + D1 + B5(i) + P1 + P5 (mọi dự án, ≥ 5 tin)", dict(bien=["cdt_lon_tru_V", "cdt_kr", "la_V", "dai_do_thi", "noxh", "nam50"], mau_du_an=DA_ALL, n_min=5),
     [("cdt_lon_tru_V", "B3", 1), ("cdt_kr", "ngoài bảng (cờ)", 1), ("la_V", "D1", 1), ("dai_do_thi", "B5(i)", 1), ("noxh", "P1", 1), ("nam50", "P5", 1)]),
]

def pct(B, nhan):
    v, lo, hi, nh = L.tom_tat(np.asarray(B, float) * nhan); return v, lo, hi, nh

def main():
    LOG = open(F_LOG, "w", encoding="utf-8")
    def say(*a):
        s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
    t00 = time.time()
    say(f"===== w5 đợt 2 mục 2: khám phá — chỉ kham_pha ({time.strftime('%Y-%m-%d %H:%M')}); {NB} lần bootstrap theo khu, seed {SEED} =====")
    say(f"  script md5 {L.md5(Path(__file__))}; do_dot2_lib md5 {L.md5(Path('src/w5/do_dot2_lib.py'))}; do_dot1_lib md5 {L.md5(Path('src/w5/do_dot1_lib.py'))}; "
        f"c2a_bien_du_an.csv md5 {L.md5(L2.F_BIEN_DA)}")
    S = L2.nap_mau2("kham_pha"); assert (S.phan == "kham_pha").all()
    say(f"  Mẫu: {len(S):,} tin kham_pha có dự án; {S.groupby('tinh').dv.nunique().to_dict()} dự án; {S.nhom_chia.nunique():,} khu. Không lọc nhieu_can (đợt 2 không dùng LLM).")
    del S
    jobs = [(json.dumps(dt, ensure_ascii=False, sort_keys=True), t) for _, _, dt, _ in TRONG for t in L2.TINH3]
    jobs = list(dict.fromkeys(jobs))
    say(f"  {len(jobs)} lượt cấp căn + 1 lượt giữa dự án ({len(GIUA)} đặc tả); 6 tiến trình")
    t0 = time.time()
    with Pool(6, initializer=L2.khoi_tao, initargs=("kham_pha", NB, SEED)) as p:
        r_g = p.apply_async(L2.lam_giua, ([dt for _, _, dt, _ in GIUA],))
        r_t = p.map(L2.lam_trong, jobs, chunksize=1)
        RG = r_g.get()
    say(f"  xong {time.time() - t0:.0f} s")
    MT = {job: (R, info) for job, R, info in r_t}
    rows = []
    for ma, ten, dt, chi in TRONG:
        key = json.dumps(dt, ensure_ascii=False, sort_keys=True)
        for t in L2.TINH3:
            R, info = MT[(key, t)]
            for dl, ct, nh in chi:
                base = dict(ma=ma, mo_hinh=ten, cap="trong dự án", tinh=t, chi_tieu=ct, bien=dl, so_tin=info["so_tin"], so_du_an=info["so_du_an"],
                            so_du_an_ca_hai=info["ca_hai"].get(dl), don_vi="% khi diện tích gấp đôi" if nh == LN2 else "%")
                if dl not in R: rows.append(dict(base, ghi_chu="KHÔNG ƯỚC ĐƯỢC")); continue
                v, lo, hi, n = pct(R[dl], nh); rows.append(dict(base, uoc_luong_pct=round(v, 3), ktc_lo=round(lo, 3), ktc_hi=round(hi, 3), n_boot_hop_le=n))
    # đường cong A6
    cong = []
    dt_c = TRONG[2][2]; key = json.dumps(dt_c, ensure_ascii=False, sort_keys=True)
    for t in L2.TINH3:
        R, info = MT[(key, t)]
        for m in LUOI:
            if f"cong:{m}" not in R: continue
            v, lo, hi, _ = pct(R[f"cong:{m}"], 1)
            cong.append(dict(tinh=t, dien_tich_m2=m, moc_m2=info["moc_m2"], nut_m2=" / ".join(map(str, info["nut_m2"])), uoc_luong_pct=round(v, 3), ktc_lo=round(lo, 3), ktc_hi=round(hi, 3)))
    C = pd.DataFrame(cong); C.to_csv(F_CONG, index=False, encoding="utf-8-sig")
    for dt, R, dem in RG:
        ma, ten, _, chi = next(g for g in GIUA if g[2] is dt or g[2] == dt)
        for t in L2.TINH3:
            for b, ct, nh in chi:
                d = dem[(t, b)]
                base = dict(ma=ma, mo_hinh=ten, cap="giữa dự án", tinh=t, chi_tieu=ct, bien=b, so_tin=d["so_tin"], so_du_an=d["so_du_an"],
                            so_du_an_bien_1=d["so_du_an_bien_1"], so_du_an_bien_0=d["so_du_an_bien_0"], don_vi="% khi diện tích vùng gấp đôi" if nh == LN2 else "%")
                B = R[(t, b)]
                if not np.isfinite(B[0]): rows.append(dict(base, ghi_chu="KHÔNG ƯỚC ĐƯỢC (biến không đổi trong mẫu)")); continue
                v, lo, hi, n = pct(B, nh); rows.append(dict(base, uoc_luong_pct=round(v, 3), ktc_lo=round(lo, 3), ktc_hi=round(hi, 3), n_boot_hop_le=n))
    O = pd.DataFrame(rows); O.to_csv(F_OUT, index=False, encoding="utf-8-sig")
    say("\n--- Bảng hiệu ứng (KTC 95%) ---")
    for _, r in O.iterrows():
        dem = (f", dự án có cả hai nhóm {int(r.so_du_an_ca_hai)}" if pd.notna(r.get("so_du_an_ca_hai")) else "") + \
              (f", dự án biến = 1 / 0: {int(r.so_du_an_bien_1)} / {int(r.so_du_an_bien_0)}" if pd.notna(r.get("so_du_an_bien_1")) else "")
        if pd.isna(r.get("uoc_luong_pct")):
            say(f"  {r.ma:6s} {r.tinh:12s} {r.mo_hinh[:52]:52s} {r.chi_tieu[:40]:40s}: {r.ghi_chu} | tin {r.so_tin:,}, dự án {r.so_du_an}{dem}"); continue
        say(f"  {r.ma:6s} {r.tinh:12s} {r.mo_hinh[:52]:52s} {r.chi_tieu[:40]:40s}: {r.uoc_luong_pct:+7.2f} [{r.ktc_lo:+7.2f}; {r.ktc_hi:+7.2f}] | tin {r.so_tin:,}, dự án {r.so_du_an}{dem}")
    say(f"\n--- A6 đường cong (chung; mốc {C[C.tinh == 'chung'].moc_m2.iloc[0]} m², nút {C[C.tinh == 'chung'].nut_m2.iloc[0]} m²) ---")
    say("  " + "; ".join(f"{int(r.dien_tich_m2)}: {r.uoc_luong_pct:+.1f}" for _, r in C[C.tinh == "chung"].iterrows()))
    ve_hinh(C)
    say(f"\n  Ghi {F_OUT.as_posix()} ({len(O)} dòng) md5 {L.md5(F_OUT)}; {F_CONG.as_posix()}; {F_FIG.as_posix()}; tổng {time.time() - t00:.0f} s")
    LOG.close()

def ve_hinh(C):
    """Hình A6 từ bảng đường cong (mỗi đường so với diện tích trung vị của chính nó)."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    for t, mau in [("Hà Nội", "#2a6fbb"), ("Hồ Chí Minh", "#c8553d"), ("chung", "#333333")]:
        c = C[C.tinh == t]
        ax.plot(c.dien_tich_m2, c.uoc_luong_pct, color=mau, lw=2 if t == "chung" else 1.4, label={"chung": "Gộp hai thành phố", "Hồ Chí Minh": "TP. HCM"}.get(t, t))
        ax.fill_between(c.dien_tich_m2, c.ktc_lo, c.ktc_hi, color=mau, alpha=.12)
    ax.axhline(0, color="#999", lw=.8)
    ax.set_xlabel("Diện tích căn (m²)"); ax.set_ylabel(f"Giá/m² so với căn diện tích trung vị\n({C.moc_m2.min():.0f}–{C.moc_m2.max():.0f} m²) cùng dự án (%)")
    ax.set_title("Giá/m² theo diện tích căn trong cùng dự án (nửa khám phá, KTC 95%)", fontsize=10)
    ax.legend(frameon=False); fig.tight_layout(); F_FIG.parent.mkdir(exist_ok=True); fig.savefig(F_FIG, dpi=200); plt.close(fig)

if __name__ == "__main__":
    if "--chi-ve" in sys.argv: ve_hinh(pd.read_csv(F_CONG, encoding="utf-8-sig"))   # vẽ lại hình từ bảng đường cong đã ghi, không ước lại
    else: main()
