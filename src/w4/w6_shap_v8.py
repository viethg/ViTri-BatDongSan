# SHAP v8 (decision_log điểm 364; phép ĐO). fold_don_vi_s42, phần CV nhà đất Đà Nẵng (43.187 tin kiểm tra).
# Học lại 5 mô hình fold của v8 (= 7e) từ điểm Ridge đã lưu + 15 cột điều chế, V6_PARAMS; kiểm dự đoán khớp OOF 7e (≤ 1e-9).
# TreeSHAP = LightGBM predict(pred_contrib=True) (không cài thư viện shap); mỗi tin dùng mô hình fold của nó; kiểm tổng SHAP + hằng số = dự đoán.
# Chạy: python src/w4/w6_shap_v8.py [ve] (ve: chỉ vẽ lại từ cache/w4/shap_v8_*.parquet, không học lại) → figures/_nhap_w4/fig_w6_shap_v8_*.png; results/w4/shap_v8_*.csv, log_shap_v8.txt
import sys, time, unicodedata
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, lightgbm as lgb
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from eval_lib import iter_folds_p1, read_oof, SEED, ROOT
from features import V6, V6_PARAMS
import w4_7_lib as L
import w6_7e_lib as E
from w6_gop_lib import nap_diem

LOG = open(ROOT / "results/w4/log_shap_v8.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | SHAP v8 (điểm 364) =====")
FIG = ROOT / "figures/_nhap_w4"; FIG.mkdir(parents=True, exist_ok=True)
COL = "fold_don_vi_s42"
VE = len(sys.argv) > 1 and sys.argv[1] == "ve"
CPHI, CX = ROOT / "cache/w4/shap_v8_phi.parquet", ROOT / "cache/w4/shap_v8_x.parquet"

# ---------- nhãn tiếng Việt (không in tên biến lên hình) ----------
NHAN = {"ln_area": "Diện tích", "la_dat": "Là đất (không phải nhà)", "mt_tren_can_dt": "Mặt tiền / √diện tích", "ln_road": "Độ rộng đường trước nhà",
        "floor_count": "Số tầng", "bedroom_count": "Số phòng ngủ", "bathroom_count": "Số phòng tắm",
        "co_kiet": "Cờ mô tả: kiệt / hẻm", "co_mat_tien": "Cờ mô tả: mặt tiền", "co_lo_goc": "Cờ mô tả: lô góc", "co_2_mat_tien": "Cờ mô tả: hai mặt tiền",
        "co_cap4": "Cờ mô tả: nhà cấp 4", "co_so": "Cờ mô tả: có sổ", "co_oto": "Cờ mô tả: ô tô vào", "co_kinh_doanh": "Cờ mô tả: kinh doanh",
        "co_gan_bien": "Cờ mô tả: gần biển", "co_noi_that": "Cờ mô tả: nội thất", "co_dang_thue": "Cờ mô tả: đang cho thuê",
        "co_khu_do_thi": "Cờ mô tả: khu đô thị", "co_can_gap": "Cờ mô tả: cần bán gấp", "co_toa_can_ho": "Cờ tiêu đề: tòa căn hộ",
        "loai": "Loại hình", "huong": "Hướng nhà", "thang_idx": "Tháng đăng tin", "x": "Tọa độ đông – tây", "y_utm": "Tọa độ bắc – nam",
        "te_quan": "Mức giá quận", "te_phuong": "Mức giá phường", "te_unit": "Mức giá đơn vị (đường × phường)", "n_unit_train": "Số tin học cùng đơn vị",
        "txt_ridge": "Điểm văn bản (Ridge trên TF-IDF)", "dc_do_sau_lo": "Độ sâu lô (ước từ diện tích và mặt tiền)", "dc_dien_tich_san": "Diện tích sàn (diện tích × số tầng)",
        "cap_duong": "Cấp đường (OSM)", "chieu_dai_don_vi_m": "Chiều dài đoạn đường của đơn vị", "so_diem": "Số điểm đo của đơn vị",
        "dt_phuong_km2": "Diện tích phường", "mat_do_dan_so": "Mật độ dân số", "dac_trung_muc_phuong": "Chỉ định vị tới phường",
        "dai_duong_250m_km": "Tổng chiều dài đường trong 250 m", "dai_duong_500m_km": "Tổng chiều dài đường trong 500 m",
        "dt_cong_trinh_tv_500m": "Diện tích công trình trung vị trong 500 m"}
POI = {"giao_duc": "cơ sở giáo dục", "y_te": "cơ sở y tế", "cho_sieu_thi": "chợ / siêu thị", "an_uong": "quán ăn uống", "tai_chinh": "điểm tài chính",
       "du_lich": "điểm du lịch", "giai_tri": "điểm giải trí", "ton_giao": "cơ sở tôn giáo", "cua_hang": "cửa hàng", "poi": "điểm tiện ích (tổng)",
       "cong_trinh": "công trình"}
KC = {"truong": "trường học", "benh_vien": "bệnh viện", "cho": "chợ", "bien": "biển", "song": "sông", "mat_nuoc": "mặt nước", "bai_tam": "bãi tắm",
      "san_bay": "sân bay", "trung_tam": "trung tâm thành phố"}
DAT = {"dan_cu": "dân cư", "thuong_mai": "thương mại", "cong_nghiep": "công nghiệp", "xanh": "cây xanh"}
def nhan(c):
    import re
    if c in NHAN: return NHAN[c]
    if c.startswith("txt_") and c[4:].isdigit(): return f"Văn bản: thành phần PCA thứ {int(c[4:]) + 1}"
    if c.startswith("dc_") and c[3:] in E.CO: return "Cụm từ: " + E.CO[c[3:]][0]
    m = re.fullmatch(r"n_(.+)_(\d+)m(_dolech)?", c)
    if m and m.group(1) in POI: return f"Số {POI[m.group(1)]} trong {m.group(2)} m" + (" (độ lệch trong đơn vị)" if m.group(3) else "")
    m = re.fullmatch(r"kc_(.+)_m(_min)?", c)
    if m and m.group(1) in KC: return f"Khoảng cách tới {KC[m.group(1)]}" + (" (gần nhất trong đơn vị)" if m.group(2) else "")
    m = re.fullmatch(r"ti_le_phu_cong_trinh_(\d+)m(_dolech)?", c)
    if m: return f"Tỉ lệ phủ công trình trong {m.group(1)} m" + (" (độ lệch trong đơn vị)" if m.group(2) else "")
    m = re.fullmatch(r"ti_le_dat_(.+)_(\d+)m", c)
    if m and m.group(1) in DAT: return f"Tỉ lệ đất {DAT[m.group(1)]} trong {m.group(2)} m"
    raise KeyError(f"chưa có nhãn tiếng Việt cho cột {c}")
DON_VI = {"ln_area": ("m²", True, np.exp), "ln_road": ("m", True, np.exp), "te_quan": ("triệu đồng/m²", True, np.exp), "te_phuong": ("triệu đồng/m²", True, np.exp),
          "te_unit": ("triệu đồng/m²", True, np.exp), "txt_ridge": ("giá/m² dự đoán từ văn bản, triệu đồng/m²", True, np.exp),
          "dc_do_sau_lo": ("m", False, None), "dc_dien_tich_san": ("m²", True, None), "mt_tren_can_dt": ("không đơn vị", False, None)}

if VE:
    Phi = pd.read_parquet(CPHI); X = pd.read_parquet(CX); cols = list(Phi.columns); say("Chỉ vẽ lại từ cache (số liệu không đổi).")
else:
    # ---------- dữ liệu và mô hình như w6_7e_ben.chay(col, S, dc=True) ----------
    D, V = L.nap(); b = D.b; cv = D.cv; y = D.y
    vb = pd.read_parquet(ROOT / "cache/w4/2b_van_ban_che.parquet").set_index("scope_row").loc[b.scope_row.values[cv]]
    assert (vb.id.values == b.id.values[cv]).all()
    txt = [unicodedata.normalize("NFC", t).lower() for t in vb.van_ban.values]
    E.kiem_trung(); DC = E.dieu_che(b[cv], txt)
    for c in E.DC_COLS:
        b[c] = np.nan; b.loc[b.index[cv], c] = DC[c].values
    S = nap_diem(b, COL)
    p = np.full(len(b), np.nan); PHI = {}; XT = {}; t0 = time.time()
    for f, tr, te in iter_folds_p1(b, COL):
        Ltr, Lte = D.loc_feats(COL, f, tr, te)
        Xtr, Xte = L.khung(D, V, b, V6, tr, te, Ltr, Lte)
        tr2, s_tr, te2, s_te = S[f]; assert (tr2 == tr).all() and (te2 == te).all()
        Xtr = Xtr.assign(txt_ridge=s_tr).join(b.iloc[tr][E.DC_COLS]); Xte = Xte.assign(txt_ridge=s_te).join(b.iloc[te][E.DC_COLS])
        m = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr, y[tr])
        p[te] = m.predict(Xte)
        ph = m.predict(Xte, pred_contrib=True); lech = np.abs(ph.sum(1) - p[te]).max(); assert lech <= 1e-6, f"tổng SHAP lệch {lech}"
        PHI[f] = pd.DataFrame(ph[:, :-1], columns=Xte.columns, index=te); XT[f] = Xte.set_axis(te)
        say(f"  fold {f}: xong; tổng SHAP + hằng số lệch dự đoán tối đa {lech:.1e} ({time.time() - t0:.0f} giây)")
    o = read_oof(f"results/w2/oof_p1/w6_7e__{COL}.parquet").set_index("scope_row").loc[b.scope_row.values[cv]]
    lech = np.abs(o.pred.values - p[cv]).max(); say(f"Kiểm: v8 học lại lệch lớn nhất so với OOF 7e {lech:.2e}"); assert lech <= 1e-9, "v8 không khớp OOF 7e: dừng"
    cols = list(PHI[0].columns); assert all(list(PHI[f].columns) == cols for f in PHI)
    Phi = pd.concat(PHI.values()).sort_index(); X = pd.concat(XT.values()).sort_index(); assert len(Phi) == cv.sum()
    Phi.to_parquet(CPHI); X.to_parquet(CX)
for c in cols: nhan(c)                                             # mọi cột phải có nhãn tiếng Việt

# ---------- bảng tầm quan trọng ----------
T = pd.DataFrame({"dac_trung": cols, "nhan": [nhan(c) for c in cols], "shap_tb_tuyet_doi": Phi.abs().mean().values, "shap_tb": Phi.mean().values})
T = T.sort_values("shap_tb_tuyet_doi", ascending=False).reset_index(drop=True); T["hang"] = np.arange(1, len(T) + 1)
T.to_csv(ROOT / "results/w4/shap_v8_tam_quan_trong.csv", index=False, encoding="utf-8-sig")
say("15 đặc trưng có |SHAP| trung bình lớn nhất (thang log giá/m²):")
for r in T.head(15).itertuples(): say(f"  {r.hang:2d}. {r.nhan:55s} {r.shap_tb_tuyet_doi:.4f}")
say(f"Tổng |SHAP| của 32 thành phần PCA văn bản: {T[T.dac_trung.str.match(r'txt_\d+$')].shap_tb_tuyet_doi.sum():.4f}; điểm Ridge: {T.set_index('dac_trung').loc['txt_ridge', 'shap_tb_tuyet_doi']:.4f}")

# ---------- (c) 13 cờ điều chế ----------
rows = []
for k, (ten, _) in E.CO.items():
    c = f"dc_{k}"; m1 = X[c].values == 1
    s1 = Phi[c].values[m1].mean() if m1.any() else np.nan
    rows.append(dict(co=ten, so_tin_co_1=int(m1.sum()), ti_le_tin=m1.mean(), shap_tb_khi_co_1=s1, phan_tram=100 * (np.exp(s1) - 1),
                     shap_tb_khi_co_0=Phi[c].values[~m1].mean(), shap_tb_tuyet_doi=np.abs(Phi[c].values).mean()))
C13 = pd.DataFrame(rows).sort_values("phan_tram"); C13.to_csv(ROOT / "results/w4/shap_v8_co_dieu_che.csv", index=False, encoding="utf-8-sig")
say("13 cờ điều chế: SHAP trung bình khi cờ = 1, quy ra % = exp(SHAP) − 1:")
for r in C13.itertuples(): say(f"  {r.co:32s} số tin {r.so_tin_co_1:6,} ({r.ti_le_tin:5.1%}) | SHAP {r.shap_tb_khi_co_1:+.4f} → {r.phan_tram:+.2f}%")

# ---------- hình (a) ----------
MAU = "#2a6fdb"
PHAY = matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))
top = T.head(15).iloc[::-1]
fig, ax = plt.subplots(figsize=(9.5, 6.4))
ax.barh(top.nhan, top.shap_tb_tuyet_doi, color=MAU, height=0.62)
for yy, v in enumerate(top.shap_tb_tuyet_doi): ax.text(v, yy, f" {v:.3f}".replace(".", ","), va="center", fontsize=8, color="#333")
ax.set_xlabel("|SHAP| trung bình (thang log giá/m²)"); ax.set_title("v8: 15 đặc trưng ảnh hưởng nhiều nhất" + chr(10) + "43.187 tin kiểm tra, mỗi tin dùng mô hình fold của nó", fontsize=11)
ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="x", color="#ddd", lw=0.6); ax.set_axisbelow(True)
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.2f}".replace(".", ",")))
fig.tight_layout(); fig.savefig(FIG / "fig_w6_shap_v8_tam_quan_trong.png", dpi=200); plt.close(fig)

# ---------- hình (b): phụ thuộc, 8 đặc trưng mạnh nhất (bắt buộc có điểm Ridge) ----------
tam = list(T.dac_trung[:8])
if "txt_ridge" not in tam: tam = tam[:7] + ["txt_ridge"]
mau_p = np.exp(X["te_phuong"].values)
import textwrap
XLAB = {"txt_ridge": "Điểm văn bản (triệu đồng/m²)", "ln_area": "Diện tích (m²)", "ln_road": "Độ rộng đường trước nhà (m)",
        "te_phuong": "Mức giá phường (triệu đồng/m²)", "te_quan": "Mức giá quận (triệu đồng/m²)", "te_unit": "Mức giá đơn vị (triệu đồng/m²)",
        "kc_trung_tam_m_min": "Khoảng cách tới trung tâm, gần nhất trong đơn vị (m)", "kc_trung_tam_m": "Khoảng cách tới trung tâm (m)",
        "thang_idx": "Tháng đăng tin"}
fig, axs = plt.subplots(2, 4, figsize=(18, 9)); sc = None
for k_, (ax, c) in enumerate(zip(axs.ravel(), tam)):
    xv = X[c]; sv = Phi[c].values
    if isinstance(xv.dtype, pd.CategoricalDtype):
        cats = list(xv.cat.categories); code = xv.cat.codes.values.astype(float); ok = code >= 0
        jit = np.random.default_rng(SEED).uniform(-0.3, 0.3, ok.sum())
        sc = ax.scatter(code[ok] + jit, sv[ok], c=mau_p[ok], cmap="viridis", norm=matplotlib.colors.LogNorm(), s=2, alpha=0.4, rasterized=True)
        ax.set_xticks(range(len(cats))); ax.set_xticklabels(cats, rotation=30, ha="right", fontsize=7)
    else:
        v = xv.values.astype(float); ok = np.isfinite(v); dv = DON_VI.get(c)
        if dv and dv[2] is not None: v = dv[2](v)
        if c == "thang_idx": v = v + np.random.default_rng(SEED).uniform(-0.25, 0.25, len(v))
        sc = ax.scatter(v[ok], sv[ok], c=mau_p[ok], cmap="viridis", norm=matplotlib.colors.LogNorm(), s=2, alpha=0.4, rasterized=True)
        if dv and dv[1]: ax.set_xscale("log")
        if c == "thang_idx":
            ax.set_xticks(range(10)); ax.set_xticklabels([f"{(m_ + 5) % 12 + 1}/{25 + (m_ + 5) // 12}" for m_ in range(10)], fontsize=7, rotation=45, ha="right")
        else:
            ax.xaxis.set_major_formatter(PHAY); ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    lab = XLAB.get(c) or (nhan(c) + (f" ({DON_VI[c][0]})" if c in DON_VI else ""))
    ax.set_xlabel(chr(10).join(textwrap.wrap(lab + (" — thang log" if (c in DON_VI and DON_VI[c][1]) else ""), 40)), fontsize=9)
    ax.axhline(0, color="#999", lw=0.6); ax.yaxis.set_major_formatter(PHAY); ax.tick_params(labelsize=8)
    if k_ % 4 == 0: ax.set_ylabel("SHAP (thang log giá/m²)", fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
fig.subplots_adjust(wspace=0.28, hspace=0.42)
cb = fig.colorbar(sc, ax=axs, shrink=0.8, pad=0.015); cb.set_label("Mức giá phường trong fold (triệu đồng/m²)"); cb.ax.yaxis.set_major_formatter(PHAY); cb.ax.yaxis.set_minor_formatter(PHAY)
fig.suptitle("v8: SHAP theo giá trị của 8 đặc trưng mạnh nhất (màu: mức giá phường)", fontsize=13, y=0.95)
fig.savefig(FIG / "fig_w6_shap_v8_phu_thuoc.png", dpi=200, bbox_inches="tight"); plt.close(fig)
say(f"Hình: {FIG / 'fig_w6_shap_v8_tam_quan_trong.png'}, {FIG / 'fig_w6_shap_v8_phu_thuoc.png'}; 8 đặc trưng: {', '.join(nhan(c) for c in tam)}")
say(f"Kết thúc {time.strftime('%H:%M')}")
LOG.close()
