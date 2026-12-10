# vin2_d mục 1: sửa bóc tòa/tầng (dùng lại hàm của src/vin2/boc_toa_tang.py, không sửa file đó).
#   python src/vin2/d_boc.py → results/vin2/d_boc.parquet, d_boc_ty_le.csv, d_mau_kiem_toa_2.csv; log_d.txt
# Sửa so với vin2_a (giao việc mục 1):
#   (a) "S1"/"S2" ở Ocean Park, "S1"–"S4" ở Smart City không kèm số phân tòa → cột cum_toa, không phải toa
#       (giao việc ghi S2–S4 cho Smart City; S1 trần ở Smart City cùng bản chất nên cũng đưa vào cụm — ghi trong báo cáo).
#       Tòa có phân tòa (S2.17) → cum_toa lấy từ tiền tố (S2) để mã hóa theo cấp tòa → cụm → phân khu.
#   (b) "L81"/"Landmark 81" đứng sau "view/nhìn/hướng/ngắm" → bỏ.
#   (c) tầng 1–3: chỉ giữ khi chữ "tầng" đứng ngay trước số, hoặc nằm trong mã căn đầy đủ (có tòa).
import re
import numpy as np, pandas as pd
import d_chung as D
import boc_toa_tang as B
CUM = {"Vinhomes Ocean Park": {"S1", "S2"}, "Vinhomes Smart City": {"S1", "S2", "S3", "S4"}}
VIEW = re.compile(r"(?:view|nhìn|hướng|ngắm)[^.,;\n]{0,15}$")

def boc_d(name, desc, ddt):
    tt, md = B.NFC(name).lower(), B.NFC(desc).lower()
    cum_set = CUM.get(ddt, set())
    o = dict(toa=None, cum_toa=None, nguon_cum=None, tang=None, ma_can=None, nguon_tang=None, nhieu_can=0, bo_view_l81=0, bo_tang_thap=0,
             span_toa=None, span_tang=None, span_can=None)
    for phan, t in (("tieu_de", tt), ("mo_ta", md)):
        toa_all = B.tim_toa(t, ddt); toa, cum = [], []
        for ma, a, b in toa_all:
            if ma == "L81" and VIEW.search(t[max(0, a - 25):a]): o["bo_view_l81"] = 1; continue
            (cum if ma in cum_set else toa).append((ma, a, b))
        can = B.tim_can(t, toa)
        tang = []
        for so, a, b, lau in B.tim_tang(t):
            if so <= 3 and not re.match(r"tầng\s*\d", t[a:b]): o["bo_tang_thap"] = 1; continue
            tang.append((so, a, b))
        can_tang = [c for c in can if c[1] > 3 or not c[0].startswith("?-")]
        if any(c[1] <= 3 and c[0].startswith("?-") for c in can): o["bo_tang_thap"] = 1
        nhieu = phan == "mo_ta" and (len({x[0] for x in toa}) >= 3 or len({x[0] for x in can}) >= 3 or len({x[0] for x in tang}) >= 3)
        if nhieu: o["nhieu_can"] = 1; continue
        if o["toa"] is None and toa: o["toa"] = toa[0][0]; o["span_toa"] = (phan, toa[0][1], toa[0][2])
        if o["cum_toa"] is None and cum: o["cum_toa"] = cum[0][0]; o["nguon_cum"] = "tran"; o["span_cum"] = (phan, cum[0][1], cum[0][2])
        if o["ma_can"] is None and can:
            c = can[0]; o["ma_can"] = c[0]; o["span_can"] = (phan, c[2], c[3])
            if c[0].startswith("?-") and o["toa"]: o["ma_can"] = o["toa"] + c[0][1:]
        if o["tang"] is None:
            if tang: o["tang"] = tang[0][0]; o["span_tang"] = (phan, tang[0][1], tang[0][2]); o["nguon_tang"] = "chu_tang"
            elif can_tang: o["tang"] = can_tang[0][1]; o["span_tang"] = (phan, can_tang[0][2], can_tang[0][3]); o["nguon_tang"] = "ma_can"
    if o["toa"] and cum_set and "." in o["toa"] and o["toa"].split(".")[0] in cum_set:
        o["cum_toa"] = o["toa"].split(".")[0]; o["nguon_cum"] = "tien_to_toa"
    return o

if __name__ == "__main__":
    say = D.Log("log_d.txt"); say("\n===== d_boc.py (mục 1: sửa bóc tòa/tầng) =====")
    S = pd.read_parquet("data/processed/df_scope_vin.parquet", columns=["id", "name", "description", "dai_do_thi", "tap"])
    C = S[S.tap == "cv"].reset_index(drop=True)
    R = pd.DataFrame([boc_d(n, d, g) for n, d, g in zip(C["name"], C.description, C.dai_do_thi)]); R.insert(0, "id", C.id.values)
    R["ma_can_day_du"] = np.where(R.ma_can.notna() & ~R.ma_can.fillna("").str.startswith("?"), R.ma_can, None)
    A = pd.read_parquet("data/interim/vin2/a1_boc.parquet"); assert (A.id.values == R.id.values).all()
    R.drop(columns=[c for c in R.columns if c.startswith("span")]).to_parquet(D.OUT / "d_boc.parquet")
    def ty(Dd, Aa, ten):
        return dict(nhom=ten, n=len(Dd), toa_a=Aa.toa.notna().mean() * 100, toa_d=Dd.toa.notna().mean() * 100,
                    cum_hoac_toa_d=(Dd.toa.notna() | Dd.cum_toa.notna()).mean() * 100, cum_tran_d=(Dd.nguon_cum == "tran").mean() * 100,
                    tang_a=Aa.tang.notna().mean() * 100, tang_d=Dd.tang.notna().mean() * 100, ma_can_a=Aa.ma_can_day_du.notna().mean() * 100,
                    ma_can_d=Dd.ma_can_day_du.notna().mean() * 100, bo_view_l81=Dd.bo_view_l81.mean() * 100, bo_tang_thap=Dd.bo_tang_thap.mean() * 100)
    rows = [ty(R, A, "(tất cả)")] + [ty(R[C.dai_do_thi == g], A[C.dai_do_thi == g], g) for g in C.dai_do_thi.value_counts().index[:11]]
    T = pd.DataFrame(rows); T.round(2).to_csv(D.OUT / "d_boc_ty_le.csv", index=False, encoding="utf-8-sig")
    for r in rows:
        say(f"  {r['nhom']:28s} n {r['n']:6,} | tòa {r['toa_a']:5.1f}% → {r['toa_d']:5.1f}% (tòa hoặc cụm {r['cum_hoac_toa_d']:5.1f}%; cụm trần {r['cum_tran_d']:4.1f}%) | "
            f"tầng {r['tang_a']:4.1f}% → {r['tang_d']:4.1f}% | mã căn {r['ma_can_a']:4.1f}% → {r['ma_can_d']:4.1f}% | bỏ L81 sau 'view' {r['bo_view_l81']:4.1f}% | bỏ tầng thấp {r['bo_tang_thap']:4.1f}%")
    say(f"  Số tin có tầng 1–3: vin2_a {int(A.tang.isin([1, 2, 3]).sum())} → {int(R.tang.isin([1, 2, 3]).sum())}")
    # mẫu kiểm 2: 10 tin "T16" ở Grand Park + 10 tin có tòa ở Ocean Park 2 (seed 42), như mẫu vin2_a
    che = lambda s: re.sub(r"\d+(?:[.,]\d+)*\s*(?:tỷ|tỉ|ty\b|triệu|trieu|tr\b|tr/|đ\b|vnđ|vnd|usd)", "[giá]", re.sub(r"(?:\d[\s.]?){8,}", "[số]", s))
    def doan(i, sp):
        if not isinstance(sp, tuple): return ""
        phan, a, b = sp; t = B.NFC(C["name"].iat[i] if phan == "tieu_de" else C.description.iat[i]).lower()
        return f"[{phan}] " + che(t[max(0, a - 60):b + 60]).replace("\n", " ")
    rg = np.random.default_rng(D.SEED); out = []
    for loai, m in [("T16_grand_park", (C.dai_do_thi == "Vinhomes Grand Park").values & (R.toa == "T16").values),
                    ("ocean_park_2", (C.dai_do_thi == "Vinhomes Ocean Park 2").values & R.toa.notna().values)]:
        idx = np.flatnonzero(m); say(f"  mẫu {loai}: {len(idx)} tin đủ điều kiện")
        for i in np.sort(rg.choice(idx, min(10, len(idx)), replace=False)):
            out.append(dict(loai=loai, id=C.id.iat[i], dai_do_thi=C.dai_do_thi.iat[i], toa=R.toa.iat[i], doan_toa=doan(i, R.span_toa.iat[i]),
                            tang=R.tang.iat[i], doan_tang=doan(i, R.span_tang.iat[i])))
    pd.DataFrame(out).to_csv(D.OUT / "d_mau_kiem_toa_2.csv", index=False, encoding="utf-8-sig")
    say(f"  đã ghi results/vin2/d_boc.parquet, d_boc_ty_le.csv, d_mau_kiem_toa_2.csv ({len(out)} dòng)")
