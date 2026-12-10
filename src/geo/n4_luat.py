# geo_n bổ sung (decision_log.md điểm 466 (1)): kết luận từng ô bảng nguồn (c) theo LUẬT CỦA THÍ NGHIỆM GỐC, không theo KTC thô.
# Luật áp: "giúp" khi (1) KTC 95% Δ MdAPE không chứa 0 (seed chia 42), (2) qua Holm (p < 0,05) nếu thí nghiệm gốc báo Holm cho phép đó,
# (3) KTC không chứa 0, cùng dấu ở mọi lần chia lặp (seed 43, 44) nếu thí nghiệm gốc có lặp. Thiếu một điều kiện → "không qua luật gốc".
# Ô không có trong thí nghiệm gốc (tọa độ thêm vào khi đã có OSM = L3 − L1_osm): thêm 2 p vào họ Holm Δ MdAPE của geo_a (92 → 94 phép).
# Ghi results/geo/n4_luat_to.csv; thêm cột doc_luat_goc, ly_do_luat vào n_bang_slide.csv (phần c). Chạy sau n2_bang.py.
import sys
sys.path.insert(0, "src/geo")
from n_lib import *

log = Log(KQ / "n_log.txt")
log(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | n4_luat =====")
T = pd.read_csv(KQ / "n_bang_slide.csv")
a9 = pd.read_csv(KQ / "a9_holm.csv")
H1 = pd.concat([pd.read_csv(KQ / f"h1_hieu_s{s}.csv") for s in (43, 44)])
E = pd.concat([pd.read_csv(KQ / f"e1_bang_s{s}.csv") for s in (43, 44)]); E = E[E.tap == "toan_bo"]
F2 = pd.read_csv(KQ / "f2_bang.csv"); F2 = F2[F2.tap_tin == "toan_bo"]
FS = pd.concat([pd.read_csv(KQ / f"f2_bang_s{s}.csv") for s in (43, 44)]); FS = FS[FS.tap_tin == "toan_bo"]
J = pd.read_csv(KQ / "j1_hieu.csv")


def holm(p):
    p = np.asarray(p, float); m = len(p); o = np.argsort(p); adj = np.empty(m); cur = 0.0
    for i, j in enumerate(o):
        cur = max(cur, min(1.0, (m - i) * p[j])); adj[j] = cur
    return adj

assert np.allclose(holm(a9.p_MdAPE.values), a9.p_MdAPE_holm.values), "Holm của a9 không tái lập được"

# p cho tọa độ (ii) = L3 − L1_osm ở S1, S2 (cùng công thức p của a_lib.danh_gia), rồi Holm trên 92 + 2 phép
b = NAP["dn"](); P_MOI = {}
for kb in ["S1", "S2"]:
    A = "results/geo/a_oof/"
    P = {"moi": b.doc(f"{A}a0_L3__{kb}.parquet"), "nen": b.doc(f"{A}a2_L1_osm__{kb}.parquet")}
    _, H = boot(b.df.y.values, b.df.dien_tich.values, b.cum(kb), P, [("moi", "nen")], tra_p=True)
    P_MOI[kb] = H[("moi", "nen")]["p_MdAPE"]
ph = holm(np.r_[a9.p_MdAPE.values, P_MOI["S1"], P_MOI["S2"]])
HOLM_MOI = {"S1": ph[-2], "S2": ph[-1]}
log(f"  Tọa độ (ii) = L3 − L1_osm: p thô S1 {P_MOI['S1']:.3g}, S2 {P_MOI['S2']:.3g}; p Holm khi thêm vào họ Δ MdAPE geo_a (94 phép): S1 {HOLM_MOI['S1']:.3g}, S2 {HOLM_MOI['S2']:.3g}")


def a9p(phan, kb, ss):
    q = a9[(a9.phan == phan) & (a9.kich_ban == kb) & (a9.so_sanh == ss)]
    assert len(q) == 1, (phan, kb, ss); return float(q.p_MdAPE_holm.iloc[0])


def hseed(kb, ss):
    q = H1[(H1.kich_ban == kb) & (H1.so_sanh == ss)]
    return [(int(r.lan_chia), r.dMdAPE, r.dMdAPE_lo, r.dMdAPE_hi) for r in q.itertuples()]


def eseed(kb, ss):
    q = E[(E.ma_kb == f"{kb}_s43") | (E.ma_kb == f"{kb}_s44")]; q = q[q.so_sanh == ss]
    return [(int(r.ma_kb[-2:]), r.dMdAPE, r.dMdAPE_lo, r.dMdAPE_hi) for r in q.itertuples()]


def fseed(tp, kb):
    q = FS[(FS.thanh_pho == tp) & FS.kich_ban.str.startswith(kb + "_s") & (FS.so_sanh == "K1 + giá NN − K1")]
    return [(int(r.kich_ban[-2:]), r.dMdAPE, r.dMdAPE_lo, r.dMdAPE_hi) for r in q.itertuples()]


def quy_tac(bo, ng, ca, kb):
    """→ (p Holm hoặc None, danh sách seed lặp, mô tả luật gốc)."""
    if bo == "dn":
        A0 = {"OSM": "L3 − L2", "ảnh vệ tinh 10 m": "L4 − L3", "nội dung mô tả": "L5 − L3"}
        A2 = {("tọa độ", "i_L1"): "L1_toa_do − L1", ("OSM", "i_L1"): "L1_osm − L1", ("SatCLIP", "i_L1"): "L1_satclip − L1",
              ("SatCLIP", "ii"): "L1_osm_satclip − L1_osm", ("GeoCLIP", "i_L1"): "L1_geoclip − L1", ("GeoCLIP", "ii"): "L1_osm_geoclip − L1_osm"}
        EE = {("tọa độ", "i"): "K2 − L0", ("OSM", "i"): "K3 − L0", ("bảng giá đất nhà nước", "i"): "L0nn − L0", ("bảng giá đất nhà nước", "ii"): "K5nn − K5"}
        if ca == "ii" and ng in A0:
            return a9p("A0", kb, A0[ng]), hseed(kb, A0[ng]), "geo_a: KTC + Holm (họ Δ MdAPE, 92 phép) + lặp seed 43, 44 (geo_h)"
        if (ng, ca) in A2:
            s = hseed(kb, "L2 − L1") if ng == "tọa độ" else []
            return a9p("A2", kb, A2[(ng, ca)]), s, "geo_a A2: KTC + Holm (họ Δ MdAPE, 92 phép)" + (" + lặp seed 43, 44 (geo_h, L2 − L1)" if s else "")
        if (ng, ca) == ("tọa độ", "ii"):
            return HOLM_MOI[kb], [], "không có trong thí nghiệm gốc: KTC + Holm khi thêm vào họ Δ MdAPE của geo_a (94 phép)"
        if (ng, ca) in EE:
            return None, (eseed(kb, EE[(ng, ca)]) if kb == "S1" else []), "geo_e: KTC + lặp seed 43, 44 (chỉ S1; S2 không có lần chia khác)"
        if (ng, ca) == ("bảng giá đất nhà nước", "i_L1"):
            ph_ = F2[(F2.thanh_pho == "dn") & (F2.kich_ban == kb) & (F2.so_sanh == "K1 + giá NN − K1")].p_MdAPE_holm.iloc[0]
            return (None if pd.isna(ph_) else float(ph_)), (fseed("dn", kb) if kb == "S1" else []), "geo_f: KTC + Holm (S2, 3 thành phố) + lặp seed 43, 44 (S1)"
        if (ng, ca) == ("ảnh vệ tinh 10 m", "i"):
            return None, [], "tuần 4 (2a): KTC (không có Holm, không lặp seed)"
        if ng == "giá đơn vị lân cận":
            q = J[(J.kich_ban == kb) & (J.so_sanh == "J2 − L3")].iloc[0]
            return float(q.p_MdAPE_holm), [], "geo_j: 'đạt' = KTC Δ MdAPE và ΔR² không chứa 0 + Holm (8 phép)"
        if ng == "ảnh vệ tinh 0,6 m":
            return None, [], "tuần 3 (E1): luật theo KTC ΔR² — 'không phân biệt được với 0'"
    if ng == "bảng giá đất nhà nước" and ca == "i_L1":
        ph_ = F2[(F2.thanh_pho == bo) & (F2.kich_ban == kb) & (F2.so_sanh == "K1 + giá NN − K1")].p_MdAPE_holm.iloc[0]
        return (None if pd.isna(ph_) else float(ph_)), (fseed(bo, kb) if kb == "S1" else []), "geo_f: KTC + Holm (S2, 3 thành phố) + lặp seed 43, 44 (S1)"
    return None, [], "theo KTC (thí nghiệm gốc không có Holm hay lặp seed cho ô này)"


rows = []
C = T[(T.phan == "c") & (T.trang_thai == "đo")]
for idx, r in C.iterrows():
    ph_, seeds, mo_ta = quy_tac(r.bo, r.nguon_vi_tri, r.cach, r.tinh_huong)
    ly = []
    if r.dMdAPE_lo <= 0 <= r.dMdAPE_hi:
        ly.append("KTC chứa 0")
    if ph_ is not None and ph_ >= 0.05:
        ly.append(f"không qua Holm (p {ph_:.2g})")
    for s, d, lo, hi in seeds:
        if lo <= 0 <= hi or np.sign(d) != np.sign(r.dMdAPE):
            ly.append(f"không lặp lại ở seed {s} ({d:+.2f} [{lo:+.2f}; {hi:+.2f}])")
    if r.bo == "dn" and r.nguon_vi_tri == "ảnh vệ tinh 0,6 m":
        ly.append("KTC ΔR² chứa 0 (tuần 3)")
    kl = ("giúp" if r.dMdAPE < 0 else "làm kém") if not ly else "không qua luật gốc"
    rows.append(dict(bo=r.bo, tinh_huong=r.tinh_huong, nguon_vi_tri=r.nguon_vi_tri, cach=r.cach, dMdAPE=r.dMdAPE, dMdAPE_lo=r.dMdAPE_lo,
                     dMdAPE_hi=r.dMdAPE_hi, doc_KTC_tho=r.doc_MdAPE, p_holm=ph_, seed_lap="; ".join(f"s{s}: {d:+.2f} [{lo:+.2f}; {hi:+.2f}]" for s, d, lo, hi in seeds),
                     luat_goc=mo_ta, doc_luat_goc=kl, ly_do="; ".join(ly) if ly else "đạt mọi điều kiện"))
    T.loc[idx, "doc_luat_goc"] = kl; T.loc[idx, "ly_do_luat"] = "; ".join(ly) if ly else "đạt mọi điều kiện"
R = pd.DataFrame(rows)
ghi_csv(R, KQ / "n4_luat_to.csv"); ghi_csv(T, KQ / "n_bang_slide.csv")
doi = R[(R.doc_KTC_tho == "giúp") != (R.doc_luat_goc == "giúp")]
log(f"  {len(R)} ô; đổi kết luận so với KTC thô: {len(doi)}")
for x in doi.itertuples():
    log(f"    {x.bo} {x.tinh_huong} {x.nguon_vi_tri} ({x.cach}): {x.dMdAPE:+.2f} — {x.ly_do}")
log("Xong n4.")
