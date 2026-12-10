# PoC (decision_log điểm 404): kiểm sau khi thêm khoảng 90% cho TP. HCM, Hà Nội.
# 1. lib_poc.nap(tp) nạp được (md5 khoang.json khớp MANIFEST_POC.csv) cho 3 thành phố; hằng số trong khoang.json khớp results/w4/tap_khoa/khoang_tp.csv.
# 2. Một tin mẫu mỗi thành phố qua giao_tiep.du_doan: khoang_90 = exp(y + q) đúng hằng số (≤ 1e-9), giá đoán nằm trong khoảng.
# 3. AppTest headless mọi màn, 3 thành phố (kiem_ben.chay_app) + màn Định giá hiện "Khoảng 90% (giá/m²)" (không còn "chưa có").
#    Điểm 410: câu khoảng là câu chung (giao_tiep.mo_ta_khoang); câu lỗi đã bắt (giao_tiep.LOI_APP) tính là KHÔNG ĐẠT.
# Chạy: C:\Users\ADMIN\miniconda3\python.exe poc/kiem_khoang.py → results/w4/poc/kiem_khoang.csv, log_kiem_khoang.txt
import sys, time, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import giao_tiep as G, lib_poc as L, kiem_ben as B
ROOT = Path(__file__).resolve().parent.parent
LOG = open(ROOT / "results/w4/poc/log_kiem_khoang.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, file=LOG, flush=True)
    try: print(s, flush=True)
    except Exception: pass
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} | kiểm khoảng 90% PoC (điểm 404) =====")
R = []
def ghi(muc, noi_dung, dat, ghi_chu=""):
    R.append(dict(muc=muc, noi_dung=noi_dung, dat=bool(dat), ghi_chu=ghi_chu)); say(f"  [{'ĐẠT' if dat else 'KHÔNG ĐẠT'}] {muc} | {noi_dung} | {ghi_chu}")
KT = pd.read_csv(ROOT / "results/w4/tap_khoa/khoang_tp.csv", encoding="utf-8-sig")
for tp in ("dn", "hcm", "hn"):
    N = L.nap(tp); kh = N["khoang"][L.TP_CFG[tp]["khoang"]]
    if tp != "dn":
        q = KT[(KT.mo_hinh == G.MO_HINH[tp]) & (KT.muc == 90) & (KT.cach == "tập khóa")].q.iloc[0].split("/")
        ok = abs(kh[0] - float(q[0])) < 5e-5 and abs(kh[1] - float(q[1])) < 5e-5
        ghi(f"{tp} hằng số", "khoang.json (md5 khớp MANIFEST khi nạp) = khoang_tp.csv", ok, f"q {kh[0]:+.4f}/{kh[1]:+.4f}")
    ds = G.doc_danh_sach(tp).iloc[0]
    nhap = dict(quan=ds.get("quan"), phuong=ds.get("phuong"), phuong_khoa=ds.get("phuong_khoa"), duong=ds.get("ten"), loai="Nhà", dien_tich=80.0, mat_tien=None,
                do_rong_duong=None, so_tang=None, phong_ngu=None, phong_tam=None, huong=None, thang=G.THANG[-1], tieu_de="", mo_ta=B.CHU_LA[9])
    try:
        k = G.du_doan(nhap, tp)
        if k.get("tu_choi"): ghi(f"{tp} một tin", "khoang_90 = exp(y + q)", False, f"từ chối: {k['tu_choi']}"); continue
        lo, hi = k["khoang_90"]; e = max(abs(lo - np.exp(k["y"] + kh[0])), abs(hi - np.exp(k["y"] + kh[1])))
        ghi(f"{tp} một tin", "khoang_90 = exp(y + q), giá đoán trong khoảng", e <= 1e-9 and lo < k["gia_m2"] < hi, f"giá {k['gia_m2']:.1f}, khoảng {lo:.1f}–{hi:.1f} triệu/m²; lệch {e:.1e}")
    except Exception as ex:
        ghi(f"{tp} một tin", "khoang_90 = exp(y + q)", False, f"{type(ex).__name__}: {str(ex)[:200]}")
t0 = time.time(); A = B.chay_app()
for r in A: ghi(r.get("phep", r.get("muc", "app")), r.get("khoi", r.get("noi_dung", "")), r.get("dat"), str(r.get("ghi_chu", "")))
from streamlit.testing.v1 import AppTest
for tp in ("dn", "hcm", "hn"):
    at = AppTest.from_file(str(Path(__file__).resolve().parent / "app.py"), default_timeout=600); at.run()
    at.radio(key="tp_a").set_value(tp).run(); at.text_area[0].set_value(B.CHU_LA[9]); [b for b in at.button if "Định giá" in b.label][0].click().run()
    m = [x for x in at.metric if x.label.startswith("Khoảng 90%")]; cap = " ".join(c.value for c in at.caption)
    cau = G.mo_ta_khoang(tp); ok = len(m) == 1 and m[0].label == "Khoảng 90% (giá/m²)" and cau in cap and not at.exception
    ok = ok and "giá rao của khoảng 9/10 tin" in cau and not any(G.LOI_APP in e.value for e in at.error)   # điểm 410: câu chung, không còn cách tính trên màn
    ghi(f"app {tp} khoảng", "màn Định giá hiện khoảng 90% và câu giải thích", ok, (m[0].value if m else "không có ô khoảng") + " | " + cau[:120])
pd.DataFrame(R).to_csv(ROOT / "results/w4/poc/kiem_khoang.csv", index=False, encoding="utf-8-sig")
say(f"Kết quả: {sum(r['dat'] for r in R)}/{len(R)} mục đạt ({time.time() - t0:.0f} giây cho app)")
LOG.close()
