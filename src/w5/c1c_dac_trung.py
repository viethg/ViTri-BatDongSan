# w5 Bước 1c (2): đặc trưng đọc từ mô tả cho đợt 1 (bảng cấp tin, CHỈ phần kham_pha) + độ đúng can_goc, view_dep trên 150 tin.
# Giao việc docs/giao_viec/20261204_w5_b1c.md mục 2; decision_log.md điểm 432. Không dùng giá. Không đọc kiem_chung, giu_lai.
# Chạy: python src/w5/c1c_dac_trung.py
#   → results/w5/c1c_do_dung_view_goc.csv, results/w5/c1c_do_phu.csv, data/processed/w5/c1c_dac_trung_kham_pha.parquet, results/w5/log_c1c.txt (ghi mới)
import hashlib, json, shutil, sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "src/w5")
import llm_prompt_dac_diem as LP
import c1b_do_dung as DD

F_IN, MD5_IN = Path("data/processed/w5/df_cc_b0b.parquet"), "a938b43155983dedacefe74d69b996a4"
F_RX, MD5_RX = Path("data/processed/w5/dac_diem_regex.parquet"), "ca9bb89a2267b4b5fe2590a587212988"
# Lần 1 (04/12 20:55): bản chụp dac_diem_llm_snap_1c.parquet (md5 1985392b…, chỉ Hà Nội; kết quả lưu *_lan1_chi_hn.*).
# Lần 2 (điểm 433): bản chụp phần kham_pha sau pha 1 của c1c_or_tra_phi.py (ưu tiên OpenRouter-DeepSeek > DeepSeek gọi thẳng > ernie).
F_LLM = Path("data/processed/w5/dac_diem_llm_kham_pha_or.parquet")
D_THU = Path("cache/w5/llm_thu_c1b")
CAU_HINH = ["D-cau-25", "D-full-25", "D-best-50", "O-ernie-5.5-flash-preview", "O-nemotron-3.5-lightning", "OR-deepseek-v4.1-flash@sail"]
F_THU = {"OR-deepseek-v4.1-flash@sail": Path("cache/w5/llm_or_tra_phi/thu_150.jsonl")}
F_DD, F_PHU = Path("results/w5/c1c_do_dung_view_goc.csv"), Path("results/w5/c1c_do_phu.csv")
F_OUT, F_LOG = Path("data/processed/w5/c1c_dac_trung_kham_pha.parquet"), Path("results/w5/log_c1c.txt")
NGUONG = 0.9

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def pr(nhan, doc):
    """nhan, doc: mảng 0/1. Trả (precision, n doc = 1, recall, n nhan = 1, khớp)."""
    nhan, doc = np.asarray(nhan, int), np.asarray(doc, int)
    n_p, n_r = doc.sum(), nhan.sum()
    return (round((nhan & doc).sum() / n_p, 3) if n_p else np.nan, int(n_p), round((nhan & doc).sum() / n_r, 3) if n_r else np.nan, int(n_r),
            round((nhan == doc).mean(), 3))

def main():
    LOG = open(F_LOG, "w", encoding="utf-8")
    def say(*a):
        s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
    say(f"===== w5 Bước 1c (2): đặc trưng đợt 1 + độ đúng can_goc, view_dep ({time.strftime('%Y-%m-%d %H:%M')}) =====")
    # ---------- bản chụp LLM ----------
    MD5_LLM = md5(F_LLM); assert md5(F_RX) == MD5_RX; assert md5(F_IN) == MD5_IN
    say(f"  LLM: {F_LLM.as_posix()} md5 {MD5_LLM} (bản chụp kham_pha sau pha 1, điểm 433); regex md5 {MD5_RX}; đầu vào md5 {MD5_IN}")

    # ---------- (a) độ đúng trên 150 tin: can_goc (regex) và view_dep (regex, từng cấu hình LLM) ----------
    N = DD.bang_nhan()
    N = N[N.nhieu_can != "co"].reset_index(drop=True)          # tin nhiều căn: không chấm cột của căn (như 1b)
    say(f"  150 tin, bỏ {150 - len(N)} tin NHIEU_CAN → {len(N)} tin chấm (ngẫu nhiên {int((N.nhom == 'ngau_nhien').sum())}, làm giàu {int((N.nhom == 'lam_giau').sum())})")
    vd = lambda v: np.isin(pd.Series(v).fillna("khong_ro").astype(str).str.lower().values, ["mat_nuoc", "cong_vien"]).astype(int)
    nhan_vd, nhan_goc = vd(N.view), (N.can_goc.fillna("").astype(str).str.lower() == "co").astype(int).values
    RXs = pd.read_parquet(F_RX, columns=["id", "view", "can_goc"]); RXs["id"] = RXs.id.astype(str)
    RXs = RXs.set_index("id").loc[N.id]
    nguon = {"regex": (vd(RXs.view.values), (RXs.can_goc.values == "co").astype(int))}
    for ma in CAU_HINH:
        R = [json.loads(l) for l in F_THU.get(ma, D_THU / f"{ma}.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        P = pd.DataFrame([{**LP.chuan_hoa_ket_qua(r), "id": str(r["id"])} for r in R]).drop_duplicates("id").set_index("id").reindex(N.id)
        nguon[ma] = (vd(P.view.values), (P.can_goc.fillna("khong_ro").values == "co").astype(int))
    rows = []
    for ma, (v, g) in nguon.items():
        for cot, nh, dd in [("view_dep", nhan_vd, v), ("can_goc", nhan_goc, g)]:
            for nhom, m in [("ngau_nhien", N.nhom.values == "ngau_nhien"), ("lam_giau", N.nhom.values == "lam_giau"), ("tat_ca", np.ones(len(N), bool))]:
                p, n_p, r, n_r, k = pr(nh[m], dd[m])
                rows.append(dict(cot=cot, nguon=ma, nhom=nhom, n_cham=int(m.sum()), precision=p, n_doc_gan=n_p, recall=r, n_nhan_gan=n_r, khop=k))
    DDv = pd.DataFrame(rows); DDv.to_csv(F_DD, index=False, encoding="utf-8-sig")
    say("\n--- Độ đúng trên 150 tin (luật điểm 432: chọn theo precision 150 tin, ngưỡng 0,9; nhóm ngẫu nhiên báo kèm) ---")
    say("  cột      nguồn                       | 150 tin: P (n gán) R (n nhãn) | ngẫu nhiên: P (n) R (n)")
    for _, r in DDv[DDv.nhom == "tat_ca"].iterrows():
        q = DDv[(DDv.cot == r.cot) & (DDv.nguon == r.nguon) & (DDv.nhom == "ngau_nhien")].iloc[0]
        say(f"  {r.cot:8s} {r.nguon:27s} | {r.precision} ({r.n_doc_gan}) {r.recall} ({r.n_nhan_gan}) | {q.precision} ({q.n_doc_gan}) {q.recall} ({q.n_nhan_gan})")
    t = DDv[DDv.nhom == "tat_ca"].set_index(["cot", "nguon"])
    p_goc_rx = t.loc[("can_goc", "regex"), "precision"]
    nguon_goc = "regex" if p_goc_rx >= NGUONG else "llm"
    p_vd_rx = t.loc[("view_dep", "regex"), "precision"]
    llm_dat = [m for m in CAU_HINH if t.loc[("view_dep", m), "precision"] >= NGUONG]
    if p_vd_rx >= NGUONG: a4_loai, nguon_vd = "quyết định", "regex"
    elif llm_dat: a4_loai, nguon_vd = "phụ", "llm"
    else: a4_loai, nguon_vd = "phụ (cảnh báo: không nguồn nào đạt 0,9)", "regex"
    say(f"\n  can_goc: regex precision 150 tin = {p_goc_rx} → nguồn dùng: {nguon_goc}")
    say(f"  view_dep: regex precision 150 tin = {p_vd_rx}; LLM đạt ≥ 0,9: {llm_dat} → A4 xếp '{a4_loai}'; nguồn đo: {nguon_vd}")
    if nguon_vd == "llm": say("    (nguồn LLM của phần kham_pha là ernie + DeepSeek D-cau-25; precision 150 tin của hai cấu hình này in ở bảng trên)")

    # ---------- (b) bảng đặc trưng cấp tin, phần kham_pha ----------
    A = pd.read_parquet(F_IN, columns=["id", "tinh", "phan", "du_an"])
    S = A[(A.phan == "kham_pha") & (A.du_an != "")].reset_index(drop=True); del A
    assert (S.phan == "kham_pha").all(); S["id"] = S.id.astype(str)
    RX = pd.read_parquet(F_RX, columns=["id", "view", "can_goc", "nhieu_can", "tang_so", "tang_nhom"]); RX["id"] = RX.id.astype(str)
    RX = RX.rename(columns={c: c + "_rx" for c in RX.columns if c != "id"})
    L = pd.read_parquet(F_LLM); L["id"] = L.id.astype(str)
    assert (L.phan == "kham_pha").all()
    L = L[["id", "tang_so", "tang_nhom", "view", "can_goc", "nhieu_can", "mo_hinh"]].rename(columns={c: c + "_llm" for c in ["tang_so", "tang_nhom", "view", "can_goc", "nhieu_can"]})
    S = S.merge(RX, on="id", how="left", validate="one_to_one").merge(L, on="id", how="left", validate="one_to_one")
    S["da_doc_llm"] = S.mo_hinh.notna().astype(int)
    S["la_deepseek"] = S.mo_hinh.isin(["deepseek-flash", "deepseek/deepseek-v4.1-flash-1017"]).astype(int)
    S["la_or"] = (S.mo_hinh == "deepseek/deepseek-v4.1-flash-1017").astype(int)
    S["nhieu_can"] = (S.nhieu_can_llm == "co").astype(int)          # chỉ cờ LLM (giao việc mục 2); tin không gửi LLM = 0
    S["tang_so"] = S.tang_so_llm                                      # LLM (ernie hoặc DeepSeek)
    S["tang_nhom"] = np.where(S.la_deepseek == 1, S.tang_nhom_llm.fillna("khong_ro"), np.where(S.da_doc_llm == 1, "thieu_ernie", "khong_ro"))
    S["can_goc"] = ((S.can_goc_rx == "co") if nguon_goc == "regex" else (S.can_goc_llm == "co")).astype(int)
    S["view_dep_rx"] = S.view_rx.isin(["mat_nuoc", "cong_vien"]).astype(int)
    S["view_dep_llm"] = S.view_llm.isin(["mat_nuoc", "cong_vien"]).astype(int)
    S["view_dep"] = S["view_dep_" + ("rx" if nguon_vd == "regex" else "llm")]
    S["view_mat_nuoc_llm"] = (S.view_llm == "mat_nuoc").astype(int); S["view_mat_nuoc_rx"] = (S.view_rx == "mat_nuoc").astype(int)
    S.attrs["nguon"] = dict(can_goc=nguon_goc, view_dep=nguon_vd, a4_loai=a4_loai)
    S.drop(columns=["phan"]).to_parquet(F_OUT, index=False)
    (F_OUT.with_suffix(".json")).write_text(json.dumps(dict(can_goc=nguon_goc, view_dep=nguon_vd, a4_loai=a4_loai, md5_llm=MD5_LLM, md5_regex=MD5_RX),
                                                       ensure_ascii=False, indent=1), encoding="utf-8")
    say(f"\n  Bảng cấp tin: {len(S):,} tin kham_pha có dự án; đã đọc LLM {int(S.da_doc_llm.sum()):,} (DeepSeek {int(S.la_deepseek.sum()):,}, trong đó qua OpenRouter {int(S.la_or.sum()):,}; ernie {int((S.da_doc_llm - S.la_deepseek).sum()):,}); "
        f"nhieu_can (LLM) {int(S.nhieu_can.sum()):,} → loại khỏi A1, A4, A5")
    say("  Bộ đọc theo tỉnh: " + str(S[S.da_doc_llm == 1].groupby(["tinh", "mo_hinh"]).size().to_dict()))

    # ---------- (c) độ phủ theo tỉnh (sau khi bỏ nhieu_can) ----------
    T = S[S.nhieu_can == 0]
    def da_khac(d, col):   # số dự án có ≥ 2 tin khác giá trị
        x = d[["du_an", col]].dropna()
        return int((x.groupby("du_an")[col].nunique() >= 2).sum())
    rows = []
    for tinh in ["Hà Nội", "Hồ Chí Minh", "chung"]:
        d = T if tinh == "chung" else T[T.tinh == tinh]
        d = d.assign(du_an=d.tinh + "|" + d.du_an)
        nhom = d[d.tang_nhom.isin(["thap", "trung", "cao"])]
        for bien, n_co, n_da, so_dong in [
            ("tang_so (LLM; tin có số)", int(d.tang_so.notna().sum()), da_khac(d, "tang_so"), len(d)),
            ("tang_nhom (chỉ DeepSeek; tin có nhóm)", len(nhom), da_khac(nhom, "tang_nhom"), int((d.la_deepseek == 1).sum())),
            (f"can_goc = 1 ({nguon_goc})", int(d.can_goc.sum()), da_khac(d, "can_goc"), len(d)),
            (f"view_dep = 1 ({nguon_vd})", int(d.view_dep.sum()), da_khac(d, "view_dep"), len(d)),
            ("view_dep = 1 (regex, tham khảo)", int(d.view_dep_rx.sum()), da_khac(d, "view_dep_rx"), len(d)),
            ("view_dep = 1 (LLM, tham khảo; chỉ tin đã đọc)", int(d.view_dep_llm[d.da_doc_llm == 1].sum()), da_khac(d[d.da_doc_llm == 1], "view_dep_llm"), int(d.da_doc_llm.sum()))]:
            rows.append(dict(tinh=tinh, bien=bien, so_tin_co_gia_tri=n_co, so_du_an_co_2_tin_khac_gia_tri=n_da, mau=so_dong))
    PH = pd.DataFrame(rows); PH.to_csv(F_PHU, index=False, encoding="utf-8-sig")
    say("\n--- Độ phủ (phần kham_pha, sau khi bỏ tin nhieu_can) ---")
    for _, r in PH.iterrows():
        say(f"  {r.tinh:12s} {r.bien:48s}: tin có giá trị {r.so_tin_co_gia_tri:7,} / {r.mau:,}; dự án có ≥ 2 tin khác giá trị {r.so_du_an_co_2_tin_khac_gia_tri:5,}")
    say(f"\n  Ghi {F_DD.as_posix()} md5 {md5(F_DD)}; {F_PHU.as_posix()} md5 {md5(F_PHU)}; {F_OUT.as_posix()} md5 {md5(F_OUT)}; script md5 {md5(Path(__file__))}")
    LOG.close()

if __name__ == "__main__":
    main()
