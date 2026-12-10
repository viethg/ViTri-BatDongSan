# w5 Bước 1c (3): khám phá A1, A2 (phụ), A3, A4, A5 + đo chung — CHỈ phần kham_pha.
# Giao việc docs/giao_viec/20261204_w5_b1c.md mục 3; decision_log.md điểm 432. Kết quả khám phá chỉ để chốt cách đo, không là kết luận.
# Mô hình cấp căn như 1a (do_dot1_lib.chay_mo_hinh); KTC 95% bootstrap 1.000 lần theo khu, phân tầng tỉnh, seed 42; % = e^β − 1.
# Chạy: python src/w5/c1c_kham_pha.py → results/w5/c1c_kham_pha.csv, nối results/w5/log_c1c.txt
import json, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "src/w5")
import do_dot1_lib as L

SEED = 42
NB = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--nb=")), 1000))   # --nb=3: chạy thử, ghi ra thư mục tạm
# Lần 2 (điểm 433): bản chụp kham_pha sau pha 1 OpenRouter; md5 lấy từ file nguồn do c1c_dac_trung.py ghi (lần 1: snap_1c, md5 1985392b…).
F_LLM = Path("data/processed/w5/dac_diem_llm_kham_pha_or.parquet")
F_NGUON = Path("data/processed/w5/c1c_dac_trung_kham_pha.json")
F_OUT, F_LOG = Path("results/w5/c1c_kham_pha.csv"), Path("results/w5/log_c1c.txt")
if NB != 1000:
    import os; _tmp = Path(os.environ.get("TEMP", ".")); F_OUT, F_LOG = _tmp / "c1c_thu.csv", _tmp / "log_c1c_thu.txt"
_S = _W = None

def _nap():
    ng = json.loads(F_NGUON.read_text(encoding="utf-8"))
    S = L.nap_mau("kham_pha", F_LLM, ng["md5_llm"], nguon_goc=ng["can_goc"], nguon_view=ng["view_dep"])
    t = S.tang_so
    S["tang_so0"] = t.fillna(0.0)
    S["tang_le3"] = (t <= 3).astype(float)
    S["tang_s1_20"] = np.minimum(t.fillna(0), 20); S["tang_s2_20"] = np.maximum(t.fillna(0) - 20, 0)
    S["tang_xau"] = t.isin([4, 13, 14]).astype(float)
    S["nhom_thap"] = (S.tang_nhom == "thap").astype(float); S["nhom_cao"] = (S.tang_nhom == "cao").astype(float)
    return S, ng

def _init():
    global _S, _W
    _S, _ = _nap(); _W = L.TrongSo(_S, NB, SEED)

MASK = {"tất cả tin": lambda S: np.ones(len(S), bool),
        "bỏ nhieu_can": lambda S: (S.nhieu_can == 0).values,
        "bỏ nhieu_can, chỉ tin đã đọc LLM": lambda S: ((S.nhieu_can == 0) & (S.da_doc_llm == 1)).values,
        "tin có tang_so": lambda S: ((S.nhieu_can == 0) & S.tang_so.notna()).values,
        "tin có tang_nhom (DeepSeek)": lambda S: ((S.nhieu_can == 0) & S.tang_nhom.isin(["thap", "trung", "cao"])).values}
TEN_BIEN = {"tang_so0": "tang_so (mỗi tầng)", "tang_le3": "tầng ≤ 3 so với > 3", "tang_s1_20": "dốc tầng 1–20 (mỗi tầng)", "tang_s2_20": "dốc trên tầng 20 (mỗi tầng)",
            "tang_xau": "tầng 4, 13, 14 (kiểm soát tang_so)", "nhom_thap": "tầng thấp so với tầng trung", "nhom_cao": "tầng cao so với tầng trung",
            "can_goc": "căn góc", "view_dep": "view_dep (LLM)", "view_dep_rx": "view_dep (regex, tham khảo)"}
TASKS = [  # (mã, tên mô hình, mặt nạ, biến thêm, có hướng)
    ("A1", "(a) tuyến tính", "tin có tang_so", ["tang_so0"], False),
    ("A1", "(b) cờ tầng ≤ 3", "tin có tang_so", ["tang_le3"], False),
    ("A1", "(c) gãy khúc tại 20", "tin có tang_so", ["tang_s1_20", "tang_s2_20"], False),
    ("A1", "nhóm chữ (mốc trung)", "tin có tang_nhom (DeepSeek)", ["nhom_thap", "nhom_cao"], False),
    ("A2", "tầng xấu + tuyến tính", "tin có tang_so", ["tang_so0", "tang_xau"], False),
    ("A5", "riêng", "bỏ nhieu_can", ["can_goc"], False),
    ("A4", "riêng (mọi tin)", "bỏ nhieu_can", ["view_dep"], False),
    ("A4", "riêng (chỉ tin đã đọc LLM)", "bỏ nhieu_can, chỉ tin đã đọc LLM", ["view_dep"], False),
    ("A4", "riêng, nguồn regex (tham khảo)", "bỏ nhieu_can", ["view_dep_rx"], False),
    ("A3", "m0: như 1a (mọi tin)", "tất cả tin", [], True),
    ("A3", "m1: hướng (bỏ nhieu_can)", "bỏ nhieu_can", [], True),
    ("A3", "m2: + view_dep", "bỏ nhieu_can", ["view_dep"], True),
    ("A3", "m2r: + view_dep regex (tham khảo)", "bỏ nhieu_can", ["view_dep_rx"], True),
    ("A3", "m3: + view_dep + căn góc = đo chung A3+A4+A5 (mọi tin)", "bỏ nhieu_can", ["view_dep", "can_goc"], True),
    ("CHUNG", "A1 tuyến tính + A3 + A4 + A5 (tin có tang_so)", "tin có tang_so", ["tang_so0", "view_dep", "can_goc"], True),
]

def _lam(task_tinh):
    (ma, mh, mk, bien, huong), tinh = task_tinh
    S, W = _S, _W
    msk = MASK[mk](S) & (np.ones(len(S), bool) if tinh == "chung" else (S.tinh == tinh).values)
    n = int(msk.sum())
    base = dict(ma_gia_thuyet=ma, mo_hinh=mh, mau=mk, tinh=tinh, so_tin=n, so_du_an=int(S.dv[msk].nunique()), so_khu=int(S.k[msk].nunique()))
    if n == 0: return [dict(base, chi_tieu="(không có tin)", ghi_chu="KHÔNG ƯỚC ĐƯỢC: 0 tin")]
    bien_ok = [b for b in bien if L.so_du_an_khac(S, msk, b) > 0]
    thieu = [b for b in bien if b not in bien_ok]
    if bien and not bien_ok and not huong:
        return [dict(base, chi_tieu=TEN_BIEN[b], ghi_chu="KHÔNG ƯỚC ĐƯỢC: biến không thay đổi trong dự án nào") for b in bien]
    R = L.chay_mo_hinh(S, W, NB, msk, {b: S[b].values for b in bien_ok}, co_huong=huong)
    rows = []
    for b in bien_ok:
        v, lo, hi, nh = L.tom_tat(R[b]); sk = L.so_du_an_khac(S, msk, b)
        so_1 = int(S[b][msk].sum()) if b not in ("tang_so0", "tang_s1_20", "tang_s2_20") else int((S.tang_so[msk] > 20).sum()) if b == "tang_s2_20" else n
        rows.append(dict(base, chi_tieu=TEN_BIEN[b], uoc_luong_pct=round(v, 3), ktc_lo=round(lo, 3), ktc_hi=round(hi, 3), n_boot_hop_le=nh,
                         so_du_an_co_bien_doi=sk, so_tin_bien_1=so_1, ghi_chu=("KHÔNG ĐỦ DỮ LIỆU (< 5 dự án có biến đổi)" if sk < 5 else "")))
    for b in thieu: rows.append(dict(base, chi_tieu=TEN_BIEN[b], ghi_chu="KHÔNG ƯỚC ĐƯỢC: biến không thay đổi trong dự án nào (bỏ khỏi mô hình)"))
    if huong:
        v, lo, hi, nh = L.tom_tat(R["A3"])
        rows.append(dict(base, chi_tieu="hướng (Tây + Tây Nam) so với (Đông Nam + Nam)", uoc_luong_pct=round(v, 3), ktc_lo=round(lo, 3), ktc_hi=round(hi, 3),
                         n_boot_hop_le=nh, so_tin_bien_1=int(S.huong[msk].isin(["Tây", "Tây Nam"]).sum()), ghi_chu=""))
    return rows

def main():
    LOG = open(F_LOG, "a", encoding="utf-8")
    def say(*a):
        s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
    t00 = time.time()
    say(f"\n===== w5 Bước 1c (3): khám phá A1, A2, A3, A4, A5 + đo chung — chỉ kham_pha ({time.strftime('%Y-%m-%d %H:%M')}) =====")
    S, ng = _nap()
    assert (S.phan == "kham_pha").all()
    say(f"  Nguồn: {ng}. Mẫu: {len(S):,} tin kham_pha có dự án (kiem_chung 0, giu_lai 0); nhieu_can (LLM) {int(S.nhieu_can.sum()):,}")
    say(f"  Đã đọc LLM theo tỉnh: {S.groupby('tinh').da_doc_llm.sum().to_dict()}; bộ đọc {S[S.da_doc_llm == 1].groupby(['tinh', 'mo_hinh']).size().to_dict()}")

    # ---- phân bố tầng ----
    T = S[(S.nhieu_can == 0) & S.tang_so.notna()]
    say(f"\n--- A1: phân bố tầng (tin có tang_so, bỏ nhieu_can; {len(T):,} tin, {T.dv.nunique()} dự án) ---")
    bins = [0, 3, 5, 10, 15, 20, 25, 30, 40, 80]
    ct = pd.cut(T.tang_so, bins, right=True).value_counts().sort_index()
    say("  " + "; ".join(f"{iv.left + 1:.0f}–{iv.right:.0f}: {n:,}" for iv, n in ct.items()))
    say("  10 tầng hay gặp nhất: " + "; ".join(f"{int(k)}: {v}" for k, v in T.tang_so.value_counts().head(10).items()))
    say(f"  trung vị {T.tang_so.median():.0f}; tầng 4 / 13 / 14: {int((T.tang_so == 4).sum())} / {int((T.tang_so == 13).sum())} / {int((T.tang_so == 14).sum())}; "
        f"tầng 3, 5, 12, 15: {int((T.tang_so == 3).sum())}, {int((T.tang_so == 5).sum())}, {int((T.tang_so == 12).sum())}, {int((T.tang_so == 15).sum())}")
    say(f"  So với mọi tin đã đọc LLM: tỉ lệ có tang_so {len(T) / max(1, int(((S.nhieu_can == 0) & (S.da_doc_llm == 1)).sum())):.1%}")
    nh_ = S[(S.nhieu_can == 0)].tang_nhom.value_counts().to_dict(); say(f"  tang_nhom (bỏ nhieu_can): {nh_}")

    # ---- kiểm chéo OSM cho view mặt nước ----
    VT = L.nap_vt(); VT["kc_nuoc_min_m"] = VT[["kc_mat_nuoc_m", "kc_song_m"]].min(axis=1)
    Q = S[S.nhieu_can == 0].merge(VT[["tinh", "du_an", "toa_do_chinh_xac", "kc_nuoc_min_m"]], on=["tinh", "du_an"], how="left")
    Q = Q[Q.toa_do_chinh_xac == 1]
    say("\n--- A4: kiểm chéo OSM — tỉ lệ tin view = mặt nước theo khoảng cách dự án tới mặt nước ≥ 5 ha hoặc sông (dự án tọa độ chính xác) ---")
    for nguon, col, m in [("LLM (tin đã đọc)", "view_llm", Q.da_doc_llm == 1), ("regex (mọi tin)", "view_rx", np.ones(len(Q), bool))]:
        q = Q[m]
        for nhan, mm in [("≤ 1 km", q.kc_nuoc_min_m <= 1000), ("> 1 km", q.kc_nuoc_min_m > 1000), ("> 3 km", q.kc_nuoc_min_m > 3000)]:
            x = q[mm]; k = int((x[col] == "mat_nuoc").sum())
            say(f"  {nguon:18s} dự án {nhan:7s}: {k:,} / {len(x):,} tin = {k / max(1, len(x)):.2%} ({x.dv.nunique()} dự án)")

    # ---- mô hình ----
    jobs = [(t, tinh) for t in TASKS for tinh in ["Hà Nội", "Hồ Chí Minh", "chung"]]
    say(f"\n--- Mô hình cấp căn: {len(jobs)} lượt (mô hình × tỉnh), mỗi lượt {NB} lần bootstrap; chạy song song 6 tiến trình ---")
    t0 = time.time()
    with Pool(6, initializer=_init) as p: out = p.map(_lam, jobs, chunksize=1)
    say(f"  xong {time.time() - t0:.0f} s")
    O = pd.DataFrame([r for part in out for r in part])
    O.to_csv(F_OUT, index=False, encoding="utf-8-sig")
    for _, r in O.iterrows():
        if pd.isna(r.get("uoc_luong_pct")):
            say(f"  {r.ma_gia_thuyet:5s} {r.tinh:12s} {r.mo_hinh:45s} {r.chi_tieu:40s}: {r.ghi_chu}"); continue
        say(f"  {r.ma_gia_thuyet:5s} {r.tinh:12s} {r.mo_hinh:45s} {r.chi_tieu:40s}: {r.uoc_luong_pct:+7.2f} [{r.ktc_lo:+7.2f}; {r.ktc_hi:+7.2f}] | tin {r.so_tin:,}, "
            f"dự án {r.so_du_an}, khu {r.so_khu}" + ("" if pd.isna(r.get("so_du_an_co_bien_doi")) else f", dự án có biến đổi {int(r.so_du_an_co_bien_doi)}")
            + ("" if pd.isna(r.get("so_tin_bien_1")) else f", tin biến=1 {int(r.so_tin_bien_1):,}") + (f" | {r.ghi_chu}" if isinstance(r.ghi_chu, str) and r.ghi_chu else ""))
    say(f"\n  Ghi {F_OUT.as_posix()} ({len(O)} dòng) md5 {L.md5(F_OUT)}; script md5 {L.md5(Path(__file__))}; lib md5 {L.md5(Path('src/w5/do_dot1_lib.py'))}; tổng {time.time() - t00:.0f} s")
    LOG.close()

if __name__ == "__main__":
    main()
