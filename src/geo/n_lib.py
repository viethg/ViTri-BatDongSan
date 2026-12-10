# geo_n: thư viện chung — phép đo (KHÔNG học mô hình mới). Giao việc docs/giao_viec/20261206_geo_n.md; decision_log.md điểm 465.
# Chỉ đọc dự đoán ngoài fold (OOF) đã lưu + bảng kết quả có sẵn; chỉ phần CV (tập kiểm tra cuối không được nạp hay dùng).
# Giá cả căn = exp(y) × diện tích (triệu đồng); y = ln(giá/m², triệu đồng). Dự đoán cả căn = exp(pred) × diện tích.
import sys, os, json, time
sys.path.insert(0, "src/lib")
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(".").resolve()
KQ = ROOT / "results/geo"
SEED, B = 42, 1000
os.environ.setdefault("OMP_NUM_THREADS", "2")


class Log:
    def __init__(self, path):
        self.path = Path(path); self.path.parent.mkdir(parents=True, exist_ok=True)
    def __call__(self, *a):
        s = " ".join(str(x) for x in a); print(s, flush=True)
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(s + "\n")


def ghi_csv(df, path):
    tmp = str(path) + ".tmp"; df.to_csv(tmp, index=False, encoding="utf-8-sig"); os.replace(tmp, path)


# ---------------- nạp từng bộ: khung phần CV (khóa, y, diện tích, nhóm bootstrap) ----------------
class Bo:
    """df: một dòng mỗi tin phần CV; cột: khoa (scope_row hoặc id), y, dien_tich (m²), gia_can (triệu đồng), nhom_don_vi, phuong."""
    def __init__(self, ma, ten, df, khoa, nguon_dt):
        self.ma, self.ten, self.df, self.khoa, self.nguon_dt = ma, ten, df.reset_index(drop=True), khoa, nguon_dt
        self.df["gia_can"] = np.exp(self.df.y.values) * self.df.dien_tich.values
        self._idx = {}

    def cum(self, kb):
        return self.df["phuong" if kb == "S2" else "nhom_don_vi"].values

    def doc(self, path, cho_phep_thieu=False):
        """Đọc OOF → dự đoán theo thứ tự self.df. Kiểm y của file khớp y nguồn (|lệch| < 1e-6)."""
        d = pd.read_parquet(ROOT / path)
        k = "scope_row" if "scope_row" in d.columns and self.khoa == "scope_row" else "id"
        kk = self.df["scope_row" if k == "scope_row" else "id"]
        if k not in self._idx:
            self._idx[k] = pd.Index(kk.values)
        pos = self._idx[k].get_indexer(d[k].values)
        if (pos < 0).any():
            raise ValueError(f"{path}: {int((pos < 0).sum())} tin không có trong khung {self.ma}")
        p = np.full(len(self.df), np.nan); p[pos] = d.pred.values
        yy = np.full(len(self.df), np.nan); yy[pos] = d.y.values
        ok = np.isfinite(yy)
        lech = np.nanmax(np.abs(yy[ok] - self.df.y.values[ok]))
        if lech > 1e-6:
            raise ValueError(f"{path}: y lệch nguồn {lech:.2e}")
        if not cho_phep_thieu and (~np.isfinite(p)).any():
            raise ValueError(f"{path}: thiếu {int((~np.isfinite(p)).sum())} dự đoán")
        return p


def nap_dn():
    from eval_lib import load_p1
    b = load_p1()
    b = b[b.tap == "cv"].reset_index(drop=True); assert len(b) == 43187
    df = pd.DataFrame({"scope_row": b.scope_row.values, "id": b.id.values, "y": b.y.values, "dien_tich": np.exp(b.ln_area.values),
                       "nhom_don_vi": b.nhom_don_vi.values, "phuong": b.phuong.values})
    return Bo("dn", "Đà Nẵng (HF)", df, "scope_row", "data/processed/df_scope_p1.parquet, cột area (m²); y = ln(price_vnd/area/1e6)")


def nap_hf(tp):
    k = pd.read_parquet(ROOT / f"results/geo/g_oof/{tp}_khung.parquet", columns=["id", "y", "nhom", "phuong"])
    s = pd.read_parquet(ROOT / f"data/processed/df_scope_{tp}.parquet", columns=["id", "area", "y"], filters=[("id", "in", k.id.tolist())])
    s = s.set_index("id").loc[k.id.values]
    assert np.abs(s.y.values - k.y.values).max() < 1e-9
    df = pd.DataFrame({"id": k.id.values, "y": k.y.values, "dien_tich": s.area.values, "nhom_don_vi": k.nhom.values, "phuong": k.phuong.values})
    ten = {"hcm": "TP. HCM (HF)", "hn": "Hà Nội (HF)"}[tp]
    return Bo(tp, ten, df, "id", f"data/processed/df_scope_{tp}.parquet, cột area (m²); y = ln(price_vnd/area/1e6)")


def nap_kg():
    k = pd.read_parquet(ROOT / "results/geo/d_oof/kg_khung.parquet", columns=["id", "y", "nhom", "phuong"])
    s = pd.read_parquet(ROOT / "data/interim/kaggle/kg_scope.parquet", columns=["listing_id", "Price", "Area"], filters=[("listing_id", "in", k.id.tolist())])
    s = s.set_index("listing_id").loc[k.id.values]
    yy = np.log(s.Price.values / s.Area.values); assert np.abs(yy - k.y.values).max() < 1e-9
    df = pd.DataFrame({"id": k.id.values, "y": k.y.values, "dien_tich": s.Area.values, "nhom_don_vi": k.nhom.values, "phuong": k.phuong.values})
    return Bo("kg", "TP. HCM (Kaggle)", df, "id", "data/interim/kaggle/kg_scope.parquet, cột Area (m²), Price (triệu đồng); y = ln(Price/Area)")


NAP = {"dn": nap_dn, "hcm": lambda: nap_hf("hcm"), "hn": lambda: nap_hf("hn"), "kg": nap_kg}


# ---------------- thước đo ----------------
def diem(y, p, dt):
    """Điểm (không KTC): MdAPE (%), PPE10 (%), sai số tuyệt đối trung vị theo tiền (triệu đồng/căn), giá cả căn trung vị."""
    m = np.isfinite(p); y, p, dt = y[m], p[m], dt[m]
    r = np.abs(np.exp(p - y) - 1)
    gia = np.exp(y) * dt; tien = np.abs(np.exp(p) * dt - gia)
    return dict(n=int(m.sum()), MdAPE=float(np.median(r) * 100), PPE10=float(np.mean(r * 100 < 10) * 100),
                tien_md=float(np.median(tien)), gia_can_md=float(np.median(gia)))


def boot(y, dt, cum, P: dict, cap: list, B=B, seed=SEED, tra_p=False):
    """Như a_lib.danh_gia (multinomial theo cụm, seed 42, cùng ma trận trọng số cho mọi mô hình → so theo cặp), thêm thước đo tiền.
    P: {tên: dự đoán}; cap: [(mới, nền)] → hiệu mới − nền. Hiệu tiền = hiệu hai trung vị (không phải trung vị của hiệu)."""
    cl = pd.factorize(cum)[0]; Kc = cl.max() + 1
    W = np.random.default_rng(seed).multinomial(Kc, np.ones(Kc) / Kc, size=B).astype(float)
    N = W @ np.bincount(cl, minlength=Kc).astype(float)
    gia = np.exp(y) * dt

    def wmed(v):
        o = np.argsort(v); vo = v[o]; clo = cl[o]; md = np.empty(B)
        for i in range(B):
            cw = np.cumsum(W[i][clo]); md[i] = vo[np.searchsorted(cw, cw[-1] / 2)]
        return md

    S, D = {}, {}
    for k, p in P.items():
        p = np.asarray(p, float); assert np.isfinite(p).all(), k
        ape = np.abs(np.exp(p - y) - 1) * 100; tien = np.abs(np.exp(p) * dt - gia)
        S[k] = dict(MdAPE=wmed(ape), PPE10=(W @ np.bincount(cl, (ape < 10).astype(float), Kc)) / N * 100, tien=wmed(tien))
        D[k] = dict(MdAPE=np.median(ape), PPE10=np.mean(ape < 10) * 100, tien=np.median(tien))
    gmd = float(np.median(gia))
    M = {k: {**{f"{m}{s}": v for m in ["MdAPE", "PPE10", "tien"] for s, v in
                [("", D[k][m]), ("_lo", np.percentile(S[k][m], 2.5)), ("_hi", np.percentile(S[k][m], 97.5))]}, "gia_can_md": gmd, "n": len(y)}
         for k in P}
    H = {}
    for a, c in cap:
        r = {}
        for m in ["MdAPE", "PPE10", "tien"]:
            d = S[a][m] - S[c][m]
            r |= {f"d{m}": D[a][m] - D[c][m], f"d{m}_lo": np.percentile(d, 2.5), f"d{m}_hi": np.percentile(d, 97.5)}
            if tra_p:      # p hai phía như a_lib.danh_gia: 2·Φ(−|điểm| / độ lệch chuẩn bootstrap)
                from scipy.stats import norm
                sd = d.std(ddof=1); dp = D[a][m] - D[c][m]
                r[f"p_{m}"] = float(2 * norm.sf(abs(dp) / sd)) if sd > 0 else (0.0 if dp != 0 else 1.0)
        H[(a, c)] = r
    return M, H


def doc_ktc(lo, hi):
    """Δ MdAPE âm = tốt hơn."""
    if hi < 0:
        return "giúp"
    if lo > 0:
        return "làm kém"
    return "không phân biệt được với 0"
