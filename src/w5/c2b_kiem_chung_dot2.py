# w5 Đợt 2: kiểm chứng (viết sẵn, giao việc docs/giao_viec/20261205_w5_c2a.md mục 3). Cấu hình results/w5/c2b_cau_hinh_dot2.json.
# 10 giả thuyết quyết định (Holm), luật đọc mục 3.3; chiều '±' (A10, P3) kiểm hai phía. Không gọi LLM.
# Chạy: python src/w5/c2b_kiem_chung_dot2.py --phan kham_pha|kiem_chung [--nb 20: chạy thử, chỉ kham_pha, ghi thư mục tạm]
#   → results/w5/c2b_ket_luan_<phan>.csv, c2b_chi_tiet_<phan>.csv, log_c2b_<phan>.txt
# --phan kiem_chung CHỈ chạy khi cấu hình da_khoa = true, đã điền cho_dieu_phoi_dien, md5 bảng biến dự án khớp. Chạy đúng một lần.
import json, os, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "src/w5")
import do_dot1_lib as L, do_dot2_lib as L2
from c1d_kiem_chung_dot1 import p_bootstrap, ktc   # hàm đợt 1, không sửa

F_CH = Path("results/w5/c2b_cau_hinh_dot2.json")
ARG = lambda k: next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == k and i + 1 < len(sys.argv)), None)
PHAN, NB_THU = ARG("--phan"), (int(ARG("--nb")) if ARG("--nb") else None)
SO_TT = int(ARG("--tien_trinh") or 6)   # số tiến trình song song; không đổi ước lượng (cùng trọng số bootstrap, seed) — decision_log điểm 438

KHOA_CH = {"phien_ban", "da_khoa", "seed", "n_boot", "alpha", "nguong_khong_hieu_ung_pct", "min_du_an_bien_doi", "bien_du_an", "nguon",
           "cho_dieu_phoi_dien", "gia_thuyet", "phep_phu", "tinh_chinh", "ghi_chu"}
KHOA_GT = {"ma", "loai", "chieu", "ten", "trong", "giua", "giua_theo_lua_chon", "dai_luong", "nhan"}

def doc_cau_hinh(cho_thu=False):
    """Đọc + kiểm khóa; thay chỗ chọn của điều phối (B5, ngưỡng P). Trả (CH, danh sách đặc tả đã giải, ghi chú tạm)."""
    CH = json.loads(F_CH.read_text(encoding="utf-8"))
    if set(CH) - KHOA_CH: raise ValueError(f"khóa lạ cấp ngoài: {sorted(set(CH) - KHOA_CH)}")
    dien = CH["cho_dieu_phoi_dien"]; tam = []
    b5, pn = dien.get("B5_cach_do"), dien.get("P_n_min")
    if b5 is None or pn is None:
        if not cho_thu: raise ValueError("Cấu hình chưa điền B5_cach_do / P_n_min → không chạy kiem_chung.")
        if b5 is None: b5 = "i"; tam.append("B5 tạm 'i'")
        if pn is None: pn = 5; tam.append("ngưỡng P tạm 5 tin")
    assert b5 in ("i", "ii") and pn in (5, 20), (b5, pn)
    ds = []
    for nhom in ("gia_thuyet", "phep_phu"):
        for g in CH[nhom]:
            if set(g) - KHOA_GT: raise ValueError(f"{nhom} {g.get('ma')}: khóa lạ {sorted(set(g) - KHOA_GT)}")
            g = json.loads(json.dumps(g))
            if "giua_theo_lua_chon" in g: g.update(g.pop("giua_theo_lua_chon")[b5]); g["ten"] += f" — cách đo ({b5})"
            if "giua" in g and g["giua"]["n_min"] == "P_n_min": g["giua"]["n_min"] = pn; g["ten"] += f", dự án ≥ {pn} tin"
            assert ("trong" in g) != ("giua" in g), g["ma"]
            assert g["chieu"] in ("+", "-", "±") and g["loai"] in ("quyet_dinh", "phu")
            if "nhan" in g: assert isinstance(g["nhan"], (int, float)) and g["nhan"] > 0
            ds.append(g)
    return CH, ds, tam

def doc_luat2(chieu, v, lo, hi, nguong, du):
    if not du or not np.isfinite(lo): return "không đủ dữ liệu"
    if chieu == "±":
        if lo > 0 or hi < 0: return "xác nhận (" + ("+" if lo > 0 else "−") + ")"
        return "không thấy hiệu ứng" if (-nguong <= lo and hi <= nguong) else "không đủ dữ liệu"
    s = 1 if chieu == "+" else -1
    if s * lo > 0 and s * hi > 0 and s * v > 0: return "xác nhận"
    if -nguong <= lo and hi <= nguong: return "không thấy hiệu ứng"
    if s * lo < 0 and s * hi < 0: return "ngược chiều"
    return "không đủ dữ liệu"

def main():
    assert PHAN in ("kham_pha", "kiem_chung"), "cần --phan kham_pha|kiem_chung"
    CH, ds, tam = doc_cau_hinh(cho_thu=(PHAN == "kham_pha"))
    NB = NB_THU or CH["n_boot"]
    if PHAN == "kiem_chung":
        assert NB_THU is None, "không chạy thử trên kiem_chung"
        assert CH.get("da_khoa") is True, "Cấu hình chưa khóa (da_khoa) → không chạy kiểm chứng."
        assert L.md5(L2.F_BIEN_DA) == CH["bien_du_an"]["md5"], "md5 bảng biến dự án khác cấu hình"
        assert not Path("results/w5/c2b_ket_luan_kiem_chung.csv").exists(), "Kiểm chứng đợt 2 đã chạy một lần → không chạy lại."
    F_KL, F_CT, F_LOG = Path(f"results/w5/c2b_ket_luan_{PHAN}.csv"), Path(f"results/w5/c2b_chi_tiet_{PHAN}.csv"), Path(f"results/w5/log_c2b_{PHAN}.txt")
    if NB_THU:
        _t = Path(os.environ.get("TEMP", ".")); F_KL, F_CT, F_LOG = _t / F_KL.name, _t / F_CT.name, _t / F_LOG.name
    LOG = open(F_LOG, "w", encoding="utf-8")
    def say(*a):
        s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
    t00 = time.time(); AL, NG, MINDA = CH["alpha"], CH["nguong_khong_hieu_ung_pct"], CH["min_du_an_bien_doi"]
    say(f"===== w5 kiểm chứng đợt 2 — phần {PHAN} ({time.strftime('%Y-%m-%d %H:%M')}) =====")
    say(f"  cấu hình {F_CH.as_posix()} md5 {L.md5(F_CH)} (da_khoa = {CH.get('da_khoa')}); script md5 {L.md5(Path(__file__))}; "
        f"do_dot2_lib md5 {L.md5(Path('src/w5/do_dot2_lib.py'))}; do_dot1_lib md5 {L.md5(Path('src/w5/do_dot1_lib.py'))}; bảng biến dự án md5 {L.md5(L2.F_BIEN_DA)}")
    if tam: say(f"  CHẠY THỬ, chỗ điều phối chưa điền: {'; '.join(tam)}")
    S = L2.nap_mau2(PHAN); assert (S.phan == PHAN).all()
    say(f"  Mẫu: {len(S):,} tin phần {PHAN} có dự án; {S.groupby('tinh').dv.nunique().to_dict()} dự án; {S.nhom_chia.nunique():,} khu"); del S
    k_tr = list(dict.fromkeys(json.dumps(g["trong"], ensure_ascii=False, sort_keys=True) for g in ds if "trong" in g))
    k_gi = list(dict.fromkeys(json.dumps(g["giua"], ensure_ascii=False, sort_keys=True) for g in ds if "giua" in g))
    jobs = [(k, t) for k in k_tr for t in L2.TINH3]
    say(f"  {len(jobs)} lượt cấp căn + giữa dự án ({len(k_gi)} đặc tả); {NB} lần bootstrap theo khu, seed {CH['seed']}; {SO_TT} tiến trình")
    t0 = time.time()
    co_phuong = any(g.get("trong", {}).get("mau") == "phuong" for g in ds)
    if co_phuong: say("  có phép so trong phường (P3 cấp tin): nạp thêm mọi tin của phần, kể cả tin không có dự án; nhóm FE = phường, bootstrap riêng theo nhom_chia")
    with Pool(SO_TT, initializer=L2.khoi_tao, initargs=(PHAN, NB, CH["seed"], CH["bien_du_an"]["md5"], co_phuong)) as p:
        r_g = p.apply_async(L2.lam_giua, ([json.loads(k) for k in k_gi],))
        r_t = p.map(L2.lam_trong, jobs, chunksize=1); RG = r_g.get()
    say(f"  xong {time.time() - t0:.0f} s")
    MT = {job: (R, info) for job, R, info in r_t}
    MG = {json.dumps(dt, ensure_ascii=False, sort_keys=True): (R, dem) for dt, R, dem in RG}
    ct, BOOT = [], []
    for g in ds:
        nh = g.get("nhan", 1); dl = g["dai_luong"]
        for t in L2.TINH3:
            if "trong" in g:
                R, info = MT[(json.dumps(g["trong"], ensure_ascii=False, sort_keys=True), t)]
                B = R.get(dl); bd = info["ca_hai"].get(dl); du = bd is not None and bd >= MINDA
                d = dict(cap="trong dự án", so_tin=info["so_tin"], so_du_an=info["so_du_an"], so_du_an_ca_hai=bd)
            else:
                R, dem = MG[json.dumps(g["giua"], ensure_ascii=False, sort_keys=True)]
                B = R.get((t, dl)); e = dem[(t, dl)]
                du = (min(e["so_du_an_bien_1"], e["so_du_an_bien_0"]) if e["so_du_an_bien_1"] is not None else e["so_du_an"]) >= MINDA
                d = dict(cap="giữa dự án", so_tin=e["so_tin"], so_du_an=e["so_du_an"], so_du_an_bien_1=e["so_du_an_bien_1"], so_du_an_bien_0=e["so_du_an_bien_0"])
            if B is None or not np.isfinite(B[0]): B = np.full(NB + 1, np.nan); du = False
            B = np.asarray(B, float) * nh
            v, lo, hi, n = L.tom_tat(B)
            ct.append(dict(ma=g["ma"], loai=g["loai"], ten=g["ten"], chieu=g["chieu"], tinh=t, uoc_luong=round(v, 3) if np.isfinite(v) else None,
                           ktc_lo=round(lo, 3) if np.isfinite(lo) else None, ktc_hi=round(hi, 3) if np.isfinite(hi) else None,
                           don_vi="% khi gấp đôi" if nh != 1 else "%", n_boot_hop_le=n, du_du_lieu=du, **d))
            if t == CH["tinh_chinh"]: BOOT.append((g, B, du))
    CT = pd.DataFrame(ct); CT.to_csv(F_CT, index=False, encoding="utf-8-sig")
    QD = [i for i, (g, _, _) in enumerate(BOOT) if g["loai"] == "quyet_dinh"]; m = len(QD)
    P = sorted([((p_bootstrap(BOOT[i][1]) if BOOT[i][2] else 1.0), i) for i in QD], key=lambda x: (np.nan_to_num(x[0], nan=1.0), x[1]))
    holm, run = {}, 0.0
    for r, (p, i) in enumerate(P):
        run = max(run, min(1.0, (m - r) * np.nan_to_num(p, nan=1.0))); holm[i] = (r + 1, p, run)
    kl = []
    for i, (g, B, du) in enumerate(BOOT):
        v, lo95, hi95, _ = L.tom_tat(B)
        if i in holm:
            hang, p, ph = holm[i]; muc = 1 - AL / (m - hang + 1); lo, hi = ktc(B, muc); ket = doc_luat2(g["chieu"], v, lo, hi, NG, du)
            if ket.startswith("xác nhận") and not ph < AL: ket = "không đủ dữ liệu"
        else:
            hang, p, ph, muc = None, p_bootstrap(B), None, 0.95; lo, hi = lo95, hi95; ket = "(phụ) " + doc_luat2(g["chieu"], v, lo, hi, NG, du)
        f = lambda x: None if x is None or not np.isfinite(x) else round(x, 3)
        kl.append(dict(ma=g["ma"], loai=g["loai"], ten=g["ten"], chieu_du_kien=g["chieu"], tinh=CH["tinh_chinh"], nhan=g.get("nhan"), uoc_luong_pct=f(v),
                       ktc95_lo=f(lo95), ktc95_hi=f(hi95), p_bootstrap=None if p is None or not np.isfinite(p) else round(p, 4), hang_holm=hang,
                       p_holm=None if ph is None else round(ph, 4), muc_ktc_hieu_chinh=round(muc, 5), ktc_hc_lo=f(lo), ktc_hc_hi=f(hi), du_du_lieu=du, ket_luan=ket))
    KL = pd.DataFrame(kl); KL.to_csv(F_KL, index=False, encoding="utf-8-sig")
    say(f"\n--- Kết luận ({m} giả thuyết quyết định, Holm; dòng '{CH['tinh_chinh']}') ---")
    for _, r in KL.iterrows():
        say(f"  {r.ma:5s} {r.loai:10s} {r.ten[:66]:66s} {r.chieu_du_kien} | {r.uoc_luong_pct} [{r.ktc95_lo}; {r.ktc95_hi}] | p {r.p_bootstrap} hạng {r.hang_holm} "
            f"p_Holm {r.p_holm} KTC hc [{r.ktc_hc_lo}; {r.ktc_hc_hi}] → {r.ket_luan}")
    say("\n--- Chi tiết theo tỉnh ---")
    for _, r in CT.iterrows():
        dem = (f", dự án có cả hai nhóm {int(r.so_du_an_ca_hai)}" if pd.notna(r.get("so_du_an_ca_hai")) else "") + \
              (f", dự án biến = 1 / 0: {int(r.so_du_an_bien_1)} / {int(r.so_du_an_bien_0)}" if pd.notna(r.get("so_du_an_bien_1")) else "")
        say(f"  {r.ma:6s} {r.tinh:12s} {r.ten[:66]:66s}: {r.uoc_luong} [{r.ktc_lo}; {r.ktc_hi}] {r.don_vi} | tin {int(r.so_tin):,}, dự án {int(r.so_du_an)}{dem}"
            + ("" if r.du_du_lieu else " | không đủ dữ liệu"))
    say(f"\n  Ghi {F_KL.as_posix()} md5 {L.md5(F_KL)}; {F_CT.as_posix()} md5 {L.md5(F_CT)}; tổng {time.time() - t00:.0f} s")
    LOG.close()

if __name__ == "__main__":
    main()
