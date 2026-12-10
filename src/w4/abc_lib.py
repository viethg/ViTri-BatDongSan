# Hàm dùng chung cho ba phép đo A, B, C (docs/w4/SPEC_DO_ABC.md; decision_log điểm 412–415).
# Bootstrap: cùng bộ trọng số với eval_lib.bootstrap_r2 / bootstrap_p1 (multinomial theo cụm, default_rng(42), 1.000 lần),
# nên KTC của ΔR² trùng bootstrap_p1; các độ đo khác (MdAPE, MAE, PPE10, PPE20) tính có trọng số như src/w4/w6_7e_phep_thu.py.
import numpy as np, pandas as pd

MAU = {"xanh": "#2a6fdb", "cam": "#c2610a", "xam": "#8a8a8a", "chu": "#333333"}     # cặp màu đã qua validate_palette.js (nền sáng)


def trong_so(clusters, B=1000, seed=42):
    """(mã cụm của từng dòng, ma trận B × K số lần lấy mỗi cụm) như bootstrap_r2."""
    cl = pd.factorize(clusters)[0]; K = cl.max() + 1
    W = np.random.default_rng(seed).multinomial(K, np.ones(K) / K, size=B).astype(float)
    return cl, W


def chi_so(y, p, w=None):
    """R², MdAPE (%), MAE (triệu đồng/m², thang gốc), PPE10, PPE20 (%); w = trọng số từng dòng (None = 1)."""
    y, p = np.asarray(y, float), np.asarray(p, float)
    w = np.ones(len(y)) if w is None else w
    ape = np.abs(np.exp(p - y) - 1) * 100; o = np.argsort(ape, kind="stable"); cw = np.cumsum(w[o])
    sw = w.sum(); my = (w * y).sum() / sw
    return dict(R2=1 - (w * (y - p) ** 2).sum() / (w * (y - my) ** 2).sum(),
                MdAPE=ape[o][np.searchsorted(cw, cw[-1] / 2)],
                MAE=(w * np.abs(np.exp(p) - np.exp(y))).sum() / sw,
                PPE10=(w * (ape < 10)).sum() / sw * 100, PPE20=(w * (ape < 20)).sum() / sw * 100)


DO = ["R2", "MdAPE", "MAE", "PPE10", "PPE20"]


def bang_bootstrap(y, preds: dict, clusters, B=1000, seed=42):
    """{tên mô hình: DataFrame B × 5 độ đo}; điểm ước lượng ở {tên: dict}."""
    cl, W = trong_so(clusters, B, seed)
    diem = {k: chi_so(y, v) for k, v in preds.items()}
    bs = {k: pd.DataFrame([chi_so(y, v, wk[cl]) for wk in W]) for k, v in preds.items()}
    return diem, bs


def so_sanh(diem, bs, a, c):
    """Hiệu a − c của mọi độ đo, kèm KTC 95% theo cặp."""
    r = dict(phep=f"{a} − {c}")
    for m in DO:
        d = bs[a][m] - bs[c][m]
        r |= {f"{m}_{c}": diem[c][m], f"{m}_{a}": diem[a][m], f"d{m}": diem[a][m] - diem[c][m],
              f"d{m}_lo": np.percentile(d, 2.5), f"d{m}_hi": np.percentile(d, 97.5)}
    r["doc"] = "có đóng góp" if r["dR2_lo"] > 0 else ("làm kém" if r["dR2_hi"] < 0 else "không phân biệt được với 0")
    return r


def vn(x, k=3, dau=False):
    """Số kiểu Việt Nam cho nhãn hình: dấu phẩy thập phân."""
    s = f"{x:+.{k}f}" if dau else f"{x:.{k}f}"
    return s.replace("-", "−").replace(".", ",")
