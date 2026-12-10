# Phép đo (KHÔNG tính phép thử; decision_log điểm 342): chẩn đoán phần dư trong đơn vị của v7.
# Chỉ để giải thích, KHÔNG dùng để chọn đặc trưng (7e dùng toàn bộ danh sách dưới đây, không lọc theo kết quả này).
# r = y − ŷ(v7), OOF s42 đã lưu (w4_2b_D_txt). Phần trong đơn vị: r − trung bình r theo unit_cv; chỉ tin ở đơn vị có ≥ 2 tin phần CV.
# 15 ứng viên ghi trước (2 số đo + 13 cờ regex trên văn bản ĐÃ CHE của 2b, chữ thường NFC). Không sửa regex sau khi chạy.
# Spearman(phần dư trong đơn vị, ứng viên), KTC 95%: bootstrap 1.000 lần theo nhóm đơn vị (rút chỉ số nhóm, default_rng(42)); phần dư cố định.
# Chạy: python src/w4/chan_doan_phan_du_v7.py → results/w4/chan_doan_v7.csv, log_chan_doan_v7.txt
import sys, re, unicodedata, time
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from scipy.stats import rankdata
from eval_lib import load_p1, read_oof, ROOT

LOG = open(ROOT / "results/w4/log_chan_doan_v7.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

S = r"<số>"
CO = {   # tên: (mô tả, regex) — ghi trước, decision_log điểm 342
    "hem_xe_hoi": ("hẻm/kiệt/ngõ xe hơi (ô tô)", r"(hẻm|kiệt|ngõ|đường)\s+(xe hơi|ô\s?tô|oto|xe tải)|(xe hơi|ô\s?tô|oto)\s+(vào|đỗ|đậu|tận|tránh|thông)"),
    "no_hau": ("nở hậu", r"nở hậu"),
    "top_hau": ("tóp hậu", r"tóp hậu|thóp hậu|móp hậu"),
    "lo_goc": ("lô góc / hai mặt tiền", rf"lô góc|căn góc|nhà góc|hai mặt tiền|{S} mặt tiền|hai mặt kiệt|{S} mặt kiệt|hai mặt hẻm|{S} mặt hẻm"),
    "so_rieng": ("sổ hồng/sổ đỏ riêng", r"sổ (hồng |đỏ )?riêng"),
    "chinh_chu": ("chính chủ", r"chính chủ"),
    "ban_gap": ("cần bán gấp / cắt lỗ", r"bán gấp|cắt lỗ|bán lỗ|ngộp|kẹt tiền|giảm sâu|hạ giá"),
    "nha_nat_dat_trong": ("nhà nát / đất trống", r"nhà nát|nhà cũ|đất trống|tiện xây mới"),
    "kinh_doanh": ("kinh doanh / buôn bán", r"kinh doanh|buôn bán"),
    "view": ("view sông/biển/hồ/công viên", r"(view|nhìn ra|hướng ra)\s+(sông|biển|hồ|công viên)"),
    "phap_ly_yeu": ("pháp lý chưa hoàn chỉnh", r"vi bằng|giấy tay|chưa (có )?sổ|sổ chung|đồng sở hữu|chờ sổ"),
    "thang_may": ("thang máy", r"thang máy"),
    "dong_tien": ("đang cho thuê / dòng tiền", r"đang cho thuê|dòng tiền|thu nhập (hàng|mỗi) tháng"),
}

b = load_p1(); cv = (b.tap == "cv").values; B = b[cv].reset_index(drop=True)
d = read_oof("results/w2/oof_p1/w4_2b_D_txt__fold_don_vi_s42.parquet").set_index("scope_row").loc[B.scope_row]
assert np.allclose(d.y.values, B.y.values) and d.pred.notna().all()
r = B.y.values - d.pred.values
u = pd.factorize(B.unit_cv)[0]; n_u = np.bincount(u)
rw = r - (np.bincount(u, r) / n_u)[u]
giu = n_u[u] >= 2
say(f"v7 OOF s42: {len(B):,} tin; giữ {giu.sum():,} tin ở {np.sum(n_u >= 2):,} đơn vị có ≥ 2 tin (bỏ {(~giu).sum():,} tin đơn vị một tin)")

vb = pd.read_parquet(ROOT / "cache/w4/2b_van_ban_che.parquet").set_index("scope_row").loc[B.scope_row]
assert (vb.id.values == B.id.values).all()
txt = [unicodedata.normalize("NFC", t).lower() for t in vb.van_ban.values]

X = {}
area = np.exp(B.ln_area.values)
X["do_sau_lo"] = ("độ sâu lô = diện tích / mặt tiền", np.sqrt(area) / B.mt_tren_can_dt.values)            # mt_tren_can_dt = mặt tiền/√diện tích
X["dien_tich_san"] = ("diện tích sàn = diện tích × số tầng", np.where(B.floor_count.values >= 1, area * B.floor_count.values, np.nan))
for k, (mt, rg) in CO.items():
    p = re.compile(rg)
    X[k] = (mt, np.array([1.0 if p.search(t) else 0.0 for t in txt]))
assert len(X) == 15

g = pd.factorize(B.nhom_don_vi)[0]; NG = g.max() + 1
rows_by_g = pd.Series(np.arange(len(B))).groupby(g).apply(np.array).values
rng = np.random.default_rng(42); NB = 1000
boot_idx = [np.concatenate(rows_by_g[rng.integers(0, NG, NG)]) for _ in range(NB)]

def sp(a, c):
    ra, rc = rankdata(a), rankdata(c)
    if rc.std() == 0: return np.nan
    return np.corrcoef(ra, rc)[0, 1]

out = []
t0 = time.time()
for k, (mt, x) in X.items():
    m = giu & np.isfinite(x)
    rho = sp(rw[m], x[m])
    bs = []
    for idx in boot_idx:
        ii = idx[m[idx]]
        bs.append(sp(rw[ii], x[ii]))
    lo, hi = np.nanpercentile(bs, [2.5, 97.5])
    nhi = int(set(np.unique(x[m])) <= {0.0, 1.0})
    ty = x[m].mean() if nhi else np.nan
    lech = (np.exp(rw[m][x[m] == 1].mean()) - 1) * 100 if nhi and (x[m] == 1).any() else np.nan
    out.append(dict(ung_vien=k, mo_ta=mt, n=int(m.sum()), ti_le_co=ty, rho=rho, lo=lo, hi=hi, lech_pct_tin_co=lech))
    o = out[-1]
    say(f"{k:18s} n {o['n']:6,} | {'tỉ lệ có ' + format(ty * 100, '5.1f') + '%' if nhi else 'số đo         '} | ρ {rho:+.4f} [{lo:+.4f}; {hi:+.4f}]"
        + (f" | phần dư trong đơn vị trung bình ở tin có cờ: {lech:+.2f}%" if nhi else ""))
T = pd.DataFrame(out); T.to_csv(ROOT / "results/w4/chan_doan_v7.csv", index=False, encoding="utf-8-sig")
say(f"({time.time() - t0:.0f} giây). Dấu ρ > 0: tin có giá trị lớn hơn / có cờ bị v7 đoán THẤP hơn giá rao so với tin cùng đơn vị.")
LOG.close()
