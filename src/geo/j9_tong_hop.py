# geo_j bước cuối: tổng hợp phần 2 (bootstrap theo nhóm của kịch bản, Holm 6 phép), hình Δ MdAPE, bản tóm tắt tự sinh.
# Đọc: results/geo/j1_*.csv|json (j1_da_nang.py), OOF results/geo/j_oof/ và nền g_oof (geo_g). Ghi: j2_bang.csv, j2_hieu.csv, j2_mo_ta.csv,
# figures/fig_geo_j_hieu.png, results/geo/j9_tom_tat.md.  GEO_THU=1: đọc/ghi results/geo/j_thu/ (hình ghi vào j_thu).
import sys, os, json, time
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from a_lib import danh_gia, holm, ghi_csv, ghi_json
from j_lib import dat

THU = os.environ.get("GEO_THU") == "1"
KQ = "results/geo/j_thu/" if THU else "results/geo/"
OO = KQ + "j_oof/"
FIG = (KQ + "fig_geo_j_hieu.png") if THU else "figures/fig_geo_j_hieu.png"
TEN_TP = {"dn": "Đà Nẵng", "hn": "Hà Nội", "hcm": "TP. HCM"}
TEN_KB = {"S2": "S2 phường chưa thấy", "S3_02": "S3 thưa 2%", "S3_10": "S3 thưa 10%", "S1": "S1 đơn vị chưa thấy"}
KE = [("S2", "S2", 1.0), ("S3_02", "S1", 0.02), ("S1", "S1", 1.0)]
p3 = lambda p: f"p{int(round(p * 100)):03d}"
vn = lambda v, nd=2: (f"{v:+.{nd}f}" if v != 0 else f"{v:.{nd}f}").replace("-", "−").replace(".", ",")
vn0 = lambda v, nd=2: f"{v:.{nd}f}".replace("-", "−").replace(".", ",")
out = []
say = lambda s: (print(s, flush=True), out.append(s))
t0 = time.time()

# ---------- phần 1 (đã tính ở j1) ----------
B1 = pd.read_csv(KQ + "j1_bang.csv", encoding="utf-8-sig") if os.path.exists(KQ + "j1_bang.csv") else pd.DataFrame()
H1 = pd.read_csv(KQ + "j1_hieu.csv", encoding="utf-8-sig") if os.path.exists(KQ + "j1_hieu.csv") else pd.DataFrame()
chon = json.load(open(KQ + "j1_chon.json", encoding="utf-8")) if os.path.exists(KQ + "j1_chon.json") else {}
kt1 = json.load(open(KQ + "j1_kiem_tuong_duong.json", encoding="utf-8")) if os.path.exists(KQ + "j1_kiem_tuong_duong.json") else {}
MT1 = pd.read_csv(KQ + "j1_mo_ta.csv", encoding="utf-8-sig") if os.path.exists(KQ + "j1_mo_ta.csv") else pd.DataFrame()

# ---------- phần 2 ----------
B2, H2 = [], []
chay2 = bool(chon.get("chay_phan_2")) or THU
BT = (["J1", "J2"] if THU else [chon.get("chon")]) if chay2 else []
kt2 = json.load(open(KQ + "j2_kiem_tuong_duong.json", encoding="utf-8")) if os.path.exists(KQ + "j2_kiem_tuong_duong.json") else {}
thieu2 = []
if chay2:
    for tp in ("hn", "hcm"):
        kh = pd.read_parquet(f"results/geo/g_oof/{tp}_khung.parquet", columns=["id", "y", "phuong", "nhom"])
        for ten_kb, kb, p in KE:
            fn = (f"results/geo/g_oof/{tp}_{kb}_K5_{p3(p)}.parquet" if kt2.get("dat") else OO + f"{tp}_{kb}_K5_{p3(p)}.parquet")
            fj = {m: OO + f"{tp}_{kb}_{m}_{p3(p)}.parquet" for m in BT}
            if not os.path.exists(fn) or not all(os.path.exists(f) for f in fj.values()):
                thieu2.append(f"{tp} {ten_kb}"); continue
            P = {}
            for m, f in [("K5", fn), *fj.items()]:
                d = pd.read_parquet(f); assert (d.id.values == kh.id.values).all() and np.allclose(d.y.values, kh.y.values), f
                P[m] = d.pred.values
            mm = np.all([np.isfinite(v) for v in P.values()], axis=0)
            cum = (kh.phuong if kb == "S2" else kh.nhom).values
            M, H = danh_gia(kh.y.values[mm], cum[mm], {k: v[mm] for k, v in P.items()}, [(m, "K5") for m in BT])
            for T in (M, H):
                T.insert(0, "kich_ban", ten_kb); T.insert(0, "thanh_pho", tp)
            M["n"] = int(mm.sum()); M["nen"] = "g_oof (geo_g)" if kt2.get("dat") else "chạy lại (j_oof)"
            B2.append(M); H2.append(H)
            print(f"  {tp} {ten_kb}: xong bootstrap ({time.time() - t0:.0f} s)", flush=True)
if H2:
    B2 = pd.concat(B2, ignore_index=True); H2 = pd.concat(H2, ignore_index=True)
    H2["so_phep_holm"] = len(H2); H2["p_MdAPE_holm"] = holm(H2.p_MdAPE.values)
    H2["dat"] = [dat(r) for _, r in H2.iterrows()]
    H2["dat_chua_holm"] = (H2.dMdAPE < 0) & (H2.dR2 > 0) & (H2.dMdAPE_hi < 0) & (H2.dR2_lo > 0)
    ghi_csv(B2, KQ + "j2_bang.csv"); ghi_csv(H2, KQ + "j2_hieu.csv")
else:
    B2 = H2 = pd.DataFrame()
mt2 = [pd.read_csv(KQ + f"j2_mo_ta_{tp}.csv", encoding="utf-8-sig") for tp in ("hn", "hcm") if os.path.exists(KQ + f"j2_mo_ta_{tp}.csv")]
MT2 = pd.concat(mt2, ignore_index=True) if mt2 else pd.DataFrame()
if not MT2.empty:
    ghi_csv(MT2, KQ + "j2_mo_ta.csv")

# ---------- hình ----------
if not H1.empty:
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
    MAU = {"J1": "#2a78d6", "J2": "#eb6834"}
    NHAN = {"J1": "J1: + giá lân cận (ln giá/m²)", "J2": "J2: + giá lân cận (phần dư L0)"}
    pan = [("dn", H1.assign(thanh_pho="dn"), ["S2", "S3_02", "S3_10", "S1"])]
    if not H2.empty:
        pan += [(tp, H2[H2.thanh_pho == tp], ["S2", "S3_02", "S1"]) for tp in ("hn", "hcm") if (H2.thanh_pho == tp).any()]
    fig, axs = plt.subplots(1, len(pan), figsize=(max(7.0, 3.6 * len(pan) + 1.2), 4.6), sharey=True, squeeze=False,
                            gridspec_kw={"width_ratios": [len(k) for _, _, k in pan]})
    for ax, (tp, H, kbs) in zip(axs[0], pan):
        ms = sorted(H.a.unique())
        for j, m in enumerate(ms):
            for i, kb in enumerate(kbs):
                r = H[(H.kich_ban == kb) & (H.a == m)]
                if r.empty:
                    continue
                r = r.iloc[0]; xx = i + (j - (len(ms) - 1) / 2) * 0.22
                ax.errorbar(xx, r.dMdAPE, yerr=[[r.dMdAPE - r.dMdAPE_lo], [r.dMdAPE_hi - r.dMdAPE]], fmt="none", ecolor=MAU[m], elinewidth=2, capsize=0)
                ax.plot(xx, r.dMdAPE, "o", ms=8, mfc=MAU[m] if r.dat else "white", mec=MAU[m], mew=2,
                        label=NHAN[m] if (i == 0) else None)
        ax.axhline(0, color="#52514e", lw=1)
        ax.set_xticks(range(len(kbs))); ax.set_xticklabels([TEN_KB[k].replace(" ", "\n", 1) for k in kbs])
        ax.set_title(TEN_TP[tp] + (" (khai phá)" if tp == "dn" else " (kiểm chứng)"), fontsize=10)
        ax.grid(axis="y", color="#e6e5e0", lw=0.8); ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.set_xlim(-0.6, len(kbs) - 0.4)
    axs[0][0].set_ylabel("Δ MdAPE so với nền (điểm %)\nâm = sai số giảm")
    axs[0][0].yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.1f}".replace("-", "−").replace(".", ",")))
    h_, l_ = [], []
    for ax in axs[0]:
        for h, l in zip(*ax.get_legend_handles_labels()):
            if l not in l_:
                h_.append(h); l_.append(l)
    fig.legend(h_, l_, loc="upper center", ncol=len(l_), frameon=False, bbox_to_anchor=(0.5, 1.0))
    import textwrap
    chu = ("Điểm: hiệu theo cặp so với nền (" + ("Đà Nẵng: L3; Hà Nội, TP. HCM: K5" if len(pan) > 1 else "L3; Hà Nội, TP. HCM không chạy theo luật điểm 456")
           + "); thanh: KTC 95% bootstrap 1.000 lần theo nhóm của kịch bản. Điểm đặc = đạt (Δ MdAPE và ΔR² có KTC không chứa 0, qua Holm); điểm rỗng = không đạt.")
    fig.text(0.5, 0.01, chr(10).join(textwrap.wrap(chu, int(fig.get_figwidth() * 17))), ha="center", va="bottom", fontsize=7, color="#52514e")
    fig.tight_layout(rect=(0, 0.08, 1, 0.90))
    fig.savefig(FIG, dpi=220); plt.close(fig)

# ---------- tóm tắt tự sinh ----------
say(f"# geo_j — tóm tắt tự sinh ({time.strftime('%Y-%m-%d %H:%M')}{', CHẠY THỬ' if THU else ''})\n")
say("Giá lân cận qua ranh hành chính. Phân tích sau, chỉ phần CV. Giao việc `docs/giao_viec/20261206_geo_j.md`; ước đoán, luật đọc: `decision_log.md` điểm 456.\n")
if kt1:
    say(f"- Kiểm tương đương Đà Nẵng (L3, S2, fold {kt1.get('fold')}): lệch dự báo lớn nhất {kt1.get('lech_lon_nhat'):.2e} → "
        f"{'dùng OOF cũ a0_L3 làm nền' if kt1.get('dat') else 'chạy lại nền L3'}.")
if kt2:
    say(f"- Kiểm tương đương Hà Nội (K5, S2, fold {kt2.get('fold')}): lệch dự báo lớn nhất {kt2.get('lech_lon_nhat', float('nan')):.2e} → "
        f"{'dùng OOF g_oof làm nền' if kt2.get('dat') else 'chạy lại nền K5'}.")
if not B1.empty:
    say("\n## Phần 1 — Đà Nẵng (khai phá)\n")
    say("| Kịch bản | Mô hình | MdAPE (%) | R² | PPE10 (%) | n |\n|---|---|---|---|---|---|")
    for r in B1.itertuples():
        say(f"| {TEN_KB.get(r.kich_ban, r.kich_ban)} | {r.mo_hinh} | {vn0(r.MdAPE)} | {vn0(r.R2, 4)} | {vn0(r.PPE10, 1)} | {f'{r.n:,}'.replace(',', '.')} |")
if not H1.empty:
    say("\n| Kịch bản | So sánh | Δ MdAPE (điểm %) [KTC 95%] | p Holm (8) | ΔR² [KTC 95%] | ΔPPE10 | Đạt |\n|---|---|---|---|---|---|---|")
    for r in H1.itertuples():
        say(f"| {TEN_KB.get(r.kich_ban, r.kich_ban)} | {r.so_sanh} | {vn(r.dMdAPE)} [{vn(r.dMdAPE_lo)}; {vn(r.dMdAPE_hi)}] | {f'{r.p_MdAPE_holm:.3g}'.replace('.', ',')} | "
            f"{vn(r.dR2, 4)} [{vn(r.dR2_lo, 4)}; {vn(r.dR2_hi, 4)}] | {vn(r.dPPE10)} | {'có' if r.dat else 'không'} |")
if not MT1.empty:
    t = MT1[MT1.fold.astype(str) == "tong"]
    say("\nMô tả đặc trưng (Đà Nẵng): " + "; ".join(f"{TEN_KB.get(r.kich_ban)}: có giá trị {r.ty_le_co_gia_tri_kt:.0%} hàng kiểm tra, trung vị `lag_kc` "
                                                    f"kiểm tra {vn0(r.trung_vi_kc_kt)} km, học {vn0(r.trung_vi_kc_hoc)} km" for r in t.itertuples()) + ".")
    say(f"Kiểm rò rỉ: {int(t.kiem_so_mau.sum())} (đơn vị, nhóm) học được kiểm vét cạn → {int(t.kiem_lang_gieng_cung_nhom.sum())} láng giềng cùng nhóm loại trừ; "
        f"{int(t.kho_giao_don_vi_kiem_tra.sum())} đơn vị kiểm tra nằm trong kho.")
if chon:
    say(f"\n**Chọn biến thể (luật điểm 456):** {chon.get('chon')} — {chon.get('ly_do_chon', '')}.  \n**Phần 2:** {'chạy' if chon.get('chay_phan_2') else 'KHÔNG chạy'} — {chon.get('ly_do_phan_2')}.")
if not H2.empty:
    say("\n## Phần 2 — kiểm chứng (bộ HF, nền K5)\n")
    say("| Thành phố | Kịch bản | Mô hình | MdAPE (%) | R² | PPE10 (%) |\n|---|---|---|---|---|---|")
    for r in B2.itertuples():
        say(f"| {TEN_TP[r.thanh_pho]} | {TEN_KB[r.kich_ban]} | {r.mo_hinh} | {vn0(r.MdAPE)} | {vn0(r.R2, 4)} | {vn0(r.PPE10, 1)} |")
    say("\n| Thành phố | Kịch bản | So sánh | Δ MdAPE (điểm %) [KTC 95%] | p Holm (6) | ΔR² [KTC 95%] | Đạt |\n|---|---|---|---|---|---|---|")
    for r in H2.itertuples():
        say(f"| {TEN_TP[r.thanh_pho]} | {TEN_KB[r.kich_ban]} | {r.so_sanh} | {vn(r.dMdAPE)} [{vn(r.dMdAPE_lo)}; {vn(r.dMdAPE_hi)}] | {f'{r.p_MdAPE_holm:.3g}'.replace('.', ',')} | "
            f"{vn(r.dR2, 4)} [{vn(r.dR2_lo, 4)}; {vn(r.dR2_hi, 4)}] | {'có' if r.dat else 'không'} |")
if thieu2:
    say(f"\nThiếu ô phần 2 (lỗi hoặc chưa chạy): {thieu2}")

# ---------- đọc theo luật điểm 456 ----------
say("\n## Đọc theo luật điểm 456 (tự sinh)\n")
cv_ = chon.get("chon")
for kb in ("S2", "S3_02"):
    dn = H1[(H1.kich_ban == kb) & (H1.a == cv_)] if (not H1.empty and cv_) else pd.DataFrame()
    dn_dat = bool(dn.dat.iloc[0]) if len(dn) else False
    dn_khac = H1[(H1.kich_ban == kb) & H1.dat].a.tolist() if not H1.empty else []
    tps = [tp for tp in ("hn", "hcm") if not H2.empty and len(H2[(H2.thanh_pho == tp) & (H2.kich_ban == kb)]) and bool(H2[(H2.thanh_pho == tp) & (H2.kich_ban == kb)].dat.iloc[0])]
    if not dn_dat:
        kl = "Đà Nẵng không đạt với biến thể đã chọn" + (f" (biến thể đạt ở Đà Nẵng: {dn_khac})" if dn_khac else "") + " → không nói chung được"
    elif len(tps) == 2:
        kl = "Đà Nẵng đạt và đạt ở cả Hà Nội, TP. HCM → \"giá lân cận qua ranh có giá trị khi thưa\" (3/3 bộ)"
    elif len(tps) == 1:
        kl = f"Đà Nẵng đạt, đạt thêm ở {TEN_TP[tps[0]]} → \"đúng 2/3 bộ\""
    else:
        kl = "Đà Nẵng đạt, không thành phố kiểm chứng nào đạt" + ("" if not H2.empty else " (phần 2 không chạy)") + " → chỉ là khám phá Đà Nẵng"
    say(f"- {TEN_KB[kb]} ({cv_}): {kl}.")
if not H1.empty:
    s1 = H1[H1.kich_ban == "S1"]
    if len(s1):
        say("- S1 (chỉ mô tả): " + "; ".join(f"{r.a} {vn(r.dMdAPE)} [{vn(r.dMdAPE_lo)}; {vn(r.dMdAPE_hi)}] điểm %" for r in s1.itertuples()) + ".")

# ---------- so ước đoán (điểm 456; không sửa ước đoán) ----------
UD = {("dn", "S1"): (-0.4, 0.0), ("dn", "S3_10"): (-1.0, -0.2), ("dn", "S3_02"): (-2.0, -0.2), ("dn", "S2"): (-1.5, -0.3),
      ("hn", "S2"): (-1.0, -0.1), ("hcm", "S2"): (-1.0, -0.1), ("hn", "S3_02"): (-2.0, -0.3), ("hcm", "S3_02"): (-1.0, -0.1)}
say("\n## So ước đoán điểm 456 (Δ MdAPE của biến thể tốt hơn − nền, điểm %)\n")
say("| Bộ | Kịch bản | Ước đoán | Thực tế (biến thể) | Trong khoảng |\n|---|---|---|---|---|")
for (tp, kb), (lo, hi) in UD.items():
    H = H1.assign(thanh_pho="dn") if tp == "dn" else H2
    if H.empty or not ((H.thanh_pho == tp) & (H.kich_ban == kb)).any():
        say(f"| {TEN_TP[tp]} | {TEN_KB[kb]} | {vn0(lo, 1)} đến {vn0(hi, 1)} | (không có) | — |"); continue
    r = H[(H.thanh_pho == tp) & (H.kich_ban == kb)].sort_values("dMdAPE").iloc[0]
    say(f"| {TEN_TP[tp]} | {TEN_KB[kb]} | {vn0(lo, 1)} đến {vn0(hi, 1)} | {vn(r.dMdAPE)} ({r.a}) | {'đúng' if lo <= r.dMdAPE <= hi else 'sai'} |")
if not H1.empty:
    s2 = H1[H1.kich_ban == "S2"]
    if len(s2):
        r = s2.sort_values("dMdAPE").iloc[0]
        say(f"\nS2 Đà Nẵng ΔR² (biến thể tốt hơn {r.a}): ước đoán +0,003 đến +0,03; thực tế {vn(r.dR2, 4)} → {'đúng' if 0.003 <= r.dR2 <= 0.03 else 'sai'}.")
    for kb in ("S2", "S3_02"):
        x = H1[H1.kich_ban == kb].set_index("a")
        if {"J1", "J2"} <= set(x.index):
            ok = x.loc["J2", "dMdAPE"] <= x.loc["J1", "dMdAPE"]
            say(f"J2 ≥ J1 ở {TEN_KB[kb]} (ước đoán, tự tin thấp): J1 {vn(x.loc['J1', 'dMdAPE'])}, J2 {vn(x.loc['J2', 'dMdAPE'])} → {'đúng' if ok else 'sai'}.")
n_phep = (len(H1) if not H1.empty else 0) + (len(H2) if not H2.empty else 0)
say(f"\nSố phép thử: {n_phep} ({len(H1) if not H1.empty else 0} khai phá Đà Nẵng + {len(H2) if not H2.empty else 0} kiểm chứng). Hình: `{FIG}`.")
tmp = KQ + "j9_tom_tat.md.tmp"
open(tmp, "w", encoding="utf-8").write("\n".join(out) + "\n"); os.replace(tmp, KQ + "j9_tom_tat.md")
print(f"j9 xong ({time.time() - t0:.0f} s)")
