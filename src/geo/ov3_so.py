# geo_ov D2 bước 3: số chính. Δ(biến thể) = MdAPE(mô hình có OSM của biến thể) − MdAPE(nền) ở từng mốc; hiệu chính Δ(biến thể) − Δ(osm)
# = MdAPE(biến thể) − MdAPE(osm) (cùng nền nên nền triệt tiêu), so cặp, bootstrap 1.000 lần theo nhóm (S1: nhóm đơn vị; S2: phường),
# dùng n_lib.boot (seed 42, cùng ma trận trọng số cho mọi mô hình). Kiểm khớp: Δ(osm tính lại) so với mốc geo_n, lệch ≤ 0,15 điểm %.
# Chạy: python src/geo/ov3_so.py [--s43]   → results/geo/ov_d2_bang.csv (hoặc ov_d2_bang_s43.csv), log results/geo/ov3_log.txt
import sys
sys.path.insert(0, "src/geo")
from ov_lib import *
from n_lib import nap_dn, boot, doc_ktc

S43 = "--s43" in sys.argv
log = Log(KQ / "ov3_log.txt")
log(f"\n===== ov3 s43={S43} {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
MOC = {"i": ("S1", "results/geo/e_oof/L0__S1.parquet", -14.721716366167811, "S1, OSM đứng riêng (K3 − L0)"),
       "ii": ("S2", "results/geo/e_oof/L0__S2.parquet", None, "S2, OSM đứng riêng (K3 − L0)"),
       "iii": ("S2", "results/geo/a_oof/a0_L2__S2.parquet", None, "S2, thêm OSM sau tọa độ (L3 − L2)")}
GOC = {"i": "results/geo/e_oof/K3__S1.parquet", "ii": "results/geo/e_oof/K3__S2.parquet", "iii": "results/geo/a_oof/a0_L3__S2.parquet"}
MOC_N = {"i": -14.72, "ii": -14.23, "iii": -3.42}          # mốc geo_n (n_bang_slide.csv, làm tròn 2 số)
if S43:
    MOC = {"i": ("S1", "results/geo/e_oof/L0__S1_s43.parquet", None, "S1 (chia fold seed 43), OSM đứng riêng (K3 − L0)")}
BT_ALL = ["osm", "gop05", "gop08", "ov05"]
TEN_BT = {"osm": "OSM", "gop05": "OSM ∪ Overture (độ tin ≥ 0,5)", "gop08": "OSM ∪ Overture (độ tin ≥ 0,8)", "ov05": "Overture thay OSM ở 7 nhóm (≥ 0,5)"}

D = nap_dn()
rows = []
for moc, (kb, nen_f, _, mo_ta) in MOC.items():
    hau = "_s43" if S43 else ""
    P = {}
    nen_path = ROOT / nen_f
    if not nen_path.exists():
        log(f"{moc}: thiếu nền {nen_f}"); continue
    P["nen"] = D.doc(nen_f)
    if not S43:
        P["goc"] = D.doc(GOC[moc])
    for bt in BT_ALL:
        f = KQ / f"ov_oof/{bt}_{moc}{hau}.parquet"
        if f.exists():
            P[bt] = D.doc(str(f.relative_to(ROOT)))
    if "osm" not in P:
        log(f"{moc}: chưa có OSM tính lại"); continue
    cap = [(k, "nen") for k in P if k != "nen"] + [(k, "osm") for k in P if k not in ("nen", "osm")]
    M, H = boot(D.df.y.values, D.df.dien_tich.values, D.cum(kb), P, cap)
    for (a, c), h in H.items():
        rows.append(dict(moc=moc, kich_ban=kb, mo_ta=mo_ta, moi=a, nen=c, ten_moi=TEN_BT.get(a, "OSM geo_n (OOF đã lưu)" if a == "goc" else a),
                         MdAPE_moi=M[a]["MdAPE"], MdAPE_nen=M[c]["MdAPE"], dMdAPE=h["dMdAPE"], dMdAPE_lo=h["dMdAPE_lo"], dMdAPE_hi=h["dMdAPE_hi"],
                         dPPE10=h["dPPE10"], dPPE10_lo=h["dPPE10_lo"], dPPE10_hi=h["dPPE10_hi"], dtien=h["dtien"], dtien_lo=h["dtien_lo"], dtien_hi=h["dtien_hi"],
                         doc=doc_ktc(h["dMdAPE_lo"], h["dMdAPE_hi"]), n=M[a]["n"]))
    # kiểm khớp
    if not S43:
        d_osm = H[("osm", "nen")]["dMdAPE"]; lech = abs(d_osm - MOC_N[moc])
        log(f"Mốc {moc} ({mo_ta}): Δ OSM tính lại {d_osm:+.2f} | geo_n {MOC_N[moc]:+.2f} | lệch {lech:.2f} → {'ĐẠT' if lech <= 0.15 else 'KHÔNG ĐẠT (điểm dừng 1)'}"
            f" | OOF đã lưu: Δ {H[('goc', 'nen')]['dMdAPE']:+.2f}; MdAPE tính lại − đã lưu {M['osm']['MdAPE'] - M['goc']['MdAPE']:+.3f}")
    for bt in BT_ALL[1:]:
        if (bt, "osm") in H:
            h = H[(bt, "osm")]
            log(f"  {moc} {TEN_BT[bt]}: Δ {H[(bt, 'nen')]['dMdAPE']:+.2f} | Δ − Δ(OSM) {h['dMdAPE']:+.2f} [{h['dMdAPE_lo']:+.2f}; {h['dMdAPE_hi']:+.2f}] → {doc_ktc(h['dMdAPE_lo'], h['dMdAPE_hi'])}")
B = pd.DataFrame(rows)
ghi_csv(B, KQ / f"ov_d2_bang{'_s43' if S43 else ''}.csv")
log(f"đã ghi results/geo/ov_d2_bang{'_s43' if S43 else ''}.csv ({len(B)} dòng)")
