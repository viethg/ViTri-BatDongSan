# vin2_d: chấm các ý so với c3 (luật đọc của giao việc mục 3).
#   python src/vin2/d_danh_gia.py d1 d2 ... d8 [d1pk] [gộp...]
# Giữ một ý nếu cận trên KTC 95% của Δ MdAPE (ý − c3) trên (ii) < 0 VÀ Δ trên (i) sửa cùng dấu (âm). p Holm tính trên 8 ý chính d1–d8.
# Ra: results/vin2/d_khai_pha.csv (Δ), results/vin2/d_chi_so.csv (đủ chỉ số mọi cấu hình × tập); log_d.txt
import sys
import numpy as np, pandas as pd
import d_chung as D
say = D.Log("log_d.txt")
MA = sys.argv[1:]; say(f"\n===== d_danh_gia.py {' '.join(MA)} =====")
PK = pd.read_parquet("data/processed/df_scope_vin.parquet", columns=["id", "phan_khu"]).set_index("id").phan_khu
def doc(ma, tap): return pd.read_parquet(D.OUT / "d_oof" / f"{ma}__{tap}.parquet")
c3 = {t: doc("c3", t) for t in ["ii", "i_sua"]}
ids_ii = set(c3["ii"].id)
def ba_tap(ma):
    a, b = doc(ma, "ii"), doc(ma, "i_sua")
    assert (a.id.values == c3["ii"].id.values).all() and (b.id.values == c3["i_sua"].id.values).all()
    k = b.id.isin(ids_ii).values
    return {"(ii)": a, "(i) sửa∩(ii)": b[k], "(i) sửa": b}
B3 = ba_tap("c3")
rows_cs, rows_d = [], []
for ma in ["c3"] + MA:
    T = ba_tap(ma)
    for ten, o in T.items():
        r = D.chi_so(o.y.values, o.pred.values, PK.reindex(o.id).values); rows_cs.append(dict(cau_hinh=ma, tap=ten, **r))
        if ma == "c3": say(f"  c3 {ten:14s} {D.fmt(r)}")
    if ma == "c3": continue
    d = {}
    for ten in ["(ii)", "(i) sửa"]:
        o, b = T[ten], B3[ten]
        d[ten] = D.so_cap(o.y.values, o.pred.values, b.pred.values, PK.reindex(o.id).values)
    rows_d.append(dict(y=ma, d_ii=d["(ii)"]["dMdAPE"], d_ii_lo=d["(ii)"]["d_lo"], d_ii_hi=d["(ii)"]["d_hi"], p_ii=d["(ii)"]["p"],
                       d_i=d["(i) sửa"]["dMdAPE"], d_i_lo=d["(i) sửa"]["d_lo"], d_i_hi=d["(i) sửa"]["d_hi"],
                       MdAPE_ii=rows_cs[-3]["MdAPE"], MdAPE_i_giao=rows_cs[-2]["MdAPE"], MdAPE_i=rows_cs[-1]["MdAPE"]))
Dd = pd.DataFrame(rows_d)
chinh = Dd.y.isin([f"d{k}" for k in range(1, 9)])
Dd["p_holm"] = np.nan
if chinh.sum(): Dd.loc[chinh, "p_holm"] = D.holm(Dd.p_ii[chinh].values) if chinh.sum() == 8 else np.nan
Dd["giu"] = (Dd.d_ii_hi < 0) & (Dd.d_i < 0)
for r in Dd.itertuples():
    say(f"  {r.y:12s} Δ(ii) {r.d_ii:+.2f} [{r.d_ii_lo:+.2f}; {r.d_ii_hi:+.2f}] p {r.p_ii:.3f} (Holm {r.p_holm:.3f}) | Δ(i) sửa {r.d_i:+.2f} [{r.d_i_lo:+.2f}; {r.d_i_hi:+.2f}] | "
        f"MdAPE (ii) {r.MdAPE_ii:.2f}%, (i)∩(ii) {r.MdAPE_i_giao:.2f}%, (i) {r.MdAPE_i:.2f}% → {'GIỮ' if r.giu else 'không giữ'}")
ten_f = "d_khai_pha" if not any("+" in m for m in MA) else "d_gop"
Dd.round(4).to_csv(D.OUT / f"{ten_f}.csv", index=False, encoding="utf-8-sig")
pd.DataFrame(rows_cs).round(4).to_csv(D.OUT / f"{ten_f}_chi_so.csv", index=False, encoding="utf-8-sig")
say(f"  → results/vin2/{ten_f}.csv, {ten_f}_chi_so.csv")
