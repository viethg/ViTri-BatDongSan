# Tổng hợp kết quả chấm tập khóa (decision_log điểm 395, mục 5–10). Chỉ đọc csv của cham_tap_khoa.py: results/w4/mo/ (tập khóa) và results/w4/thu/ (phần CV, chạy thử 5 fold).
# Ghi results/w4/tap_khoa/ (vào git):
#   chi_so_ktc.csv (5): mọi chỉ số, mọi mục và cặp liền kề, KTC bootstrap 1.000 lần seed 42 theo nhóm đơn vị (chung cư: nhóm dự án);
#   cv_canh_khoa.csv (6): phần CV đặt cạnh tập khóa cho từng mục; phan_ra.csv (7); khoang_T0_U0.csv (8); theo_phuong.csv (9); v8_loai_hinh.csv (10);
#   TOM_TAT.md: bảng chính ba khu vực.
# Chạy: python src/w4/tong_hop_tap_khoa.py
import sys
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import ROOT

MO, THU, OUT = ROOT / "results/w4/mo", ROOT / "results/w4/thu", ROOT / "results/w4/tap_khoa"; OUT.mkdir(parents=True, exist_ok=True)
PHAN = ["nd", "cc", "hcm", "hn"]; CUOI = {"nhà đất": "v8", "chung cư": "c3", "TP. HCM": "h8s", "Hà Nội": "hn_7e"}
doc = lambda d, f: pd.read_csv(d / f, encoding="utf-8-sig") if (d / f).exists() else None
def gom(d, duoi):
    xs = [doc(d, f"cham_{p}{duoi}.csv") for p in PHAN]; xs = [x for x in xs if x is not None]
    return pd.concat(xs, ignore_index=True) if xs else pd.DataFrame()
K, C = gom(MO, ""), gom(THU, "")
for x in (K, C): x["nhom"] = x["nhom"].fillna("")
# (5)
K.to_csv(OUT / "chi_so_ktc.csv", index=False, encoding="utf-8-sig")
# (6)
CS = ["R2", "MdAPE", "MAE", "MdAE", "RMSE", "MdPE", "duoi10", "duoi20", "RMSE_log"]
khoa_ = ["tap", "nhom", "mo_hinh"]
def rut(x, hau):
    cols = ["n"] + [c for k in CS for c in (k, f"{k}_lo", f"{k}_hi")]
    return x[khoa_ + cols].rename(columns={c: f"{c}_{hau}" for c in cols})
CK = rut(C, "cv").merge(rut(K, "khoa"), on=khoa_, how="outer")
thu_tu = {k: i for i, k in enumerate(pd.concat([K, C])[khoa_].drop_duplicates().apply(tuple, axis=1))}          # thứ tự như bảng chấm
vung = {"nhà đất": 0, "chung cư": 1, "TP. HCM": 2, "Hà Nội": 3}
CK = CK.assign(_v=CK.tap.map(vung), _t=CK[khoa_].apply(tuple, axis=1).map(thu_tu)).sort_values(["_v", "_t"]).drop(columns=["_v", "_t"]).reset_index(drop=True)
CK.to_csv(OUT / "cv_canh_khoa.csv", index=False, encoding="utf-8-sig")
# (7)
PK, PC = gom(MO, "_phan_ra"), gom(THU, "_phan_ra")
pr = PK.merge(PC, on=["tap", "mo_hinh"], how="left", suffixes=("_khoa", "_cv"))
pr.to_csv(OUT / "phan_ra.csv", index=False, encoding="utf-8-sig")
# (8)
kk, kc = doc(MO, "cham_nd_khoang_T0_U0.csv"), doc(THU, "cham_nd_khoang_T0_U0.csv")
if kk is not None:
    kk.merge(kc, on=["mo_hinh", "bien_the", "muc"], how="left", suffixes=("_khoa", "_cv")).to_csv(OUT / "khoang_T0_U0.csv", index=False, encoding="utf-8-sig")
# (9)
TP = gom(MO, "_theo_phuong")
if len(TP): TP.to_csv(OUT / "theo_phuong.csv", index=False, encoding="utf-8-sig")
# (10)
v8l = CK[(CK.tap == "nhà đất") & (CK.mo_hinh == "v8") & CK.nhom.str.startswith("loại:")]
v8l.to_csv(OUT / "v8_loai_hinh.csv", index=False, encoding="utf-8-sig")

# ---- TOM_TAT.md ----
vn = lambda x, k=4: "" if pd.isna(x) else f"{x:,.{k}f}".replace(",", "_").replace(".", ",").replace("_", ".").replace("-", "−")
def o(r, c, h, k=4): return f"{vn(r[f'{c}_{h}'], k)} [{vn(r[f'{c}_lo_{h}'], k)}; {vn(r[f'{c}_hi_{h}'], k)}]"
md = "# Kết quả tập khóa (tuần 6), đặt cạnh phần CV\n\nTạo bởi `src/w4/tong_hop_tap_khoa.py`. CV: chạy thử 5 fold (fold s42; chung cư: fold dự án). KTC 95% bootstrap 1.000 lần, seed 42, theo nhóm đơn vị (chung cư: nhóm dự án). Bậc cuối in đậm.\n\n"
md += "| Khu vực | Mục | n CV / khóa | R² CV | R² tập khóa | MdAPE CV (%) | MdAPE tập khóa (%) |\n|---|---|---|---|---|---|---|\n"
for _, r in CK[CK.nhom == ""].iterrows():
    ten = f"**{r.mo_hinh}**" if CUOI.get(r.tap) == r.mo_hinh else r.mo_hinh
    md += f"| {r.tap} | {ten} | {vn(r.n_cv, 0)} / {vn(r.n_khoa, 0)} | {o(r, 'R2', 'cv')} | {o(r, 'R2', 'khoa')} | {o(r, 'MdAPE', 'cv', 2)} | {o(r, 'MdAPE', 'khoa', 2)} |\n"
if kk is not None:
    md += "\n## Khoảng dự đoán T0/U0 (nhà đất)\n\n| Mô hình | Biến thể | Mức | Độ phủ CV | Độ phủ tập khóa | Độ rộng trung vị CV / khóa (% giá) |\n|---|---|---|---|---|---|\n"
    for _, r in kk.merge(kc, on=["mo_hinh", "bien_the", "muc"], how="left", suffixes=("_khoa", "_cv")).iterrows():
        md += (f"| {r.mo_hinh} | {r.bien_the} | {r.muc}% | {vn(100 * r.phu_cv, 1)}% | {vn(100 * r.phu_khoa, 1)}% [{vn(100 * r.phu_lo_khoa, 1)}; {vn(100 * r.phu_hi_khoa, 1)}] | "
               f"{vn(r.do_rong_tv_pct_cv, 1)} / {vn(r.do_rong_tv_pct_khoa, 1)} |\n")
if len(pr):
    md += "\n## Phân rã sai số: phần giữa đơn vị (G*)\n\n| Khu vực | Mô hình | CV | Tập khóa [KTC] |\n|---|---|---|---|\n"
    for _, r in pr.iterrows():
        md += f"| {r.tap} | {r.mo_hinh} | {vn(100 * r.ti_le_giua_cv, 1)}% | {vn(100 * r.ti_le_giua_khoa, 1)}% [{vn(100 * r.ti_le_giua_lo_khoa, 1)}; {vn(100 * r.ti_le_giua_hi_khoa, 1)}] |\n"
(OUT / "TOM_TAT.md").write_text(md, encoding="utf-8")
print(md)
