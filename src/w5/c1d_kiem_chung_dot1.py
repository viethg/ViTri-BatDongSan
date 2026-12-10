# w5 Bước 1c (4) → 1d: kiểm chứng đợt 1 — L0 (mô tả), B1, B2, B8, B9, B10, A1, A3, A4, A5 theo cách đo 1a/1c, cấu hình results/w5/c1d_cau_hinh_dot1.json.
# Holm cho các giả thuyết "quyết định" (danh sách trong cấu hình); luật đọc mục 3.3 (xác nhận / không thấy hiệu ứng / ngược chiều / không đủ dữ liệu).
# Chạy: python src/w5/c1d_kiem_chung_dot1.py --phan kham_pha|kiem_chung
#   → results/w5/c1d_ket_luan_<phan>.csv (một dòng mỗi giả thuyết), results/w5/c1d_chi_tiet_<phan>.csv, results/w5/log_c1d_<phan>.txt
# --phan kiem_chung CHỈ chạy khi cấu hình có da_khoa = true và md5 LLM phần kiem_chung đã điền (điều phối khóa). Chạy đúng một lần.
import json, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "src/w5")
import do_dot1_lib as L

F_CH = Path("results/w5/c1d_cau_hinh_dot1.json")
PHAN = next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--phan" and i + 1 < len(sys.argv)), None)
_S = _W = _CH = None
NB_THU = next((int(sys.argv[i + 1]) for i, a in enumerate(sys.argv) if a == "--nb" and i + 1 < len(sys.argv)), None)   # chạy thử: ghi ra thư mục tạm

KHOA_CH = {"phien_ban", "da_khoa", "seed", "n_boot", "alpha", "nguong_khong_hieu_ung_pct", "min_du_an_bien_doi", "llm", "nguon", "nhom_b",
           "gia_thuyet", "phep_phu", "tinh_chinh", "ghi_chu"}
KHOA_GT = {"ma", "loai", "chieu", "ten", "nhom_b", "mo_hinh", "dai_luong", "nhan"}   # "nhan": báo e^(nhan·β) − 1 (vd. 10 = % mỗi 10 tầng)
KHOA_MH = {"mau", "bien", "huong"}

def kiem_khoa(CH):
    """Khóa lạ trong cấu hình → dừng (không đoán ý)."""
    la = set(CH) - KHOA_CH
    if la: raise ValueError(f"Cấu hình có khóa lạ ở cấp ngoài: {sorted(la)}")
    for nhom in ("gia_thuyet", "phep_phu"):
        for g in CH[nhom]:
            la = set(g) - KHOA_GT
            if la: raise ValueError(f"Cấu hình {nhom} {g.get('ma')} '{g.get('ten')}' có khóa lạ: {sorted(la)}")
            la = set(g.get("mo_hinh", {})) - KHOA_MH
            if la: raise ValueError(f"Cấu hình {nhom} {g.get('ma')} '{g.get('ten')}' có khóa lạ trong mo_hinh: {sorted(la)}")
            if "nhan" in g and not (isinstance(g["nhan"], (int, float)) and not isinstance(g["nhan"], bool) and g["nhan"] > 0):
                raise ValueError(f"Cấu hình {nhom} {g.get('ma')}: 'nhan' phải là số dương, đang là {g['nhan']!r}")
    return CH

def doc_cau_hinh():
    return kiem_khoa(json.loads(F_CH.read_text(encoding="utf-8")))

def ap_nhan(B, g):
    """Hệ số log β → nhan·β (để % = e^(nhan·β) − 1). Không có 'nhan' → giữ nguyên."""
    return B if B is None or "nhan" not in g else np.asarray(B, float) * g["nhan"]

def don_vi_nhan(dv, g):
    if "nhan" not in g: return dv
    n = g["nhan"]; n = int(n) if float(n).is_integer() else n
    return dv.replace("mỗi tầng", f"mỗi {n} tầng").replace("mỗi km", f"mỗi {n} km") if ("mỗi tầng" in dv or "mỗi km" in dv) else f"{dv} (thang × {n} trên log)"

def bien_dan_xuat(S):
    t = S.tang_so
    S["tang_so0"] = t.fillna(0.0)
    S["tang_le3"] = (t <= 3).astype(float)
    S["tang_s1_20"] = np.minimum(t.fillna(0), 20); S["tang_s2_20"] = np.maximum(t.fillna(0) - 20, 0)
    S["tang_xau"] = t.isin([4, 13, 14]).astype(float)
    return S

MASK = {"tất cả tin": lambda S: np.ones(len(S), bool),
        "bỏ nhieu_can": lambda S: (S.nhieu_can == 0).values,
        "bỏ nhieu_can, chỉ tin đã đọc LLM": lambda S: ((S.nhieu_can == 0) & (S.da_doc_llm == 1)).values,
        "tin có tang_so": lambda S: ((S.nhieu_can == 0) & S.tang_so.notna()).values}

def nap(phan, CH):
    l = CH["llm"][phan]
    S = L.nap_mau(phan, Path(l["duong_dan"]), l["md5"], nguon_goc=CH["nguon"]["can_goc"], nguon_view=CH["nguon"]["view_dep"])
    assert (S.phan == phan).all()
    return bien_dan_xuat(S)

def _init(phan, nb_thu=None):
    global _S, _W, _CH
    _CH = doc_cau_hinh()
    if nb_thu: _CH["n_boot"] = nb_thu
    _S = nap(phan, _CH); _W = L.TrongSo(_S, _CH["n_boot"], _CH["seed"])

def _mo_hinh(job):
    """job = (khóa mô hình json, tỉnh). Trả (job, dict tên → mảng NB+1, thông tin mẫu)."""
    key, tinh = job; mh = json.loads(key); S, W, NB = _S, _W, _CH["n_boot"]
    msk = MASK[mh["mau"]](S) & (np.ones(len(S), bool) if tinh == "chung" else (S.tinh == tinh).values)
    info = dict(so_tin=int(msk.sum()), so_du_an=int(S.dv[msk].nunique()), so_khu=int(S.k[msk].nunique()),
                bien_doi={b: L.so_du_an_khac(S, msk, b) for b in mh["bien"]})
    if msk.sum() == 0: return job, {}, info
    bien_ok = [b for b in mh["bien"] if info["bien_doi"][b] > 0]
    if mh["bien"] and not bien_ok and not mh["huong"]: return job, {}, info
    R = L.chay_mo_hinh(S, W, NB, msk, {b: S[b].values for b in bien_ok}, co_huong=mh["huong"])
    return job, R, info

def _l0(tinh):
    S, W, NB = _S, _W, _CH["n_boot"]
    msk = (S.tinh == tinh).values; D = S[msk]
    q = D.quan_chinh.values; p = (D.quan_chinh + "|" + D.phuong_chinh.fillna("")).values; d = D.du_an.values
    v0 = L.tach4(D.y.values, q, p, d, np.ones(msk.sum()))
    B = np.array([L.tach4(D.y.values, q, p, d, W[b, msk]) for b in range(1, NB + 1)])
    return tinh, v0, B, int(msk.sum()), D.du_an.nunique(), D.nhom_chia.nunique()

def _nhom_b(_):
    S, W, CH = _S, _W, _CH; b = CH["nhom_b"]
    R, DA, el = L.nhom_b(S, W, CH["n_boot"], L.nap_vt(), b["bien"], n_min=b["n_min_du_an"], tran_n=b["tran_trong_so"], gay_km=b["gay_km"])
    dem = {}
    for (ma, t, v) in R:
        mt = np.ones(len(DA), bool) if t == "chung" else (DA.tinh == t).values
        sel = el & mt & ((DA.toa_do_chinh_xac.values == 1) if ma != "B1" else True)
        d = dict(so_tin=int(DA.n[sel].sum()), so_du_an=int(sel.sum()), so_khu=int(DA.khu_n[sel].nunique()))
        if ma != "B1": d.update(so_du_an_bien_1=int((DA[v].values[sel] == 1).sum()), so_du_an_bien_0=int((DA[v].values[sel] == 0).sum()))
        dem[(ma, t, v)] = d
    return R, dem

def p_bootstrap(B):
    """p hai phía từ phân phối bootstrap (bỏ phần tử 0 = mẫu gốc)."""
    x = np.asarray(B[1:], float); x = x[np.isfinite(x)]; n = len(x)
    if n == 0: return np.nan
    return min(1.0, 2 * min((1 + (x <= 0).sum()) / (n + 1), (1 + (x >= 0).sum()) / (n + 1)))

def ktc(B, muc, pct=True):
    x = np.asarray(B[1:], float); x = x[np.isfinite(x)]
    if len(x) == 0: return np.nan, np.nan
    a = (1 - muc) / 2; lo, hi = np.quantile(x, a), np.quantile(x, 1 - a)
    f = (lambda v: 100 * (np.exp(v) - 1)) if pct else (lambda v: v)
    return f(lo), f(hi)

def doc_luat(chieu, v, lo, hi, nguong, du_du_lieu):
    if not du_du_lieu or not np.isfinite(lo): return "không đủ dữ liệu"
    s = 1 if chieu == "+" else -1
    if s * lo > 0 and s * hi > 0 and s * v > 0: return "xác nhận"
    if -nguong <= lo and hi <= nguong: return "không thấy hiệu ứng"
    if s * lo < 0 and s * hi < 0: return "ngược chiều"
    return "không đủ dữ liệu"

def main():
    assert PHAN in ("kham_pha", "kiem_chung"), "cần --phan kham_pha|kiem_chung"
    CH = doc_cau_hinh()
    if NB_THU: CH["n_boot"] = NB_THU
    if PHAN == "kiem_chung":
        assert CH.get("da_khoa") is True and CH["llm"]["kiem_chung"]["md5"], "Cấu hình chưa khóa (da_khoa / md5 LLM kiem_chung) → không chạy kiểm chứng."
        assert not Path(f"results/w5/c1d_ket_luan_kiem_chung.csv").exists(), "Kiểm chứng đã chạy một lần (file kết quả đã có) → không chạy lại."
    F_KL, F_CT, F_LOG = Path(f"results/w5/c1d_ket_luan_{PHAN}.csv"), Path(f"results/w5/c1d_chi_tiet_{PHAN}.csv"), Path(f"results/w5/log_c1d_{PHAN}.txt")
    if NB_THU:
        import os; _t = Path(os.environ.get("TEMP", ".")); F_KL, F_CT, F_LOG = _t / F_KL.name, _t / F_CT.name, _t / F_LOG.name
        assert PHAN == "kham_pha"
    LOG = open(F_LOG, "w", encoding="utf-8")
    def say(*a):
        s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
    t00 = time.time()
    say(f"===== w5 kiểm chứng đợt 1 — phần {PHAN} ({time.strftime('%Y-%m-%d %H:%M')}) =====")
    say(f"  cấu hình {F_CH.as_posix()} md5 {L.md5(F_CH)} (da_khoa = {CH.get('da_khoa')}); script md5 {L.md5(Path(__file__))}; lib md5 {L.md5(Path('src/w5/do_dot1_lib.py'))}")
    NB, AL, NG, MINDA = CH["n_boot"], CH["alpha"], CH["nguong_khong_hieu_ung_pct"], CH["min_du_an_bien_doi"]
    S = nap(PHAN, CH)
    say(f"  Mẫu: {len(S):,} tin phần {PHAN} có dự án; {S.groupby('tinh').dv.nunique().to_dict()} dự án; {S.nhom_chia.nunique():,} khu; "
        f"đã đọc LLM {S.groupby('tinh').da_doc_llm.sum().to_dict()}; nhieu_can {int(S.nhieu_can.sum()):,}; tin có tang_so {int(S.tang_so.notna().sum()):,}")
    del S

    # ---- các mô hình cấp căn cần chạy (gom trùng) ----
    ds = [g for g in CH["gia_thuyet"] if "mo_hinh" in g] + CH["phep_phu"]
    keys = sorted({json.dumps(g["mo_hinh"], ensure_ascii=False, sort_keys=True) for g in ds})
    jobs = [(k, t) for k in keys for t in ["Hà Nội", "Hồ Chí Minh", "chung"]]
    say(f"  {len(jobs)} lượt mô hình cấp căn + L0 (2 tỉnh) + nhóm B; mỗi lượt {NB} lần bootstrap (theo khu, phân tầng tỉnh, seed {CH['seed']}); 6 tiến trình")
    t0 = time.time()
    with Pool(6, initializer=_init, initargs=(PHAN, NB_THU)) as p:
        r_b = p.apply_async(_nhom_b, (0,))
        r_l0 = p.map_async(_l0, ["Hà Nội", "Hồ Chí Minh"])
        r_mh = p.map(_mo_hinh, jobs, chunksize=1)
        RB, DEM = r_b.get(); L0 = r_l0.get()
    say(f"  xong {time.time() - t0:.0f} s")
    MH = {job: (R, info) for job, R, info in r_mh}

    # ---- bảng chi tiết ----
    ct = []
    say("\n--- L0 (mô tả): % phương sai y, đã trừ phần ảo do nhóm ít tin ---")
    for tinh, v0, B, n, nda, nk in L0:
        for i, ten in enumerate(["giữa quận", "giữa phường trong quận", "giữa dự án trong phường", "trong dự án"]):
            lo, hi = np.percentile(B[:, i], [2.5, 97.5])
            ct.append(dict(ma="L0", loai="mo_ta", ten=ten, tinh=tinh, uoc_luong=round(v0[i], 3), ktc_lo=round(lo, 3), ktc_hi=round(hi, 3), don_vi="% phương sai",
                           so_tin=n, so_du_an=nda, so_khu=nk))
        say(f"  {tinh:12s}: quận {v0[0]:.1f}, phường {v0[1]:.1f}, dự án {v0[2]:.1f}, trong dự án {v0[3]:.1f} → giữa dự án (gồm quận, phường) {v0[0] + v0[1] + v0[2]:.1f}%")
    BOOT = {}   # (ma, ten) → (B chung, du_du_lieu, thông tin)
    def ghi(ma, loai, ten, chieu, tinh, B, info, du, don_vi="%"):
        v, lo, hi, nh = L.tom_tat(B)
        ct.append(dict(ma=ma, loai=loai, ten=ten, chieu=chieu, tinh=tinh, uoc_luong=round(v, 3), ktc_lo=round(lo, 3), ktc_hi=round(hi, 3), don_vi=don_vi,
                       n_boot_hop_le=nh, du_du_lieu=du, **info))
    for g in CH["gia_thuyet"]:
        if "nhom_b" in g:
            ma, v = g["nhom_b"]
            for t in ["Hà Nội", "Hồ Chí Minh", "chung"]:
                k = (ma, t, v); B = RB.get(k); d = DEM.get(k, {})
                if B is None: continue
                B = ap_nhan(B, g)
                du = bool(np.isfinite(B[0])) and (ma == "B1" or min(d.get("so_du_an_bien_1", 0), d.get("so_du_an_bien_0", 0)) >= MINDA)
                ghi(g["ma"], g["loai"], g["ten"], g["chieu"], t, B, d, du, don_vi_nhan("% mỗi km" if ma == "B1" else "%", g))
                if t == CH["tinh_chinh"]: BOOT[(g["ma"], g["ten"])] = (B, du, g)
    for g in ds:
        key = json.dumps(g["mo_hinh"], ensure_ascii=False, sort_keys=True)
        for t in ["Hà Nội", "Hồ Chí Minh", "chung"]:
            R, info = MH[(key, t)]
            dl = g["dai_luong"]; B = ap_nhan(R.get(dl), g)
            bd = info["bien_doi"].get(dl, info["bien_doi"].get("view_dep") if dl == "A3" else None)
            inf = dict(so_tin=info["so_tin"], so_du_an=info["so_du_an"], so_khu=info["so_khu"], so_du_an_bien_doi=bd)
            if B is None:
                ct.append(dict(ma=g["ma"], loai=g.get("loai", "phu"), ten=g["ten"], chieu=g["chieu"], tinh=t, du_du_lieu=False, ghi_chu="KHÔNG ƯỚC ĐƯỢC (0 tin hoặc biến không đổi trong dự án)", **inf))
                if t == CH["tinh_chinh"] and g in CH["gia_thuyet"]: BOOT[(g["ma"], g["ten"])] = (np.full(NB + 1, np.nan), False, g)
                continue
            du = dl == "A3" or (bd is not None and bd >= MINDA)
            ghi(g["ma"], g.get("loai", "phu"), g["ten"], g["chieu"], t, B, inf, du, don_vi_nhan("% mỗi tầng" if dl in ("tang_so0", "tang_s1_20", "tang_s2_20") else "%", g))
            if t == CH["tinh_chinh"] and g in CH["gia_thuyet"]: BOOT[(g["ma"], g["ten"])] = (B, du, g)
    CT = pd.DataFrame(ct); CT.to_csv(F_CT, index=False, encoding="utf-8-sig")

    # ---- Holm + luật đọc ----
    QD = [(k, v) for k, v in BOOT.items() if v[2]["loai"] == "quyet_dinh"]
    m = len(QD)
    P = sorted([(p_bootstrap(B) if du else 1.0, k) for k, (B, du, g) in QD], key=lambda x: (np.nan_to_num(x[0], nan=1.0), x[1]))
    holm, run = {}, 0.0
    for i, (p, k) in enumerate(P):
        run = max(run, min(1.0, (m - i) * np.nan_to_num(p, nan=1.0))); holm[k] = (i + 1, p, run)
    kl = []
    for k, (B, du, g) in BOOT.items():
        v, lo95, hi95, _ = L.tom_tat(B)
        if g["loai"] == "quyet_dinh":
            hang, p, ph = holm[k]; muc = 1 - AL / (m - hang + 1)
            lo, hi = ktc(B, muc); ket = doc_luat(g["chieu"], v, lo, hi, NG, du)
            if ket == "xác nhận" and not ph < AL: ket = "không đủ dữ liệu"   # bước xuống Holm: hạng trước chưa bác bỏ thì không xác nhận
        else:
            hang, p, ph, muc = None, p_bootstrap(B), None, 0.95; lo, hi = lo95, hi95; ket = "(phụ) " + doc_luat(g["chieu"], v, lo, hi, NG, du)
        kl.append(dict(ma=g["ma"], loai=g["loai"], ten=g["ten"], chieu_du_kien=g["chieu"], tinh=CH["tinh_chinh"], uoc_luong_pct=round(v, 3),
                       ktc95_lo=round(lo95, 3), ktc95_hi=round(hi95, 3), p_bootstrap=None if p is None or not np.isfinite(p) else round(p, 4),
                       nhan=g.get("nhan"), hang_holm=hang, p_holm=None if ph is None else round(ph, 4), muc_ktc_hieu_chinh=round(muc, 5),
                       ktc_hc_lo=None if not np.isfinite(lo) else round(lo, 3), ktc_hc_hi=None if not np.isfinite(hi) else round(hi, 3),
                       du_du_lieu=du, ket_luan=ket))
    KL = pd.DataFrame(kl); KL.to_csv(F_KL, index=False, encoding="utf-8-sig")
    say(f"\n--- Kết luận ({m} giả thuyết quyết định, Holm; dòng '{CH['tinh_chinh']}') ---")
    for _, r in KL.iterrows():
        say(f"  {r.ma:4s} {r.loai:10s} {r.ten[:60]:60s} {r.chieu_du_kien} | {r.uoc_luong_pct:+7.2f} [{r.ktc95_lo:+7.2f}; {r.ktc95_hi:+7.2f}] "
            f"| p {r.p_bootstrap} hạng {r.hang_holm} p_Holm {r.p_holm} KTC hc [{r.ktc_hc_lo}; {r.ktc_hc_hi}] → {r.ket_luan}")
    say("\n--- Chi tiết theo tỉnh và phép phụ ---")
    for _, r in CT[CT.ma != "L0"].iterrows():
        if pd.isna(r.get("uoc_luong")): say(f"  {r.ma:5s} {r.tinh:12s} {r.ten[:62]:62s}: {r.get('ghi_chu', '')}"); continue
        say(f"  {r.ma:5s} {r.tinh:12s} {r.ten[:62]:62s}: {r.uoc_luong:+7.2f} [{r.ktc_lo:+7.2f}; {r.ktc_hi:+7.2f}] {r.don_vi} | tin {int(r.so_tin):,}, dự án {int(r.so_du_an)}"
            + ("" if pd.isna(r.get("so_du_an_bien_doi")) else f", có biến đổi {int(r.so_du_an_bien_doi)}")
            + ("" if pd.isna(r.get("so_du_an_bien_1")) else f", dự án biến = 1 / 0: {int(r.so_du_an_bien_1)} / {int(r.so_du_an_bien_0)}") + ("" if r.du_du_lieu else " | không đủ dữ liệu"))
    say(f"\n  Ghi {F_KL.as_posix()} md5 {L.md5(F_KL)}; {F_CT.as_posix()} md5 {L.md5(F_CT)}; tổng {time.time() - t00:.0f} s")
    LOG.close()

if __name__ == "__main__":
    main()
