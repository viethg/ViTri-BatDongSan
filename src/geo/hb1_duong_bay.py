# geo_hb H1 (điểm 511): BĐS dưới đường bay. Định nghĩa: docs/geo/NHAT_KY_geo_hb.md (ghi trước khi hồi quy).
# Bước: (1) đường băng DAD/SGN, ranh sân bay; (2) đếm tin/đơn vị trong hành lang theo vành (thật, giả 45°, 90°; nửa bề rộng 300/500/800 m);
# (3) hồi quy ln(giá/m²) ~ trong hành lang + hiệu ứng cố định (vành × quận) + đặc điểm BĐS, KTC bootstrap 1.000 lần theo đơn vị.
# Mỗi hồi quy lưu một file data/interim/geo_hb/h1/<tp>_<xoay>_<w>.json (chạy lại bỏ qua). Ra results/geo/hb_h1_dem.csv, hb_h1_he_so.csv.
# Chạy: python src/geo/hb1_duong_bay.py [--chi_dem]
import sys
sys.path.insert(0, "src/geo")
from hb_lib import *

log = Log(RES + "hb_h1_log.txt")
CHI_DEM = "--chi_dem" in sys.argv
OUT = GOC + "h1/"; os.makedirs(OUT, exist_ok=True)
log(f"\n===== hb1 H1 đường bay {time.strftime('%Y-%m-%d %H:%M:%S')} | RAM trống {ram_trong():.1f} GB | chỉ đếm={CHI_DEM} =====")
W = pd.read_parquet(GOC + "hb0_way.parquet")
IATA = {"dn": "DAD", "hcm": "SGN"}
VANH = [(0, 2000, "0–2 km"), (2000, 4000, "2–4 km"), (4000, 6000.0001, "4–6 km")]


def san_bay(tp):
    a = W[(W.aeroway == "aerodrome") & (W.iata == IATA[tp])]; assert len(a) == 1, (tp, len(a))
    x, y = chieu(a.lon.iloc[0], a.lat.iloc[0], CRS[tp]); poly = shapely.make_valid(shapely.polygons(np.c_[x, y]))
    R = []
    for _, r in W[(W.aeroway == "runway") & (W.tp == tp)].iterrows():
        x, y = chieu(r.lon, r.lat, CRS[tp]); P = np.c_[x, y]
        if not shapely.contains(poly, shapely.centroid(shapely.linestrings(P))):
            continue
        D = np.linalg.norm(P[:, None] - P[None], axis=2); i, j = np.unravel_index(D.argmax(), D.shape)
        R.append(dict(ref=r.ref, A=P[i], B=P[j], dai=float(D[i, j])))
    tam = np.mean([(r["A"] + r["B"]) / 2 for r in R], axis=0)
    return poly, R, tam


def xoay(R, tam, goc):
    t = np.deg2rad(goc); M_ = np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])
    f = lambda p: tam + M_ @ (p - tam)
    return [dict(r, A=f(r["A"]), B=f(r["B"])) for r in R]


def hinh_hoc(x, y, R, w):
    """trong hành lang (nửa bề rộng w), khoảng cách tới đầu gần nhất, khoảng cách tới trục kéo dài gần nhất."""
    P = np.c_[x, y]; trong = np.zeros(len(P), bool); d_end = np.full(len(P), np.inf); d_ax = np.full(len(P), np.inf)
    for r in R:
        for E, O in [(r["A"], r["B"]), (r["B"], r["A"])]:
            u = (E - O) / np.linalg.norm(E - O); v = P - E
            doc = v @ u; ngang = np.abs(v[:, 0] * u[1] - v[:, 1] * u[0])
            trong |= (doc >= 0) & (doc <= 6000) & (ngang <= w)
            d_end = np.minimum(d_end, np.linalg.norm(v, axis=1))
            d_ax = np.minimum(d_ax, ngang)
    return trong, d_end, d_ax


def da_giac_hanh_lang(R, w):
    out = []
    for r in R:
        for E, O in [(r["A"], r["B"]), (r["B"], r["A"])]:
            u = (E - O) / np.linalg.norm(E - O); n = np.array([-u[1], u[0]])
            out.append(np.array([E + n * w, E + n * w + u * 6000, E - n * w + u * 6000, E - n * w, E + n * w]))
    return out


if __name__ == "__main__":
    dem, hs, ve = [], [], {}
    for tp in ["dn", "hcm"]:
        d = nap_dn() if tp == "dn" else nap_hcm()
        poly, R, tam = san_bay(tp)
        log(f"{TEN_TP[tp]}: đường băng trong ranh {IATA[tp]}: {[(r['ref'], round(r['dai'])) for r in R]}; tâm {tam.round(0)}")
        trong_sb = shapely.contains_xy(poly, d["x"], d["yy"])
        hop = ~pd.isna(d["quan"])
        log(f"  tin phát triển có tọa độ: {len(d['y']):,}; trong ranh sân bay: {int(trong_sb.sum())}; thiếu quận: {int((~hop).sum())}")
        ve[tp] = dict(d=d, poly=poly, R=R, tam=tam)
        for goc in [0, 45, 90]:
            Rg = R if goc == 0 else xoay(R, tam, goc)
            for w in [500, 300, 800]:
                tr, de, da = hinh_hoc(d["x"], d["yy"], Rg, w)
                mau = (de <= 6000) & ~trong_sb & hop
                ss = mau & (~tr) & (da > 1000)
                vanh = np.select([de < 2000, de < 4000], ["0–2 km", "2–4 km"], "4–6 km")
                for lo, hi, ten in VANH:
                    mv = (de >= lo) & (de < hi)
                    dem.append(dict(tp=TEN_TP[tp], xoay=goc, nua_rong_m=w, vanh=ten, tin_hanh_lang=int((mau & tr & mv).sum()),
                                    don_vi_hanh_lang=int(pd.Series(d["cum"][mau & tr & mv]).nunique()), tin_so_sanh=int((ss & mv).sum()),
                                    don_vi_so_sanh=int(pd.Series(d["cum"][ss & mv]).nunique())))
                m = mau & (tr | ss)
                n_dv = int(pd.Series(d["cum"][m & tr]).nunique())
                dem.append(dict(tp=TEN_TP[tp], xoay=goc, nua_rong_m=w, vanh="cả ba vành", tin_hanh_lang=int((m & tr).sum()), don_vi_hanh_lang=n_dv,
                                tin_so_sanh=int(ss.sum()), don_vi_so_sanh=int(pd.Series(d["cum"][ss]).nunique())))
                log(f"  xoay {goc:2d}° nửa rộng {w} m: hành lang {int((m & tr).sum()):,} tin / {n_dv:,} đơn vị; so sánh {int(ss.sum()):,} tin")
                if CHI_DEM:
                    continue
                f = f"{OUT}{tp}_{goc}_{w}.json"
                if os.path.exists(f):
                    r = json.load(open(f, encoding="utf-8"))
                elif n_dv < 50:
                    r = dict(ghi_chu="dưới 50 đơn vị trong hành lang: chỉ mô tả")
                else:
                    cho_ram(log, 1.5)
                    t0 = time.time()
                    fe = np.char.add(vanh[m].astype(str), "|" + d["quan"][m].astype(str))
                    r = hoi_quy(d["y"][m], tr[m].astype(float)[:, None], d["K"][m], fe, d["cum"][m])
                    json.dump(r, open(f + ".tmp", "w"), indent=1); os.replace(f + ".tmp", f)
                    log(f"    β → {r['pct']:+.2f}% [{r['pct_lo']:+.2f}; {r['pct_hi']:+.2f}] (cụm: [{r['pct_lo_cum']:+.2f}; {r['pct_hi_cum']:+.2f}]), "
                        f"{r['n_tin']:,} tin, nhóm FE có cả hai {r['n_nhom_fe_co_ca_hai']} ({time.time() - t0:.0f} s)")
                hs.append(dict(tp=TEN_TP[tp], xoay=goc, nua_rong_m=w, **r))
    ghi_csv(pd.DataFrame(dem), RES + "hb_h1_dem.csv")
    if not CHI_DEM:
        H = pd.DataFrame(hs)
        H["tien_trieu_moi_can"] = H.pct / 100 * H.tp.map({TEN_TP["dn"]: ve["dn"]["d"]["gia_can_md_cv"], TEN_TP["hcm"]: ve["hcm"]["d"]["gia_can_md_cv"]})
        ghi_csv(H, RES + "hb_h1_he_so.csv")
        import pickle
        pickle.dump({tp: dict(poly=v["poly"], R=v["R"], tam=v["tam"]) for tp, v in ve.items()}, open(GOC + "h1_hinh.pkl", "wb"))
    log("đã ghi results/geo/hb_h1_dem.csv" + ("" if CHI_DEM else ", hb_h1_he_so.csv"))
