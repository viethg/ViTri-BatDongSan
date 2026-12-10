# vin2_d mục 2: phân tích sai số c3 trên (ii) (dự đoán results/vin2/d_oof/c3__ii.parquet).
#   python src/vin2/d_sai_so.py → results/vin2/d_sai_so_c3.csv, d_sai_so_toa.csv; log_d.txt
# Đóng góp của nhóm = tổng APE của nhóm / tổng APE toàn tập (%); "vượt" = đóng góp − tỉ lệ số tin (điểm %); xếp 10 dòng vượt lớn nhất.
import numpy as np, pandas as pd
import d_chung as D
say = D.Log("log_d.txt"); say("\n===== d_sai_so.py (mục 2) =====")
S = pd.read_parquet("data/processed/df_scope_vin.parquet", columns=["id", "phan_khu", "tinh", "dai_do_thi", "area", "published_at"]).set_index("id")
BOC = pd.read_parquet(D.OUT / "d_boc.parquet").set_index("id")
def bang(tap):
    o = pd.read_parquet(D.OUT / "d_oof" / f"c3__{tap}.parquet")
    o = o.join(S, on="id").join(BOC[["toa", "cum_toa"]], on="id")
    o["e"] = np.exp(o.pred - o.y) - 1; o["ape"] = o.e.abs(); o["r"] = o.y - o.pred
    return o
o = bang("ii"); tong = o.ape.sum(); n = len(o)
o["co_toa"] = np.where(o.toa.notna(), "có tòa", np.where(o.cum_toa.notna(), "chỉ có cụm tòa", "không tòa"))
o["nhom_dt"] = pd.cut(o.area, [0, 45, 60, 80, 100, np.inf], right=False, labels=["<45", "45–60", "60–80", "80–100", "≥100"]).astype(str)
o["ngu_phan_vi_gia_doan"] = pd.qcut(np.exp(o.pred), 5, labels=["Q1 (thấp)", "Q2", "Q3", "Q4", "Q5 (cao)"]).astype(str)
o["thang"] = o.published_at.dt.strftime("%m/%Y")
rows = [dict(chieu="(tất cả)", nhom="", n=n, ty_le_tin=100.0, MdAPE=o.ape.median() * 100, MdPE=o.e.median() * 100, dong_gop=100.0)]
for chieu, col, nmin in [("phân khu", "phan_khu", 30), ("tỉnh", "tinh", 1), ("tòa", "co_toa", 1), ("diện tích m²", "nhom_dt", 1),
                         ("ngũ phân vị giá đoán", "ngu_phan_vi_gia_doan", 1), ("tháng", "thang", 1)]:
    for g, d in o.groupby(col):
        if len(d) < nmin: continue
        rows.append(dict(chieu=chieu, nhom=g, n=len(d), ty_le_tin=len(d) / n * 100, MdAPE=d.ape.median() * 100, MdPE=d.e.median() * 100,
                         dong_gop=d.ape.sum() / tong * 100))
    if chieu == "phân khu":
        d = o[o.phan_khu.map(o.phan_khu.value_counts()) < 30]
        rows.append(dict(chieu=chieu, nhom=f"(gộp {d.phan_khu.nunique()} phân khu < 30 tin)", n=len(d), ty_le_tin=len(d) / n * 100, MdAPE=d.ape.median() * 100,
                         MdPE=d.e.median() * 100, dong_gop=d.ape.sum() / tong * 100))
T = pd.DataFrame(rows); T["vuot"] = T.dong_gop - T.ty_le_tin
MA = pd.read_csv("data/labels/vin/ban_do_ten.csv", encoding="utf-8-sig").drop_duplicates("phan_khu").set_index("phan_khu")   # mã PK/ĐT cho báo cáo (không ghi tên thật)
T.insert(2, "ma", [f"{MA.ma_phan_khu.get(g, '?')} ({MA.ma_dai_do_thi.get(g, '?')})" if c == "phân khu" and g in MA.index else "" for c, g in zip(T.chieu, T.nhom)])
T.round(3).to_csv(D.OUT / "d_sai_so_c3.csv", index=False, encoding="utf-8-sig")
say(f"  {len(T)} dòng → results/vin2/d_sai_so_c3.csv. Toàn tập: n {n:,}, MdAPE {rows[0]['MdAPE']:.2f}%, MdPE {rows[0]['MdPE']:+.2f}%")
say("  10 dòng 'vượt' lớn nhất (đóng góp tổng APE − tỉ lệ số tin):")
for r in T.iloc[1:].sort_values("vuot", ascending=False).head(10).itertuples():
    say(f"    [{r.chieu}] {(r.ma or str(r.nhom))[:40]:40s} n {r.n:5,} ({r.ty_le_tin:4.1f}% tin) | MdAPE {r.MdAPE:5.2f}% | MdPE {r.MdPE:+6.2f}% | đóng góp {r.dong_gop:5.1f}% (vượt {r.vuot:+.1f})")
# tỉ lệ phương sai phần dư nằm giữa các tòa trong cùng phân khu (tin có tòa cụ thể)
def giua_toa(o, ten):
    d = o[o.toa.notna()].copy(); d = d[d.phan_khu.map(d.groupby("phan_khu").toa.nunique()) >= 2]
    ssb = ssw = 0.0; dfb = dfw = 0; npk = 0
    for _, g in d.groupby("phan_khu"):
        npk += 1; m = g.r.mean(); gm = g.groupby("toa").r.agg(["mean", "count", "var"])
        ssb += (gm["count"] * (gm["mean"] - m) ** 2).sum(); ssw += ((g.r - g.groupby("toa").r.transform("mean")) ** 2).sum()
        dfb += len(gm) - 1; dfw += len(g) - len(gm)
    sst = ssb + ssw; msw = ssw / dfw
    r = dict(tap=ten, so_tin=len(d), so_phan_khu=npk, so_toa=d.groupby(["phan_khu", "toa"]).ngroups, ty_le_giua_toa=ssb / sst * 100,
             ty_le_giua_toa_hieu_chinh=max(0.0, (ssb - dfb * msw) / (sst + msw)) * 100)
    say(f"  [{ten}] phần dư ln(ppm) của {r['so_tin']:,} tin có tòa ({r['so_toa']} tòa, {npk} phân khu có ≥ 2 tòa): phần nằm giữa các tòa trong phân khu "
        f"{r['ty_le_giua_toa']:.1f}% (hiệu chỉnh cỡ nhóm nhỏ, kiểu ω²: {r['ty_le_giua_toa_hieu_chinh']:.1f}%)")
    return r
pd.DataFrame([giua_toa(o, "(ii)"), giua_toa(bang("i_sua"), "(i) sửa — mô tả")]).round(3).to_csv(D.OUT / "d_sai_so_toa.csv", index=False, encoding="utf-8-sig")
