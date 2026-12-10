# 7a, phép quyết định (decision_log điểm 312): v7a (OSM điều chế + hướng nhà đã gộp) so với v7. Quy tắc (a): KTC 95% của ΔR² nằm hẳn trên 0.
# Bước 0: v7 chạy lại bằng w4_7_lib phải khớp OOF đã lưu (w4_2b_D_txt), lệch ≤ 1e-9.
# Chạy SAU src/w4/w4_7a_osm_dieu_che.py: python src/w4/w4_7a_phep_thu.py → results/w4/w4_7a.csv, log_w4_7a.txt; OOF + registry.
import sys, time
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd
from eval_lib import bootstrap_p1, metrics, ROOT
from features import V6
import w4_7_lib as L

LOG = open(ROOT / "results/w4/log_w4_7a.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

D, V = L.nap(); cv = D.cv; y = D.y[cv]; bcv = D.b[cv].reset_index(drop=True)
t0 = time.time()
p7 = L.chay_lgb(D, V, D.b, V6)
luu = L.oof_luu(D, "w4_2b_D_txt")
lech = np.abs(p7[cv] - luu).max()
say(f"Bước 0: v7 chạy lại ({time.time() - t0:.0f} giây): R² {metrics(y, p7[cv])['R2']:.10f}; lệch lớn nhất so với OOF đã lưu {lech:.2e}")
assert lech <= 1e-9, "v7 không tái lập; dừng"

b7a, cols = L.ap_7a(D.b)
say(f"v7a: {len(cols)} cột bảng (v7: {len(V6)}); bỏ {L.CHO_CU}; 8 cột chợ/siêu thị mới: {[c for c in cols if c.startswith(('n_cho', 'kc_cho', 'n_sieu', 'kc_sieu'))]}; huong: {b7a.huong.nunique()} giá trị")
t0 = time.time()
pa = L.chay_lgb(D, V, b7a, cols)
r = D.save_run("w4_7a_v7a_sua", L.COL, pa, "7a (điểm 312, 320; sửa lỗi bỏ nhầm kc_cho_m, kc_cho_m_min): v7 + OSM điều chế (chợ tách, khử trùng, tổng tiện ích 10 nhóm) + hướng nhà gộp")
bs = bootstrap_p1(y, {"v7": luu, "v7a": pa[cv]}, bcv, "don_vi", base="v7").set_index("mô_hình").loc["v7a"]
m7, ma = metrics(y, luu), metrics(y, pa[cv]); dr = ma["R2"] - m7["R2"]
kl = "GIỮ → v7a là bậc nền của 7b" if bs.dR2_lo > 0 else ("làm kém → không giữ" if bs.dR2_hi < 0 else "không phân biệt được với 0 → không giữ")
pd.DataFrame([dict(phep="7a: v7a − v7", loai="QĐ", R2_nen=m7["R2"], R2=ma["R2"], dR2=dr, lo=bs.dR2_lo, hi=bs.dR2_hi,
                   MdAPE_nen=m7["MdAPE_pct"], MdAPE=ma["MdAPE_pct"], ket_luan=kl)]).to_csv(ROOT / "results/w4/w4_7a.csv", index=False, encoding="utf-8-sig")
say(f"7a ({time.time() - t0:.0f} giây): R² {m7['R2']:.4f} → {ma['R2']:.4f}; ΔR² {dr:+.4f} [{bs.dR2_lo:+.4f}; {bs.dR2_hi:+.4f}]; "
    f"MdAPE {m7['MdAPE_pct']:.2f}% → {ma['MdAPE_pct']:.2f}% → {kl}")
LOG.close()
