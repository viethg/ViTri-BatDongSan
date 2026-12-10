"""geo_e E1 — tổng hợp: ΔR² và Δ MdAPE (điểm %) có KTC 95% bootstrap theo nhóm của kịch bản.
Chạy từ thư mục gốc:  python src/geo/e1_tong_hop.py
Vào: results/geo/e_oof/*.parquet (từ e1_cham.py), results/geo/e_dac_trung.parquet
Ra:  results/geo/e1_bang.csv (mọi phép so), results/geo/e1_ti_le_K3.csv (phần (a): mức tăng của giá NN / mức tăng của K3)
Bootstrap: 1.000 lần, seed 42, lấy lại theo nhóm đơn vị (S1, S3, v8) hoặc phường (S2), trên đúng tập tin của từng dòng
(toàn bộ / tin khớp đúng hoặc gần đúng / tin khớp đúng). Cùng bộ trọng số cho mô hình mới và nền (so theo cặp).
R² trong mỗi lần lấy lại tính như eval_lib.bootstrap_r2; MdAPE = trung vị có trọng số của |e^(dự đoán − y) − 1|.
"""
import sys, os
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import load_p1, metrics, SEED, ROOT

OOF = ROOT / "results/geo/e_oof"
B = 1000
SO = {  # kịch bản → [(phần, mới, nền)]
    "S1": [("a", "L0nn", "L0"), ("a_ngu_canh", "K1", "L0"), ("a_ngu_canh", "K2", "L0"), ("a_ngu_canh", "K3", "L0"), ("b", "K5nn", "K5"),
           ("phu_qd45", "L0nn45", "L0")],
    "S2": [("a", "L0nn", "L0"), ("a_ngu_canh", "K1", "L0"), ("a_ngu_canh", "K2", "L0"), ("a_ngu_canh", "K3", "L0"), ("b", "K5nn", "K5")],
    "S3_10": [("a", "L0nn", "L0"), ("a_ngu_canh", "K1", "L0"), ("a_ngu_canh", "K2", "L0"), ("a_ngu_canh", "K3", "L0"), ("b", "K5nn", "K5")],
    "S3_02": [("a", "L0nn", "L0"), ("a_ngu_canh", "K1", "L0"), ("a_ngu_canh", "K2", "L0"), ("a_ngu_canh", "K3", "L0"), ("b", "K5nn", "K5")],
    "V8": [("c", "v8nn", "v8")],
}
TEN_KB = {"S1": "S1 đơn vị chưa thấy", "S2": "S2 phường chưa thấy", "S3_10": "S3 độ thưa 10%", "S3_02": "S3 độ thưa 2%", "V8": "S1 đơn vị chưa thấy"}


def bo_trong_so(cl):
    cl = pd.factorize(cl)[0]; K = cl.max() + 1
    W = np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=B).astype(float)
    return cl, K, W


def r2_bs(y, p, cl, K, W):
    n = np.bincount(cl, minlength=K); sy = np.bincount(cl, y, K); syy = np.bincount(cl, y * y, K)
    N, SY, SYY = W @ n, W @ sy, W @ syy; sst = SYY - SY ** 2 / N
    return 1 - (W @ np.bincount(cl, (y - p) ** 2, K)) / sst


def mdape_bs(y, p, cl, W, chunk=100):
    ape = np.abs(np.exp(p - y) - 1); o = np.argsort(ape); a = ape[o]; c = cl[o]
    out = np.empty(len(W))
    for i in range(0, len(W), chunk):
        w = W[i:i + chunk][:, c]; cw = np.cumsum(w, axis=1)
        idx = np.argmax(cw >= cw[:, -1:] / 2, axis=1)
        out[i:i + chunk] = a[idx]
    return out * 100


def main():
    hau = sys.argv[1] if len(sys.argv) > 1 else ""          # "" (seed 42) | "s43" | "s44"
    global SO
    if hau:
        SO = {f"{k}_{hau}": [x for x in v if x[0] != "phu_qd45"] for k, v in SO.items() if k != "S2"}
        for k in list(SO):
            TEN_KB[k] = TEN_KB[k.rsplit("_", 1)[0]] + f" (chia fold {hau})"
    b = load_p1(); cv = (b.tap == "cv").values; bcv = b[cv].reset_index(drop=True)
    e = pd.read_parquet(ROOT / "results/geo/e_dac_trung.parquet")
    assert (e.scope_row.values == b.scope_row.values).all()
    kieu = e.nn_kieu.values[cv]; co45 = (e.ln_gia_nn.notna() & e.ln_gia_nn45.notna()).values[cv]
    TAP = {"toan_bo": np.ones(cv.sum(), bool), "khop": kieu != "khong", "khop_dung": kieu == "chinh_xac"}
    rows, tl = [], []
    for kb, ds in SO.items():
        P = {}
        for _, m, n in ds:
            for t in (m, n):
                f = OOF / f"{t}__{kb}.parquet"
                if t not in P and f.exists():
                    d = pd.read_parquet(f); assert (d.scope_row.values == bcv.scope_row.values).all()
                    P[t] = d.pred.values; yc = d.y.values
        if not P:
            print(f"{kb}: chưa có OOF, bỏ qua"); continue
        assert np.allclose(yc, bcv.y.values)
        nhom = (bcv.phuong if kb.startswith("S2") else bcv.nhom_don_vi).values
        for tap, mk in TAP.items():
            for phan, m, n in ds:
                if m not in P or n not in P:
                    continue
                mm = mk & co45 if phan == "phu_qd45" else mk
                if phan == "phu_qd45" and tap != "toan_bo":
                    continue
                y = yc[mm]; cl, K, W = bo_trong_so(nhom[mm])
                rm, rn = metrics(y, P[m][mm]), metrics(y, P[n][mm])
                dr = r2_bs(y, P[m][mm], cl, K, W) - r2_bs(y, P[n][mm], cl, K, W)
                dm = mdape_bs(y, P[m][mm], cl, W) - mdape_bs(y, P[n][mm], cl, W)
                lo, hi = np.percentile(dr, [2.5, 97.5]); mlo, mhi = np.percentile(dm, [2.5, 97.5])
                rows.append(dict(kich_ban=TEN_KB[kb], ma_kb=kb, phan=phan, so_sanh=f"{m} − {n}", tap="tin có cả QĐ 59 và QĐ 45" if phan == "phu_qd45" else tap,
                                 n_tin=int(mm.sum()), n_nhom=K, R2_nen=rn["R2"], R2_moi=rm["R2"], dR2=rm["R2"] - rn["R2"], dR2_lo=lo, dR2_hi=hi,
                                 MdAPE_nen=rn["MdAPE_pct"], MdAPE_moi=rm["MdAPE_pct"], dMdAPE=rm["MdAPE_pct"] - rn["MdAPE_pct"], dMdAPE_lo=mlo, dMdAPE_hi=mhi,
                                 doc_R2="tăng" if lo > 0 else ("giảm" if hi < 0 else "không phân biệt được với 0"),
                                 doc_MdAPE="giảm sai số" if mhi < 0 else ("tăng sai số" if mlo > 0 else "không phân biệt được với 0")))
            # (a): tỉ lệ mức tăng R² của giá NN so với K3 (OSM), cùng bộ trọng số
            if all(t in P for t in ("L0", "L0nn", "K3")):
                y = yc[mk]; cl, K, W = bo_trong_so(nhom[mk])
                r0 = r2_bs(y, P["L0"][mk], cl, K, W); a = r2_bs(y, P["L0nn"][mk], cl, K, W) - r0; k3 = r2_bs(y, P["K3"][mk], cl, K, W) - r0
                diem = (metrics(y, P["L0nn"][mk])["R2"] - metrics(y, P["L0"][mk])["R2"]) / (metrics(y, P["K3"][mk])["R2"] - metrics(y, P["L0"][mk])["R2"])
                q = np.percentile(a / k3, [2.5, 97.5])
                tl.append(dict(kich_ban=TEN_KB[kb], tap=tap, ti_le_R2=diem, lo=q[0], hi=q[1]))
        print(f"{kb}: xong")
    T = pd.DataFrame(rows)
    hs = f"_{hau}" if hau else ""
    tmp = ROOT / f"results/geo/e1_bang{hs}.csv.tmp"; T.to_csv(tmp, index=False, encoding="utf-8-sig"); os.replace(tmp, ROOT / f"results/geo/e1_bang{hs}.csv")
    pd.DataFrame(tl).to_csv(ROOT / f"results/geo/e1_ti_le_K3{hs}.csv", index=False, encoding="utf-8-sig")
    pd.set_option("display.width", 250)
    v = T[T.tap == "toan_bo"][["kich_ban", "so_sanh", "R2_nen", "R2_moi", "dR2", "dR2_lo", "dR2_hi", "MdAPE_nen", "dMdAPE", "dMdAPE_lo", "dMdAPE_hi"]]
    print(v.round(4).to_string(index=False))
    print(pd.DataFrame(tl).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
