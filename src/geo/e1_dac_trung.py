"""geo_e — đặc trưng giá đất nhà nước (QĐ 59/2024) cho từng tin, phần CV nhà đất Đà Nẵng.
Chạy từ thư mục gốc:  python src/geo/e1_dac_trung.py
Vào: data/processed/df_scope_p1.parquet (street_name, district_name), results/geo/b1_khop_ten.csv (QĐ 59),
     results/geo/b1_khop_ten_qd45.csv (QĐ 45, chỉ cho dòng phụ).
Ra:  results/geo/e_dac_trung.parquet: scope_row, id, ln_gia_nn (ln triệu đ/m², VT1), nn_nhieu_doan (0/1, trống nếu không khớp),
     nn_kieu (chinh_xac | gan_dung | khong), ln_gia_nn45 (QĐ 45, trống nếu không khớp).
Khóa gắn: đúng như B1 — norm_key(tên đường) + phụ lục theo quận cũ (Hòa Vang → PL II, quận → PL I).
Tin của tập kiểm tra cuối: để trống hết (chỉ tính cho tap == "cv").
"""
import sys, os
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from street_norm import norm_key
from eval_lib import load_p1

RA = "results/geo/e_dac_trung.parquet"

def main():
    b = load_p1()
    d = pd.read_parquet("data/processed/df_scope_p1.parquet", columns=["id", "street_name", "district_name"])
    d = d.loc[b.scope_row.values]
    assert (d.id.values == b.id.values).all()
    key = d.street_name.map(norm_key).values
    pl = np.where(d.district_name.values == "Hòa Vang", "II", "I")
    out = pd.DataFrame({"scope_row": b.scope_row.values, "id": b.id.values, "pl": pl, "key": key, "tap": b.tap.values})
    k59 = pd.read_csv("results/geo/b1_khop_ten.csv")[["pl", "key", "kieu", "gia_vt1", "nhieu_doan"]]
    k45 = pd.read_csv("results/geo/b1_khop_ten_qd45.csv")[["pl", "key", "gia_vt1"]].rename(columns={"gia_vt1": "gia45"})
    out = out.merge(k59, on=["pl", "key"], how="left").merge(k45, on=["pl", "key"], how="left")
    assert len(out) == len(b) and (out.scope_row.values == b.scope_row.values).all()
    co = out.gia_vt1.notna() & (out.tap == "cv")
    out["ln_gia_nn"] = np.where(co, np.log(out.gia_vt1), np.nan)
    out["nn_nhieu_doan"] = np.where(co, out.nhieu_doan.astype(float), np.nan)
    out["nn_kieu"] = np.where(~co, "khong", np.where(out.kieu == "chinh_xac", "chinh_xac", "gan_dung"))
    out["ln_gia_nn45"] = np.where(out.gia45.notna() & (out.tap == "cv"), np.log(out.gia45), np.nan)
    out = out[["scope_row", "id", "ln_gia_nn", "nn_nhieu_doan", "nn_kieu", "ln_gia_nn45"]]
    tmp = RA + ".tmp"; out.to_parquet(tmp, index=False); os.replace(tmp, RA)
    cv = (b.tap == "cv").values
    print("tin CV:", int(cv.sum()), "| co ln_gia_nn:", int(out.ln_gia_nn.notna().sum()),
          f"({100 * out.ln_gia_nn.notna().sum() / cv.sum():.1f}%)", "| kieu:", out.nn_kieu[cv].value_counts().to_dict(),
          "| co QD45:", int(out.ln_gia_nn45.notna().sum()), "| co ca hai:", int((out.ln_gia_nn.notna() & out.ln_gia_nn45.notna()).sum()))
    y = b.y.values
    m = cv & out.ln_gia_nn.notna().values
    print("tuong quan ln(gia/m2) vs ln_gia_nn tren tin khop:", round(np.corrcoef(y[m], out.ln_gia_nn.values[m])[0, 1], 3))

if __name__ == "__main__":
    main()
