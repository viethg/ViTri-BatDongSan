# w5 Đợt 2 — SỬA LỖI buoc2 (PHÂN TÍCH SAU, decision_log.md điểm 439). Chạy lại trên kiem_chung CHỈ các đặc tả giữa dự án của cấu hình đã khóa
# (results/w5/c2b_cau_hinh_dot2.json, md5 d413f66c…) với do_dot2_lib.buoc2 đã sửa (bỏ lần bootstrap có biến không đổi, như nhom_b đợt 1).
# Holm m = 8 tính lại: 4 giả thuyết cấp căn (A6, A8, A9, A10) giữ p từ results/w5/c2b_ket_luan_kiem_chung.csv (đã khóa, không chạy lại).
# Luật thêm (điểm 439): > 5% lần bootstrap bị bỏ → "không đủ dữ liệu".
# Chạy: python src/w5/c2b_sua_loi_buoc2.py → results/w5/c2b_ket_luan_kiem_chung_sua_loi.csv, c2b_chi_tiet_kiem_chung_sua_loi.csv, log_c2b_kiem_chung_sua_loi.txt
# Một tiến trình (bước 1 chạy một lần cho mọi đặc tả). KHÔNG ghi đè file kiểm chứng đã khóa.
import json, sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.argv = [sys.argv[0]]   # c2b/c1d đọc --phan khi import; ở đây không dùng
sys.path.insert(0, "src/w5")
import do_dot1_lib as L, do_dot2_lib as L2
from c1d_kiem_chung_dot1 import p_bootstrap, ktc
import c2b_kiem_chung_dot2 as C2

PHAN = "kiem_chung"; MD5_CH = "d413f66cc8a7063dbb1a26b6db73059e"
F_KL_CU = Path("results/w5/c2b_ket_luan_kiem_chung.csv"); MD5_KL_CU = "9bb124f0447dc865fbd0b8d7f99cb66c"
F_KL, F_CT, F_LOG = (Path(f"results/w5/{n}") for n in ("c2b_ket_luan_kiem_chung_sua_loi.csv", "c2b_chi_tiet_kiem_chung_sua_loi.csv", "log_c2b_kiem_chung_sua_loi.txt"))
NGUONG_BO = 0.05

def main():
    for f in (F_KL, F_CT): assert not f.exists(), f"{f} đã có → không chạy lại"
    assert L.md5(C2.F_CH) == MD5_CH and L.md5(F_KL_CU) == MD5_KL_CU
    CH, ds, tam = C2.doc_cau_hinh(cho_thu=False); assert not tam
    NB, AL, NG, MINDA = CH["n_boot"], CH["alpha"], CH["nguong_khong_hieu_ung_pct"], CH["min_du_an_bien_doi"]
    LOG = open(F_LOG, "w", encoding="utf-8")
    def say(*a):
        s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
    t00 = time.time()
    say(f"===== w5 đợt 2 — SỬA LỖI buoc2, PHÂN TÍCH SAU (điểm 439), phần {PHAN} ({time.strftime('%Y-%m-%d %H:%M')}) =====")
    say(f"  cấu hình md5 {L.md5(C2.F_CH)}; script md5 {L.md5(Path(__file__))}; do_dot2_lib md5 {L.md5(Path('src/w5/do_dot2_lib.py'))}; "
        f"do_dot1_lib md5 {L.md5(Path('src/w5/do_dot1_lib.py'))}; kết luận đã khóa md5 {L.md5(F_KL_CU)}")
    S = L2.nap_mau2(PHAN); assert (S.phan == PHAN).all()
    W = L.TrongSo(S, NB, CH["seed"]); gcode, DA = L2.bang_du_an(S, CH["bien_du_an"]["md5"])
    say(f"  Mẫu: {len(S):,} tin, {len(DA)} dự án; {NB} lần bootstrap theo khu, seed {CH['seed']}; 1 tiến trình")
    t0 = time.time(); A, SW = L2.buoc1(S, W, NB, gcode, len(DA)); say(f"  bước 1 xong {time.time() - t0:.0f} s"); del S, W
    gi = [g for g in ds if "giua" in g]
    k_gi = list(dict.fromkeys(json.dumps(g["giua"], ensure_ascii=False, sort_keys=True) for g in gi))
    MG = {k: L2.buoc2(DA, A, SW, json.loads(k)) for k in k_gi}
    say(f"  bước 2: {len(k_gi)} đặc tả xong; tổng {time.time() - t00:.0f} s")
    ct, BOOT = [], {}
    for g in gi:
        R, dem = MG[json.dumps(g["giua"], ensure_ascii=False, sort_keys=True)]; nh = g.get("nhan", 1); dl = g["dai_luong"]
        for t in L2.TINH3:
            B = np.asarray(R[(t, dl)], float) * nh; e = dem[(t, dl)]
            bo = int((~np.isfinite(B[1:])).sum()); tl = bo / NB
            du = (min(e["so_du_an_bien_1"], e["so_du_an_bien_0"]) if e["so_du_an_bien_1"] is not None else e["so_du_an"]) >= MINDA and np.isfinite(B[0])
            v, lo, hi, n = L.tom_tat(B)
            ct.append(dict(ma=g["ma"], loai=g["loai"], ten=g["ten"], chieu=g["chieu"], tinh=t, uoc_luong=None if not np.isfinite(v) else round(v, 3),
                           ktc_lo=None if not np.isfinite(lo) else round(lo, 3), ktc_hi=None if not np.isfinite(hi) else round(hi, 3),
                           n_boot_hop_le=n, so_lan_bo=bo, ty_le_bo=round(tl, 4), du_du_lieu=bool(du), so_du_an=e["so_du_an"], so_tin=e["so_tin"],
                           so_du_an_bien_1=e["so_du_an_bien_1"], so_du_an_bien_0=e["so_du_an_bien_0"]))
            if t == CH["tinh_chinh"]: BOOT[(g["ma"], g["ten"])] = (g, B, bool(du), tl)
    CT = pd.DataFrame(ct); CT.to_csv(F_CT, index=False, encoding="utf-8-sig")
    # ---- Holm m = 8: 4 cấp căn giữ p đã khóa ----
    KC = pd.read_csv(F_KL_CU, encoding="utf-8-sig"); KC = KC[KC.loai == "quyet_dinh"]
    qd = [g for g in ds if g["loai"] == "quyet_dinh"]; m = len(qd); assert m == 8
    P = []
    for i, g in enumerate(qd):
        if "giua" in g:
            _, B, du, tl = BOOT[(g["ma"], g["ten"])]; p = p_bootstrap(B) if du else 1.0
        else:
            r = KC[(KC.ma == g["ma"]) & (KC.ten == g["ten"])].iloc[0]; p = float(r.p_bootstrap) if bool(r.du_du_lieu) else 1.0
        P.append((p, i))
    P.sort(key=lambda x: (np.nan_to_num(x[0], nan=1.0), x[1]))
    holm, run = {}, 0.0
    for r_, (p, i) in enumerate(P):
        run = max(run, min(1.0, (m - r_) * np.nan_to_num(p, nan=1.0))); holm[i] = (r_ + 1, p, run)
    kl = []
    for i, g in enumerate(qd):
        hang, p, ph = holm[i]; muc = 1 - AL / (m - hang + 1)
        if "giua" in g:
            _, B, du, tl = BOOT[(g["ma"], g["ten"])]
            v, lo95, hi95, _ = L.tom_tat(B); lo, hi = ktc(B, muc); ket = C2.doc_luat2(g["chieu"], v, lo, hi, NG, du)
            if ket.startswith("xác nhận") and not ph < AL: ket = "không đủ dữ liệu"
            if tl > NGUONG_BO: ket = f"không đủ dữ liệu (bỏ {tl:.1%} lần bootstrap > 5%)"
            nguon = "chạy lại (sửa lỗi)"
        else:
            r = KC[(KC.ma == g["ma"]) & (KC.ten == g["ten"])].iloc[0]
            v, lo95, hi95, tl = r.uoc_luong_pct, r.ktc95_lo, r.ktc95_hi, 0.0
            if hang == int(r.hang_holm):
                lo, hi = r.ktc_hc_lo, r.ktc_hc_hi; ket = C2.doc_luat2(g["chieu"], v, lo, hi, NG, bool(r.du_du_lieu))
                if ket.startswith("xác nhận") and not ph < AL: ket = "không đủ dữ liệu"
                nguon = "đã khóa (hạng không đổi)"
            else:
                lo, hi = np.nan, np.nan; ket = f"CẦN XEM: hạng đổi {int(r.hang_holm)} → {hang}, KTC hiệu chỉnh chưa tính lại (kết luận khóa: {r.ket_luan})"
                nguon = "đã khóa (hạng đổi)"
        f = lambda x: None if x is None or not np.isfinite(x) else round(float(x), 3)
        kl.append(dict(ma=g["ma"], ten=g["ten"], chieu_du_kien=g["chieu"], nguon=nguon, uoc_luong_pct=f(v), ktc95_lo=f(lo95), ktc95_hi=f(hi95),
                       p_bootstrap=None if not np.isfinite(p) else round(p, 4), hang_holm=hang, p_holm=round(ph, 4), muc_ktc_hieu_chinh=round(muc, 5),
                       ktc_hc_lo=f(lo), ktc_hc_hi=f(hi), ty_le_bo=round(tl, 4), ket_luan=ket))
    KL = pd.DataFrame(kl); KL.to_csv(F_KL, index=False, encoding="utf-8-sig")
    say("\n--- 8 giả thuyết quyết định, Holm tính lại (dòng chung) ---")
    for _, r in KL.iterrows():
        say(f"  {r.ma:4s} {r.chieu_du_kien} | {r.uoc_luong_pct} [{r.ktc95_lo}; {r.ktc95_hi}] | p {r.p_bootstrap} hạng {r.hang_holm} p_Holm {r.p_holm} "
            f"KTC hc [{r.ktc_hc_lo}; {r.ktc_hc_hi}] | bỏ {r.ty_le_bo:.2%} | {r.nguon} → {r.ket_luan}")
    say("\n--- Chi tiết giữa dự án (kể cả phụ), từng tỉnh ---")
    for _, r in CT.iterrows():
        say(f"  {r.ma:6s} {r.tinh:12s} {r.ten[:62]:62s}: {r.uoc_luong} [{r.ktc_lo}; {r.ktc_hi}] | bỏ {r.so_lan_bo} lần ({r.ty_le_bo:.2%}) | dự án {r.so_du_an}"
            + (f", biến = 1 / 0: {int(r.so_du_an_bien_1)} / {int(r.so_du_an_bien_0)}" if pd.notna(r.so_du_an_bien_1) else "") + ("" if r.du_du_lieu else " | không đủ dữ liệu"))
    say(f"\n  Ghi {F_KL.as_posix()} md5 {L.md5(F_KL)}; {F_CT.as_posix()} md5 {L.md5(F_CT)}; tổng {time.time() - t00:.0f} s")
    LOG.close()

if __name__ == "__main__":
    main()
