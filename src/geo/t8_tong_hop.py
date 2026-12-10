# geo_t T8: gom số chính vào results/geo/t_tom_tat.md (để viết báo cáo docs/giao_viec/geo_t_ket_qua.md). Không học, không dự đoán.
# Chạy: python src/geo/t8_tong_hop.py
import sys, os, time
sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd
import t_lib as T

L = [f"# geo_t — tóm tắt số (tự động, {time.strftime('%Y-%m-%d %H:%M:%S')})", ""]
f = lambda x, d=2: "" if pd.isna(x) else f"{x:+.{d}f}"
O = pd.read_csv(T.RES + "t_o.csv", dtype={"o": str})
L += ["## Ô tải", O[["o", "n_tin", "gb", "tai"]].to_markdown(index=False), ""]
if os.path.exists(T.RES + "t0_tai.csv"):
    L += [pd.read_csv(T.RES + "t0_tai.csv", dtype={"o": str}).to_markdown(index=False), ""]
if os.path.exists(T.RES + "t1_do_phu.csv"):
    d = pd.read_csv(T.RES + "t1_do_phu.csv")
    L += ["## Độ phủ khớp khối", d.assign(ti_le_khop=(d.ti_le_khop * 100).round(1), ti_le_chua_diem=(d.ti_le_chua_diem * 100).round(1)).to_markdown(index=False), ""]
if os.path.exists(T.RES + "t_bang.csv"):
    A = pd.read_csv(T.RES + "t_bang.csv")
    A["KTC_MdAPE"] = [f"[{f(a)}; {f(b)}]" for a, b in zip(A.dMdAPE_lo, A.dMdAPE_hi)]
    A["KTC_Holm"] = [f"[{f(a)}; {f(b)}]" if not pd.isna(a) else "" for a, b in zip(A.dMdAPE_lo_holm, A.dMdAPE_hi_holm)]
    A["KTC_R2"] = [f"[{f(a, 4)}; {f(b, 4)}]" for a, b in zip(A.dR2_lo, A.dR2_hi)]
    c = ["y", "seed", "n_cot", "MdAPE_nen", "dMdAPE", "KTC_MdAPE", "KTC_Holm", "dR2", "KTC_R2", "dPPE10", "n_vung_cai_thien", "tien_trieu_moi_can", "ket_luan"]
    L += ["## (a) CV + (b) bỏ-một-tỉnh", A[c].round(4).to_markdown(index=False), ""]
if os.path.exists(T.RES + "t_bo_mot_tinh.csv"):
    B = pd.read_csv(T.RES + "t_bo_mot_tinh.csv")
    L += ["## (b) cả gói theo vùng", B[B.y == "GOI"][["vung", "n", "MdAPE_nen", "dMdAPE", "dR2"]].round(3).to_markdown(index=False), ""]
if os.path.exists(T.RES + "t_mo_ta.csv"):
    Mt = pd.read_csv(T.RES + "t_mo_ta.csv")
    L += ["## Mô tả (seed 42)", Mt[["pham_vi", "n", "y", "dMdAPE", "dMdAPE_lo", "dMdAPE_hi", "dR2"]].round(3).to_markdown(index=False), ""]
L += ["## T9", str(T.doc_json(T.RES + "t9_ket_luan.json")), ""]
if os.path.exists(T.RES + "t9_kiem_tra.csv"):
    H = pd.read_csv(T.RES + "t9_kiem_tra.csv")
    L += [H[["pham_vi", "n", "phep", "MdAPE_c", "MdAPE_a", "dMdAPE", "dMdAPE_lo", "dMdAPE_hi", "dR2", "tien_trieu_moi_can"]].round(3).to_markdown(index=False), ""]
open(T.RES + "t_tom_tat.md", "w", encoding="utf-8").write("\n".join(L))
open(T.RES + "t8_xong.txt", "w", encoding="utf-8").write(time.strftime("%Y-%m-%d %H:%M:%S") + "\n")
print("T8 xong → results/geo/t_tom_tat.md")
