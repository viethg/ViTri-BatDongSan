# w5 Đợt 2, mục 1: biến. Giao việc docs/giao_viec/20261205_w5_c2a.md mục 1; decision_log.md điểm 436. Không gọi LLM.
# (a) độ phủ 6 đặc điểm regex cấp tin — CHỈ phần kham_pha; (b) chủ đầu tư (B3) + V (D1); (c) loại hình theo dự án (P1, P3, P5; P2 đếm) —
# văn bản (tiêu đề + mô tả) và tên dự án của kham_pha + kiem_chung, KHÔNG đọc giá của kiem_chung; (d) khu lớn (B5).
# Chạy: python src/w5/c2a_bien.py → results/w5/c2a_bien_du_an.csv, results/w5/c2a_loai_hinh_du_an.csv, results/w5/c2a_do_phu.csv, results/w5/log_c2a_bien.txt
import re, sys, time
from pathlib import Path
import numpy as np, pandas as pd
import pyarrow.parquet as pq
sys.path.insert(0, "src/w5")
import do_dot1_lib as L

F_CDT, F_KHU = Path("data/labels/w5/chu_dau_tu_top200.csv"), Path("data/labels/w5/khu_du_an.csv")
F_BD, F_LH, F_PHU, F_LOG = Path("results/w5/c2a_bien_du_an.csv"), Path("results/w5/c2a_loai_hinh_du_an.csv"), Path("results/w5/c2a_do_phu.csv"), Path("results/w5/log_c2a_bien.txt")
PHAN_DUOC = ["kham_pha", "kiem_chung"]   # không đọc giu_lai
NGUONG_TL = 0.30
RE_LH = {   # loại hình theo giao việc mục 1c
    "noxh": re.compile(r"nhà ở xã hội|noxh|nhà xã hội"),
    "tap_the": re.compile(r"khu tập thể|nhà tập thể|chung cư tập thể|\bktt\b|chung cư cũ"),
    "nam50": re.compile(r"condotel|officetel|sở hữu 50 năm|hđmb 50 năm|thương mại dịch vụ"),
    "tdc": re.compile(r"tái định cư"),   # P2: chỉ đếm
}
RE_LOAI_TAP_THE = re.compile(r"tập thể dục|tập thể thao|tập thể hình")   # lỗi đã thấy ở 1b
# Tên dự án trong dữ liệu KHÔNG DẤU → từ khóa không dấu cho tên (giao việc 20261205_w5_c2b mục 1.1; decision_log điểm 437). Văn bản tin giữ RE_LH.
RE_TEN = {
    "noxh": re.compile(r"nha o xa hoi|noxh|nha xa hoi|nha o cho cong nhan"),
    "tap_the": re.compile(r"khu tap the|nha tap the|chung cu tap the|\bktt\b|chung cu cu"),
    "nam50": re.compile(r"condotel|officetel|so huu 50 nam|hdmb 50 nam|thuong mai dich vu"),
    "tdc": re.compile(r"tai dinh cu"),
}
RE_TEN_LOAI_TAP_THE = re.compile(r"tap the duc|tap the thao|tap the hinh")

def main():
    LOG = open(F_LOG, "w", encoding="utf-8")
    def say(*a):
        s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
    t0 = time.time()
    say(f"===== w5 đợt 2 mục 1: biến ({time.strftime('%Y-%m-%d %H:%M')}) =====")
    assert L.md5(L.F_IN) == L.MD5_IN and L.md5(L.F_RX) == L.MD5_RX
    say(f"  nguồn: {L.F_IN.as_posix()} md5 {L.MD5_IN}; {L.F_RX.as_posix()} md5 {L.MD5_RX}; {F_CDT.as_posix()} md5 {L.md5(F_CDT)}; {F_KHU.as_posix()} md5 {L.md5(F_KHU)}; "
        f"{L.F_VT.as_posix()} md5 {L.md5(L.F_VT)}")
    say(f"  script md5 {L.md5(Path(__file__))}")
    # chỉ cột cấu trúc + văn bản; không đọc y/giá
    A = pq.read_table(L.F_IN, columns=["id", "tinh", "phan", "du_an", "name", "description"], filters=[("phan", "in", PHAN_DUOC)]).to_pandas()
    assert set(A.phan) <= set(PHAN_DUOC)
    n0 = len(A); A = A[A.du_an != ""].reset_index(drop=True); A["id"] = A.id.astype(str)
    say(f"  tin kham_pha + kiem_chung: {n0:,}; có dự án: {len(A):,} (loại {n0 - len(A):,} tin không có dự án)")

    # ---- (a) độ phủ — chỉ kham_pha ----
    RX = pd.read_parquet(L.F_RX, columns=["id", "noi_that", "so_hong", "nguoi_dang", "uu_dai", "chiet_khau_pct", "tinh_trang"]); RX["id"] = RX.id.astype(str)
    K = A[A.phan == "kham_pha"][["id", "tinh", "du_an"]].merge(RX, on="id", how="left", validate="one_to_one")
    say(f"\n--- (a) Độ phủ đặc điểm regex, phần kham_pha ({len(K):,} tin có dự án) ---")
    rows = []
    for c, kr in [("noi_that", "khong_ro"), ("so_hong", "khong_ro"), ("nguoi_dang", "khong_ro"), ("uu_dai", None), ("tinh_trang", "khong_ro")]:
        for t in L.TINH:
            x = K[K.tinh == t]; vc = x[c].value_counts()
            biet = x[x[c] != kr] if kr else x
            nda = int((biet.groupby("du_an")[c].nunique() >= 2).sum()) if kr else int((x.groupby("du_an")[c].nunique() >= 2).sum())
            rows.append(dict(bien=c, tinh=t, so_tin=len(x), ty_le_co_thong_tin=None if not kr else round(1 - vc.get(kr, 0) / len(x), 4),
                             phan_bo="; ".join(f"{k}: {v:,} ({v / len(x):.1%})" for k, v in vc.items()), so_du_an_ge2_muc=nda, so_du_an=x.du_an.nunique()))
            say(f"  {c:11s} {t:12s}: " + rows[-1]["phan_bo"] + f" | dự án có ≥ 2 mức (không tính khong_ro): {nda} / {x.du_an.nunique()}")
    for t in L.TINH:
        x = K[K.tinh == t]; n = int(x.chiet_khau_pct.notna().sum())
        rows.append(dict(bien="chiet_khau_pct", tinh=t, so_tin=len(x), ty_le_co_thong_tin=round(n / len(x), 4), phan_bo=f"trung vị {x.chiet_khau_pct.median():.1f}%",
                         so_du_an_ge2_muc=None, so_du_an=x.du_an.nunique()))
        say(f"  chiet_khau_pct {t:12s}: có số {n:,} tin ({n / len(x):.1%}), trung vị {x.chiet_khau_pct.median():.1f}%")
    pd.DataFrame(rows).to_csv(F_PHU, index=False, encoding="utf-8-sig")

    # ---- bảng dự án ----
    DA = A.groupby(["tinh", "du_an"]).agg(so_tin=("id", "size"), so_tin_kham_pha=("phan", lambda s: int((s == "kham_pha").sum()))).reset_index()
    DA = DA.sort_values(["tinh", "so_tin", "du_an"], ascending=[True, False, True]).reset_index(drop=True)
    DA["ma_du_an"] = [("HN" if t == "Hà Nội" else "HCM") + f"{i:04d}" for t, i in zip(DA.tinh, DA.groupby("tinh").cumcount() + 1)]
    say(f"\n  Dự án (kham_pha + kiem_chung): {len(DA):,} ({DA.groupby('tinh').size().to_dict()})")

    # ---- (b) chủ đầu tư + V ----
    C = pd.read_csv(F_CDT, encoding="utf-8-sig")
    C = C.assign(dung=C.do_tin_cay.isin(["cao", "vua"]) & (C.nhieu_cdt == 0) & C.quy_mo_cdt.isin(["lon", "vua", "nho"]))
    ma_cdt = {n: f"CDT{i:03d}" for i, n in enumerate(C.chu_dau_tu.value_counts().index, 1)}   # mã theo số dự án; không xuất tên
    C["ma_cdt"] = C.chu_dau_tu.map(ma_cdt)
    C["cdt_lon"] = np.where(C.dung, (C.quy_mo_cdt == "lon").astype(float), np.nan)
    say(f"\n--- (b) Chủ đầu tư: bảng {len(C)} dự án; dùng cho B3 (tin cậy cao/vừa, một chủ đầu tư, lớn/vừa/nhỏ): {int(C.dung.sum())} "
        f"(lớn {int((C.dung & (C.quy_mo_cdt == 'lon')).sum())}, vừa {int((C.dung & (C.quy_mo_cdt == 'vua')).sum())}, nhỏ {int((C.dung & (C.quy_mo_cdt == 'nho')).sum())}); "
        f"loại: tin cậy thấp {int((C.do_tin_cay == 'thap').sum())}, nhiều chủ đầu tư {int((C.nhieu_cdt == 1).sum())}, nhà nước / không rõ {int(C.quy_mo_cdt.isin(['nha_nuoc', 'khong_ro']).sum())} (có chồng lấn)")
    DA = DA.merge(C[["tinh", "du_an", "ma_cdt", "quy_mo_cdt", "do_tin_cay", "nhieu_cdt", "cdt_lon"]], on=["tinh", "du_an"], how="left", validate="one_to_one")
    KH = pd.read_csv(F_KHU, encoding="utf-8-sig").groupby(["tinh", "du_an"]).agg(khu=("khu", "first"), ty_le_la_V=("ty_le_la_V", "max")).reset_index()
    so_da_khu = KH.groupby(["tinh", "khu"]).du_an.nunique().rename("so_du_an_khu").reset_index()
    KH = KH.merge(so_da_khu, on=["tinh", "khu"])
    DA = DA.merge(KH, on=["tinh", "du_an"], how="left", validate="one_to_one"); assert DA.khu.notna().all()
    DA["la_V"] = (DA.ty_le_la_V >= 0.5).astype(int)
    # (d) khu lớn
    DA["dai_do_thi"] = (DA.so_du_an_khu >= 3).astype(int)
    VT = L.nap_vt()[["tinh", "du_an", "toa_do_chinh_xac", "dien_tich_vung_khop_km2"]]
    DA = DA.merge(VT, on=["tinh", "du_an"], how="left", validate="one_to_one")
    for t in L.TINH:
        d = DA[DA.tinh == t]; b3 = d[d.cdt_lon.notna()]
        say(f"  {t:12s}: B3 dùng được {len(b3)} dự án ({int(b3.so_tin.sum()):,} tin; lớn {int((b3.cdt_lon == 1).sum())}, vừa/nhỏ {int((b3.cdt_lon == 0).sum())}); "
            f"V {int(d.la_V.sum())} dự án ({int(d.so_tin[d.la_V == 1].sum()):,} tin), trong đó có trong B3 {int(((d.la_V == 1) & d.cdt_lon.notna()).sum())}")
    say(f"\n--- (d) Khu lớn ---")
    for t in L.TINH:
        d = DA[DA.tinh == t]; v = d[(d.toa_do_chinh_xac == 1) & (d.dien_tich_vung_khop_km2 > 0)]
        say(f"  {t:12s}: dai_do_thi (khu ≥ 3 dự án) {int(d.dai_do_thi.sum())} / {len(d)} dự án ({int(d.so_tin[d.dai_do_thi == 1].sum()):,} tin); "
            f"vùng khớp OSM > 0 và tọa độ chính xác: {len(v)} dự án, diện tích trung vị {v.dien_tich_vung_khop_km2.median():.4f} km², "
            f"phân vị 10/90: {v.dien_tich_vung_khop_km2.quantile(.1):.4f} / {v.dien_tich_vung_khop_km2.quantile(.9):.4f}")
    v = DA[(DA.toa_do_chinh_xac == 1) & (DA.dien_tich_vung_khop_km2 > 0)]
    say(f"  tương quan log diện tích vùng với dai_do_thi (dự án có vùng): {np.corrcoef(np.log(v.dien_tich_vung_khop_km2), v.dai_do_thi)[0, 1]:.3f}")

    # ---- (c) loại hình theo dự án ----
    say(f"\n--- (c) Loại hình theo dự án (tên dự án khớp, hoặc ≥ {NGUONG_TL:.0%} tin khớp trong tiêu đề + mô tả; kham_pha + kiem_chung, chỉ văn bản) ---")
    txt = (A.name.fillna("") + " \n " + A.description.fillna("")).str.lower()
    txt_tt = txt.str.replace(RE_LOAI_TAP_THE, " ", regex=True)
    so_tin_loai_tap_the = int(txt.str.contains(RE_LOAI_TAP_THE).sum())
    lh_rows = []
    for lh, rx in RE_LH.items():
        t_ = txt_tt if lh == "tap_the" else txt
        A["k_" + lh] = t_.str.contains(rx)
        # từ khóa nào khớp (để soát)
        g = A.groupby(["tinh", "du_an"])["k_" + lh].agg(["sum", "mean"]).reset_index().rename(columns={"sum": "so_tin_khop", "mean": "ty_le_khop"})
        DA = DA.merge(g, on=["tinh", "du_an"], how="left")
        ten = DA.du_an.str.lower()
        ten_khop = ten.str.contains(rx) | ten.str.contains(RE_TEN[lh])   # tên có dấu (nếu có) hoặc không dấu
        if lh == "tap_the": ten_khop &= ~(ten.str.contains(RE_LOAI_TAP_THE) | ten.str.contains(RE_TEN_LOAI_TAP_THE))
        co = ten_khop | (DA.ty_le_khop >= NGUONG_TL)
        DA[lh] = co.astype(int); DA["tl_" + lh] = DA.ty_le_khop.round(4)
        ly = np.where(ten_khop & (DA.ty_le_khop >= NGUONG_TL), "tên + tỉ lệ tin", np.where(ten_khop, "tên dự án", np.where(co, "tỉ lệ tin", "")))
        # từ khóa hay gặp nhất trong các tin khớp của dự án
        def tu_khoa(df):
            s = (txt_tt if lh == "tap_the" else txt)[df.index][df["k_" + lh]]
            if len(s) == 0: return ""
            vc = s.str.findall(rx).explode().value_counts()
            return "; ".join(f"{k}: {v}" for k, v in vc.head(3).items())
        tk = A.groupby(["tinh", "du_an"]).apply(tu_khoa, include_groups=False).rename("tu_khoa").reset_index()
        X = DA.assign(ly_do=ly).merge(tk, on=["tinh", "du_an"], how="left")
        cand = X[(X.so_tin_khop > 0) | ten_khop.values]
        for _, r in cand.iterrows():
            lh_rows.append(dict(loai=lh, tinh=r.tinh, ma_du_an=r.ma_du_an, du_an=r.du_an, so_tin=r.so_tin, so_tin_khop=int(r.so_tin_khop),
                                ty_le_khop=round(r.ty_le_khop, 4), co=int(r[lh]), ly_do=r.ly_do, tu_khoa_hay_gap=r.tu_khoa))
        DA = DA.drop(columns=["so_tin_khop", "ty_le_khop"])
        for t in L.TINH:
            d = DA[DA.tinh == t]
            say(f"  {lh:8s} {t:12s}: {int(d[lh].sum())} dự án có cờ ({int(d.so_tin[d[lh] == 1].sum()):,} tin; theo tên {int((ten_khop & (DA.tinh == t)).sum())}); "
                f"tin khớp từ khóa {int(A[A.tinh == t]['k_' + lh].sum()):,}; dự án có ≥ 1 tin khớp {int(((DA.tinh == t) & (DA['tl_' + lh] > 0)).sum())}")
    say(f"  (tin chứa 'tập thể dục/thao/hình' — đã bỏ trước khi khớp tập thể: {so_tin_loai_tap_the:,})")
    LH = pd.DataFrame(lh_rows).sort_values(["loai", "co", "tinh", "so_tin"], ascending=[True, False, True, False])
    LH.to_csv(F_LH, index=False, encoding="utf-8-sig")
    # nam50: dự án có cờ CHỈ nhờ "thương mại dịch vụ"
    x = LH[(LH.loai == "nam50") & (LH.co == 1)]
    chi_tmdv = x.tu_khoa_hay_gap.fillna("").map(lambda s: all(p.split(":")[0].strip() == "thương mại dịch vụ" for p in s.split(";") if p.strip()) and s != "")
    say(f"  nam50: {len(x)} dự án có cờ, trong đó {int(chi_tmdv.sum())} dự án mà 3 từ khóa hay gặp nhất chỉ là 'thương mại dịch vụ' (cần soát)")
    chong = DA[(DA[["noxh", "tap_the", "nam50"]].sum(axis=1) >= 2)]
    say(f"  dự án có ≥ 2 cờ loại hình: {len(chong)}")

    cols = ["tinh", "du_an", "ma_du_an", "so_tin", "so_tin_kham_pha", "ma_cdt", "quy_mo_cdt", "do_tin_cay", "nhieu_cdt", "cdt_lon", "la_V", "ty_le_la_V",
            "so_du_an_khu", "dai_do_thi", "noxh", "tl_noxh", "tap_the", "tl_tap_the", "nam50", "tl_nam50", "tdc", "tl_tdc"]
    DA[cols].to_csv(F_BD, index=False, encoding="utf-8-sig")
    say(f"\n  Ghi {F_BD.as_posix()} ({len(DA)} dòng) md5 {L.md5(F_BD)}; {F_LH.as_posix()} ({len(LH)} dòng) md5 {L.md5(F_LH)}; {F_PHU.as_posix()}; tổng {time.time() - t0:.0f} s")
    LOG.close()

if __name__ == "__main__":
    main()
