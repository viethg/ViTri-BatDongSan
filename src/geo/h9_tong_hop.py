# Tổng hợp geo_h. (1) H2: p Holm như A9 — họ ΔR² và họ ΔMdAPE, mỗi họ 92 phép (A0 20 + A1(b) 32 + A2 40), thay 32 phép A1(b) cũ bằng 32 phép
# chọn lồng; bảng cũ/mới cạnh nhau. (2) H1: ΔR²(L3 − L1) theo kịch bản × lần chia (42 = A0 đọc từ a_oof, 43, 44), thứ tự S1 < S3 10% < S3 2% < S2.
# (3) Bản tự sinh của báo cáo: docs/giao_viec/geo_h_ket_qua.md CHỈ khi file chưa có hoặc còn là bản tự sinh (không ghi đè bản sửa tay).
# Chạy: python src/geo/h9_tong_hop.py → results/geo/h2_holm.csv, h1_bang.csv, h1_dR2_L3_L1.csv, h1_thu_tu.csv, h9_log.txt
import sys, json
sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd
from h_lib import *

log = Log(KQ / "h9_log.txt")
log(f"===== {time.strftime('%Y-%m-%d %H:%M')} | H9 tổng hợp | thử={THU} =====")
def doc(p):
    p = KQ / p if not str(p).startswith(str(OUT)) else p
    return pd.read_csv(p, encoding="utf-8-sig") if os.path.exists(p) else None
def s(v, n=2, dau=False):
    if v is None or (isinstance(v, float) and not np.isfinite(v)): return "—"
    t = f"{v:+.{n}f}" if dau else f"{v:.{n}f}"
    return t.replace(".", ",").replace("-", "−")

# ---------- (1) Holm H2 ----------
SO_PHEP = 92
H2 = [doc(f"h2_{kb}_hieu.csv") for kb in ["S1", "S2"]]; H2 = [h for h in H2 if h is not None]
if H2:
    rows = [pd.read_csv(OUT / "a0_hieu.csv", encoding="utf-8-sig").assign(phan="A0"), *[h.assign(phan="H2 (A1b lồng)") for h in H2],
            pd.read_csv(OUT / "a2_so.csv", encoding="utf-8-sig").assign(phan="A2")]
    H = pd.concat(rows, ignore_index=True)
    for m in ["R2", "MdAPE"]:
        p = np.r_[H[f"p_{m}"].values, np.ones(max(0, SO_PHEP - len(H)))]
        H[f"p_{m}_holm"] = holm(p)[:len(H)]
    H["doc_R2"] = [doc_ktc(a, b) for a, b in zip(H.dR2_lo, H.dR2_hi)]
    H["doc_MdAPE"] = [doc_ktc(a, b, tot_hon_khi_duong=False) for a, b in zip(H.dMdAPE_lo, H.dMdAPE_hi)]
    A9 = pd.read_csv(OUT / "a9_holm.csv", encoding="utf-8-sig"); A9 = A9[A9.phan == "A1b"][["kich_ban", "so_sanh", "p_R2_holm", "p_MdAPE_holm"]]
    X = H[H.phan.str.startswith("H2")][["phan", "kich_ban", "so_sanh", "dR2", "dR2_lo", "dR2_hi", "p_R2", "p_R2_holm", "doc_R2",
                                         "dMdAPE", "dMdAPE_lo", "dMdAPE_hi", "p_MdAPE", "p_MdAPE_holm", "doc_MdAPE"]]
    X = X.merge(A9.rename(columns={"p_R2_holm": "p_R2_holm_cu", "p_MdAPE_holm": "p_MdAPE_holm_cu"}), on=["kich_ban", "so_sanh"], how="left")
    ghi_csv(X, KQ / "h2_holm.csv")
    log(f"Holm: {len(H)} phép (họ {SO_PHEP}); H2 qua Holm ΔR²: {int((X.p_R2_holm < 0.05).sum())}/{len(X)}, ΔMdAPE: {int((X.p_MdAPE_holm < 0.05).sum())}/{len(X)}")

# ---------- (2) H1 ----------
D = Du(sat=False)
KB0 = ["S1", "S3_10", "S3_02", "S2"]
def oof(ten, kb, lan):
    p = (OUT / "a_oof" / f"a0_{ten}__{kb}.parquet") if lan == 42 else (OOF / f"h1_{ten}__{kb}_s{lan}.parquet")
    if not p.exists(): return None
    d = pd.read_parquet(p); assert (d.scope_row.values == D.bcv.scope_row.values).all(); return d.pred.values
def cum(kb): return D.bcv[NHOM_KB[KB[kb]["scheme"]]].values
B, T = [], []
for lan in [42, 43, 44]:
    P13 = {}
    for kb in KB0:
        Pk = {b: oof(b, kb, lan) for b in ["L0", "L1", "L2", "L3", "L4", "L5"]}; Pk = {k: v for k, v in Pk.items() if v is not None}
        if "L1" not in Pk or "L3" not in Pk:
            log(f"  lần chia {lan} {kb}: thiếu L1/L3 → bỏ"); continue
        mm = np.all([np.isfinite(v) for v in Pk.values()], axis=0)
        cap = [c for c in [("L3", "L1"), ("L2", "L1"), ("L3", "L2")] if c[0] in Pk and c[1] in Pk]
        M, Hh = danh_gia(D.yc[mm], cum(kb)[mm], {k: v[mm] for k, v in Pk.items()}, cap)
        Hh = Hh.set_index("so_sanh").reindex(["L3 − L1", "L2 − L1", "L3 − L2"]); r = Hh.iloc[0]
        B.append(dict(lan_chia=lan, kich_ban=kb, **{f"MdAPE_{k}": M.set_index("mo_hinh").MdAPE.get(k, np.nan) for k in ["L0", "L1", "L2", "L3", "L4", "L5"]},
                      **{f"R2_{k}": M.set_index("mo_hinh").R2.get(k, np.nan) for k in ["L0", "L1", "L2", "L3", "L4", "L5"]},
                      PPE10_L5=M.set_index("mo_hinh").PPE10.get("L5", np.nan),
                      dR2_L3_L1=r.dR2, dR2_lo=r.dR2_lo, dR2_hi=r.dR2_hi, dMdAPE_L3_L1=r.dMdAPE, dMdAPE_lo=r.dMdAPE_lo, dMdAPE_hi=r.dMdAPE_hi,
                      dR2_L2_L1=Hh.iloc[1].dR2, dR2_L3_L2=Hh.iloc[2].dR2))
        if lan == 42:
            P13[(kb, "L1")], P13[(kb, "L3")] = Pk["L1"], Pk["L3"]
    if lan == 42 and len(P13) == 8 and not THU:        # thứ tự ở lần chia 42 (A0), cùng cách với h1_thuoc_do.py
        mm = np.all([np.isfinite(v) for v in P13.values()], axis=0)
        R = bootstrap_r2_mang(D.yc[mm], D.bcv.phuong.values[mm], {f"{k}|{b}": v[mm] for (k, b), v in P13.items()})
        dm = lambda k: metrics(D.yc[mm], P13[(k, "L3")][mm])["R2"] - metrics(D.yc[mm], P13[(k, "L1")][mm])["R2"]
        for a, c in zip(KB0[:-1], KB0[1:]):
            dd = (R[f"{c}|L3"] - R[f"{c}|L1"]) - (R[f"{a}|L3"] - R[f"{a}|L1"])
            T.append(dict(lan_chia=42, thap=a, cao=c, dR2_thap=dm(a), dR2_cao=dm(c), hieu=dm(c) - dm(a), hieu_lo=np.percentile(dd, 2.5), hieu_hi=np.percentile(dd, 97.5)))
    else:
        t = doc(f"h1_thu_tu_s{lan}.csv")
        if t is not None: T += t.to_dict("records")
B = pd.DataFrame(B); T = pd.DataFrame(T)
if len(B):
    ghi_csv(B, KQ / "h1_bang.csv")
    W = B.pivot(index="kich_ban", columns="lan_chia", values="dR2_L3_L1").reindex(KB0)
    log("ΔR²(L3 − L1) kịch bản × lần chia:\n" + W.to_string(float_format=lambda v: f"{v:+.4f}"))
    giu = {}
    for lan in sorted(B.lan_chia.unique()):
        v = W[lan].values if lan in W else []
        giu[int(lan)] = bool(len(v) == 4 and np.all(np.isfinite(v)) and np.all(np.diff(v) > 0))
    log(f"Thứ tự S1 < S3 10% < S3 2% < S2 giữ (điểm): {giu}")
    ghi_json({"thu_tu_giu": giu}, KQ / "h1_thu_tu_giu.json")
if len(T):
    ghi_csv(T, KQ / "h1_thu_tu.csv")

# ---------- (3) bản tự sinh ----------
F = ROOT / "docs/giao_viec/geo_h_ket_qua.md"
if THU:
    F = KQ / "h9_bao_cao_thu.md"
if F.exists() and "BẢN TỰ SINH" not in F.read_text(encoding="utf-8")[:400]:
    log("Báo cáo đã sửa tay → không ghi đè."); sys.exit(0)
tt = json.load(open(OUT / "h_trang_thai.json", encoding="utf-8")) if (OUT / "h_trang_thai.json").exists() else {}
L = ["# Kết quả geo_h — H2 A1(b) chọn cụm lồng, H1 A0 ở lần chia khác", "",
     f"> BẢN TỰ SINH bởi `src/geo/h9_tong_hop.py` lúc {time.strftime('%d/%m/%Y %H:%M')}. Tab code sửa tay (nhận xét) sau khi đọc số.", ""]
for kb in ["S1", "S2"]:
    c = doc(f"h2_{kb}_cu_moi.csv")
    if c is None: continue
    L += [f"## H2 {kb}: cũ (chọn trên toàn CV) / mới (chọn lồng), so với v7", "", "| Bản | ΔR² cũ | ΔR² mới [KTC] | ΔMdAPE cũ | ΔMdAPE mới [KTC] | tỉ trọng mới | % trong mới |", "|---|---|---|---|---|---|---|"]
    for r in c.itertuples():
        L.append(f"| {r.bien_the} | {s(r.dR2_cu, 4, True)} | {s(r.dR2_moi, 4, True)} [{s(r.dR2_lo_moi, 4, True)}; {s(r.dR2_hi_moi, 4, True)}] | {s(r.dMdAPE_cu, 2, True)} | "
                 f"{s(r.dMdAPE_moi, 2, True)} [{s(r.dMdAPE_lo_moi, 2, True)}; {s(r.dMdAPE_hi_moi, 2, True)}] | {s(r.ti_trong_dR2_moi * 100, 0)}% | {s(r.phan_trong_pct_moi, 0)}% |")
    L.append("")
if len(B):
    L += ["## H1 ΔR²(L3 − L1) theo kịch bản × lần chia", "", "| Kịch bản | " + " | ".join(f"lần chia {l}" for l in sorted(B.lan_chia.unique())) + " |", "|---|" + "---|" * B.lan_chia.nunique()]
    for kb in KB0:
        c = []
        for lan in sorted(B.lan_chia.unique()):
            r = B[(B.kich_ban == kb) & (B.lan_chia == lan)]
            c.append(f"{s(r.dR2_L3_L1.iloc[0], 3, True)} [{s(r.dR2_lo.iloc[0], 3, True)}; {s(r.dR2_hi.iloc[0], 3, True)}]" if len(r) else "—")
        L.append(f"| {kb} | " + " | ".join(c) + " |")
    L += ["", f"Thứ tự giữ (điểm): {giu}", ""]
L += ["## Trạng thái các bước", "", "```", json.dumps(tt.get("buoc", {}), ensure_ascii=False, indent=1)[:3000], "```", ""]
tmp = str(F) + ".tmp"; open(tmp, "w", encoding="utf-8").write("\n".join(L)); os.replace(tmp, F)
log(f"Đã ghi bản tự sinh: {F}")
