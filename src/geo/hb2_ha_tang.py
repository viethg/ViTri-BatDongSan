# geo_hb H2 (điểm 512): giá/m² gần đường sắp có (đang xây, quy hoạch), trong cùng phường. Định nghĩa: docs/geo/NHAT_KY_geo_hb.md.
# Hồi quy ln(giá/m²) ~ gần (≤ 500 m; độ nhạy 300, 1.000 m) + ln(khoảng cách tới đường hiện có cùng cấp + 100 m) + hiệu ứng cố định phường
# + đặc điểm BĐS; KTC bootstrap 1.000 lần theo đơn vị. Phép giả: dịch hình học sắp có 200 lần (2–5 km, cắt theo ranh), p một phía theo dấu.
# Mỗi hồi quy / lô phép giả một file trong data/interim/geo_hb/h2/. Ra results/geo/hb_h2_he_so.csv, hb_h2_gia.csv.
# Chạy: python src/geo/hb2_ha_tang.py
import sys
sys.path.insert(0, "src/geo")
from hb_lib import *

OUT = GOC + "h2/"; os.makedirs(OUT, exist_ok=True)
N_GIA = 200


def nap_hinh(tp):
    S = pd.read_parquet(GOC + "h2_sap_co.parquet"); S = S[S.tp == tp].reset_index(drop=True)
    H = pd.read_parquet(GOC + "h2_hien_co.parquet"); H = H[H.tp == tp].reset_index(drop=True)
    return S, shapely.from_wkb(S.wkb.values), H, shapely.from_wkb(H.wkb.values)


def kc_hien_co(XY, H, gH):
    """Khoảng cách từ mỗi điểm tới đường hiện có gần nhất của từng cấp → dict cấp → mảng."""
    P = shapely.points(XY); out = {}
    for cap in sorted(H.cap.unique()):
        g = gH[(H.cap == cap).values]; t = shapely.STRtree(g)
        i, d = t.query_nearest(P, return_distance=True, all_matches=False)
        v = np.full(len(P), np.nan); v[i[0]] = d; out[cap] = v
    return out


def cot_sap(XY, gS, capS, KH):
    """kc tới đường sắp có gần nhất, cấp của nó, kc tới đường hiện có cùng cấp."""
    P = shapely.points(XY); t = shapely.STRtree(gS)
    i, d = t.query_nearest(P, return_distance=True, all_matches=False)
    kc = np.full(len(P), np.nan); cap = np.empty(len(P), dtype=object); kc[i[0]] = d; cap[i[0]] = capS[i[1]]
    kh = np.array([KH[c][j] if c in KH else np.nan for j, c in enumerate(cap)])
    return kc, cap, kh


def dich(gS, rg, rng, tong):
    for _ in range(50):
        a = rng.uniform(0, 2 * np.pi); r = rng.uniform(2000, 5000)
        g = shapely.intersection(shapely.transform(gS, lambda c: c + np.array([r * np.cos(a), r * np.sin(a)])), rg)
        if shapely.length(g).sum() >= 0.5 * tong:
            k = ~shapely.is_empty(g)
            return g[k], k, (a, r)
    raise RuntimeError("không tìm được vectơ dịch giữ ≥ 50% chiều dài trong ranh")


if __name__ == "__main__":
    log = Log(RES + "hb_h2_log.txt")
    log(f"\n===== hb2 H2 hồi quy {time.strftime('%Y-%m-%d %H:%M:%S')} | RAM trống {ram_trong():.1f} GB =====")
    hs, gia = [], []
    for tp in ["dn", "hcm"]:
        d = nap_dn() if tp == "dn" else nap_hcm()
        S, gS, H, gH = nap_hinh(tp); rg = ranh(tp); capS = S.cap.values
        XY = np.c_[d["x"], d["yy"]]
        u, inv = np.unique(XY, axis=0, return_inverse=True); inv = inv.ravel()
        KH = kc_hien_co(u, H, gH)
        kc, cap, kh = cot_sap(u, gS, capS, KH)
        kc, cap, kh = kc[inv], cap[inv], kh[inv]
        log(f"{TEN_TP[tp]}: {len(d['y']):,} tin ({len(u):,} tọa độ khác nhau); khoảng cách tới đường sắp có: trung vị {np.median(kc):.0f} m; "
            f"≤ 300 m {int((kc <= 300).sum()):,} tin, ≤ 500 m {int((kc <= 500).sum()):,}, ≤ 1.000 m {int((kc <= 1000).sum()):,}; "
            f"cấp gần nhất {pd.Series(cap).value_counts().to_dict()}; thiếu kc hiện có {int(np.isnan(kh).sum())}")
        ok = np.isfinite(kh)
        Kc = np.c_[np.log(np.where(ok, kh, 0) + 100), d["K"]]
        for nguong in [500, 300, 1000]:
            f = f"{OUT}{tp}_{nguong}.json"
            if os.path.exists(f):
                r = json.load(open(f, encoding="utf-8"))
            else:
                cho_ram(log, 1.5); t0 = time.time()
                gan = (kc <= nguong).astype(float)
                n_dv = int(pd.Series(d["cum"][ok & (gan == 1)]).nunique())
                if n_dv < 50:
                    r = dict(ghi_chu=f"{n_dv} đơn vị gần: dưới 50, chỉ mô tả")
                else:
                    r = hoi_quy(d["y"][ok], gan[ok][:, None], Kc[ok], d["phuong"][ok], d["cum"][ok])
                json.dump(r, open(f + ".tmp", "w"), indent=1); os.replace(f + ".tmp", f)
                log(f"  ≤ {nguong} m: " + (f"{r['pct']:+.2f}% [{r['pct_lo']:+.2f}; {r['pct_hi']:+.2f}] (cụm [{r['pct_lo_cum']:+.2f}; {r['pct_hi_cum']:+.2f}]); "
                                          f"{r['n_tin_1']:,} tin / {r['n_don_vi_1']:,} đơn vị gần; phường có cả hai {r['n_nhom_fe_co_ca_hai']} ({time.time() - t0:.0f} s)"
                                          if "pct" in r else r["ghi_chu"]))
            hs.append(dict(tp=TEN_TP[tp], nguong_m=nguong, **r))
        # phép giả (ngưỡng 500 m)
        f = f"{OUT}{tp}_gia.parquet"
        if os.path.exists(f):
            G = pd.read_parquet(f)
        else:
            t0 = time.time(); rng = np.random.default_rng(SEED); tong = shapely.length(shapely.intersection(gS, rg)).sum(); rr = []
            for i in range(N_GIA):
                g2, k, (a, rv) = dich(gS, rg, rng, tong)
                kc2, cap2, kh2 = cot_sap(u, g2, capS[k], KH)
                kc2, kh2 = kc2[inv], kh2[inv]
                o2 = np.isfinite(kh2)
                K2 = np.c_[np.log(np.where(o2, kh2, 0) + 100), d["K"]]
                gan2 = (kc2 <= 500).astype(float)
                b = he_so(d["y"][o2], gan2[o2][:, None], K2[o2], d["phuong"][o2])[0]
                rr.append(dict(lan=i, goc=a, do_dai_m=rv, beta=b, n_gan=int(gan2[o2].sum())))
            G = pd.DataFrame(rr); G.to_parquet(f)
            log(f"  phép giả 200 lần xong ({time.time() - t0:.0f} s)")
        b0 = [h for h in hs if h["tp"] == TEN_TP[tp] and h["nguong_m"] == 500][0]
        if "beta" in b0:
            bg = G.beta.values[np.isfinite(G.beta.values)]
            p1 = float((bg <= b0["beta"]).mean()) if b0["beta"] < 0 else float((bg >= b0["beta"]).mean())
            gia.append(dict(tp=TEN_TP[tp], beta_that=b0["beta"], pct_that=b0["pct"], so_lan=len(bg), pct_gia_tb=(np.exp(bg.mean()) - 1) * 100,
                            pct_gia_p2_5=(np.exp(np.percentile(bg, 2.5)) - 1) * 100, pct_gia_p97_5=(np.exp(np.percentile(bg, 97.5)) - 1) * 100,
                            p_mot_phia=p1, n_gan_gia_trung_vi=float(G.n_gan.median())))
            log(f"  phép giả: β giả → % trung bình {gia[-1]['pct_gia_tb']:+.2f}, khoảng 95% [{gia[-1]['pct_gia_p2_5']:+.2f}; {gia[-1]['pct_gia_p97_5']:+.2f}]; "
                f"p một phía theo dấu {p1:.3f}")
        hs_tp = [h for h in hs if h["tp"] == TEN_TP[tp]]
        for h in hs_tp:
            h["tien_trieu_moi_can"] = h.get("pct", np.nan) / 100 * d["gia_can_md_cv"]
    ghi_csv(pd.DataFrame(hs), RES + "hb_h2_he_so.csv"); ghi_csv(pd.DataFrame(gia), RES + "hb_h2_gia.csv")
    log("đã ghi results/geo/hb_h2_he_so.csv, hb_h2_gia.csv")
