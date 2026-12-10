# TP. HCM: chấm regex trên 50 tin nhãn mù (docs/w4/SPEC_HCM.md bản 2 mục 4.2). Phép đo, không tính phép thử.
# Số đo: đọc đúng = regex khớp nhãn / cả hai có giá trị (mét lệch ≤ 0,1; số tầng chỉ tin không có lửng; số phòng khớp đúng), như T7.
# Cờ: precision = nhãn 1 / regex 1; recall = regex 1 / nhãn 1. Precision < 0,8 → sửa một lần, chấm trên 50 tin mới; vẫn không đạt → bỏ.
# Chạy: python src/w4/hcm_regex_cham.py → results/w4/hcm_regex_cham.csv, log_hcm_regex_cham.txt
import numpy as np, pandas as pd
N = pd.read_csv("data/labels/w4/hcm_regex_nhan50.csv")
T = pd.read_parquet("data/interim/hcm_tab_features.parquet").set_index("id").loc[N.id].reset_index()
LOG = open("results/w4/log_hcm_regex_cham.txt", "w", encoding="utf-8")
def say(s): print(s, flush=True); print(s, file=LOG, flush=True)
rows = []
for ten, nh, rc, tol, m in [("mặt tiền", "mat_tien_m", "re_frontage", 0.1, None), ("độ rộng đường", "duong_m", "re_road_width", 0.1, None),
                             ("số tầng (không lửng)", "so_tang", "re_floors", 0, N.co_lung == 0), ("phòng ngủ", "phong_ngu", "re_bedrooms", 0, None),
                             ("phòng WC", "phong_wc", "re_bathrooms", 0, None)]:
    mm = np.ones(len(N), bool) if m is None else m.values
    a, r = N[nh].values[mm].astype(float), T[rc].values[mm].astype(float)
    ca = ~np.isnan(a) & ~np.isnan(r)
    dung = (np.abs(a[ca] - r[ca]) <= tol + 1e-9).sum()
    rows.append(dict(loai="số đo", truong=ten, n_ca_hai=int(ca.sum()), precision=dung / max(ca.sum(), 1),
                     bo_sot=f"{int((~np.isnan(a) & np.isnan(r)).sum())}/{int((~np.isnan(a)).sum())}", doc_thua=f"{int((np.isnan(a) & ~np.isnan(r)).sum())}/{int(np.isnan(a).sum())}"))
    for i in np.flatnonzero(mm)[np.flatnonzero(ca)][np.abs(a[ca] - r[ca]) > tol + 1e-9]:
        say(f"  lệch {ten}: {N.id[i]} nhãn {N[nh][i]} regex {T[rc][i]}")
for c in [c for c in N.columns if c.startswith("co_") and c != "co_lung"]:
    a, r = N[c].values, T[c].values
    rows.append(dict(loai="cờ", truong=c, n_regex_1=int(r.sum()), n_nhan_1=int(a.sum()), precision=((a == 1) & (r == 1)).sum() / max(r.sum(), 1) if r.sum() else np.nan,
                     recall=((a == 1) & (r == 1)).sum() / max(a.sum(), 1) if a.sum() else np.nan))
    for i in np.flatnonzero((r == 1) & (a == 0)): say(f"  cờ {c} đọc thừa: {N.id[i]}")
R = pd.DataFrame(rows)
R["dat"] = np.where(R.precision.isna(), "không có tin regex = 1", np.where(R.precision >= 0.8, "đạt", "KHÔNG ĐẠT (< 0,8)"))
R.to_csv("results/w4/hcm_regex_cham.csv", index=False, encoding="utf-8-sig")
say("\n" + R.round(3).to_string(index=False))
LOG.close()
