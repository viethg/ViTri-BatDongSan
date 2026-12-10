# Kiểm tra theo yêu cầu mentor (10/11/2026). Chỉ đo, không đổi df_scope hay mô hình.
# Chạy: python src/w2/step_mentor_checks.py C   (diện tích đất hay sàn, nhóm nhà)
#       python src/w2/step_mentor_checks.py BA  (VIF, độ rộng đường theo nhóm, Pearson vs Spearman + hình)
# Đầu ra: results/w2/mentor_*.csv, results/w2/log_mentor_*.txt, figures/fig_pearson_spearman_gap.png
import re, sys
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import load_base, SEED

PART = sys.argv[1] if len(sys.argv) > 1 else "C"
b = load_base()                      # y = ln(giá/m², triệu đồng); cột đặc trưng đã hợp nhất (gốc trước, regex bổ sung)
d = pd.read_parquet("df_scope.parquet", columns=["description", "name", "area", "frontage_width", "road_width", "floor_count",
                                                  "bedroom_count", "bathroom_count", "property_type_name"])
assert len(d) == len(b)
b["desc"] = d.description.fillna("").values
b["area"] = d.area.values
b["ppm"] = np.exp(b.y)
HOUSE = ["Nhà", "Biệt thự/Nhà liền kề", "Shophouse"]
log = open(f"results/w2/log_mentor_{PART}.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=log, flush=True)

# ---------- số m² trong mô tả ----------
NUM = r"(\d{1,3}(?:[.,]\d{3})+|\d+(?:[.,]\d+)?)"
RE_M2 = re.compile(NUM + r"\s*(?:m2|m²|m\^2|mét\s*vuông|met\s*vuong|m\s*vuông)", re.IGNORECASE)
def to_num(s):
    if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", s):        # 1.200 hoặc 1,200 → nghìn
        return float(re.sub(r"[.,]", "", s))
    return float(s.replace(",", "."))
def m2_values(t):
    return [to_num(m.group(1)) for m in RE_M2.finditer(t)]
close = lambda a, v, tol: abs(a - v) <= tol * max(a, 1e-9)

KW = {"DTSD": r"\bDTSD\b", "diện tích sử dụng": r"diện\s*tích\s*sử\s*dụng", "tổng diện tích sàn": r"tổng\s*(?:diện\s*tích|dt)\s*sàn",
      "DT sàn / diện tích sàn": r"\b(?:DT|diện\s*tích)\s*sàn", "sàn (mọi nghĩa)": r"\bsàn\b", "DT đất / diện tích đất": r"\b(?:DT|diện\s*tích)\s*đất"}
# con số đứng ngay sau nhãn sàn hoặc nhãn đất (trong 20 ký tự không phải chữ số)
RE_FLOOR_LAB = re.compile(r"(?:\bDTSD\b|diện\s*tích\s*sử\s*dụng|tổng\s*(?:diện\s*tích|dt)\s*sàn|\b(?:DT|diện\s*tích)\s*sàn|\bDTS\b)[^\d]{0,20}?" + NUM, re.IGNORECASE)
RE_LAND_LAB = re.compile(r"(?:\b(?:DT|diện\s*tích)\s*(?:đất|công\s*nhận|sổ|thổ\s*cư)|\bDTCN\b)[^\d]{0,20}?" + NUM, re.IGNORECASE)


def snippet(t, pats, w=80):
    for p in pats:
        m = re.search(p, t, re.IGNORECASE)
        if m:
            return t[max(0, m.start() - w): m.end() + w].replace("\n", " ")
    return t[:160].replace("\n", " ")


if PART == "C":
    h = b[b.loai.isin(HOUSE)].copy()
    say(f"Nhóm nhà: {len(h):,} tin | theo loại: {h.loai.value_counts().to_dict()}")

    # C1. chiều sâu suy ra = diện tích / mặt tiền (mặt tiền hợp nhất: gốc trước, regex bổ sung)
    say("\n=== C1. Chiều sâu suy ra = diện tích / mặt tiền ===")
    rows = []
    for loai, g in [("Tất cả nhà", h)] + [(k, h[h.loai == k]) for k in HOUSE]:
        f = g[g.frontage_width > 0]
        dep = f.area / f.frontage_width
        q = dep.quantile([0.1, 0.5, 0.9, 0.99])
        r = dict(loai=loai, n_co_mat_tien=len(f), p10=q[0.1], trung_vi=q[0.5], p90=q[0.9], p99=q[0.99])
        for k in (30, 40, 60):
            r[f"n_sau_gt_{k}"] = int((dep > k).sum()); r[f"pct_sau_gt_{k}"] = round((dep > k).mean() * 100, 2)
        rows.append(r)
    C1 = pd.DataFrame(rows); say(C1.round(1).to_string(index=False)); C1.to_csv("results/w2/mentor_C1_chieu_sau.csv", index=False, encoding="utf-8-sig")
    h["sau"] = np.where(h.frontage_width > 0, h.area / h.frontage_width, np.nan)

    # C2. từ khóa và số m² trong mô tả
    say("\n=== C2. Từ khóa trong mô tả và số m² ===")
    vals = h.desc.map(m2_values)
    def distinct(v):
        out = []
        for x in sorted(v):
            if x >= 10 and not any(close(x, y, 0.02) for y in out):
                out.append(x)
        return out
    dv = vals.map(distinct)
    h["n_so_m2"] = dv.map(len)
    rows = []
    for loai, g in [("Tất cả nhà", h)] + [(k, h[h.loai == k]) for k in HOUSE]:
        r = dict(loai=loai, n=len(g))
        for k, p in KW.items():
            c = g.desc.map(lambda t: re.search(p, t, re.IGNORECASE) is not None)
            r[k] = f"{int(c.sum()):,} ({c.mean() * 100:.1f}%)"
        two = g[g.n_so_m2 >= 2]
        lg = [close(a, max(v), 0.02) for a, v in zip(two.area, dv[two.index])]
        sm = [close(a, min(v), 0.02) for a, v in zip(two.area, dv[two.index])]
        r["≥2 số m² khác nhau"] = f"{len(two):,} ({len(two) / len(g) * 100:.1f}%)"
        r["trong đó cột DT = số lớn nhất"] = f"{np.mean(lg) * 100:.1f}%" if len(two) else "-"
        r["= số nhỏ nhất"] = f"{np.mean(sm) * 100:.1f}%" if len(two) else "-"
        rows.append(r)
    C2 = pd.DataFrame(rows); say(C2.T.to_string()); C2.to_csv("results/w2/mentor_C2_tu_khoa.csv", index=False, encoding="utf-8-sig")

    # nhãn rõ: con số đứng sau nhãn sàn / nhãn đất
    fl = h.desc.map(lambda t: [to_num(m.group(1)) for m in RE_FLOOR_LAB.finditer(t)])
    ld = h.desc.map(lambda t: [to_num(m.group(1)) for m in RE_LAND_LAB.finditer(t)])
    h["dt_bang_so_san"] = [any(close(a, v, 0.02) for v in vs if v >= 10) for a, vs in zip(h.area, fl)]
    h["dt_bang_so_dat"] = [any(close(a, v, 0.02) for v in vs if v >= 10) for a, vs in zip(h.area, ld)]
    h["co_nhan_san"] = fl.map(lambda v: any(x >= 10 for x in v))
    h["co_nhan_dat"] = ld.map(lambda v: any(x >= 10 for x in v))
    say(f"\nCó con số sau nhãn sàn (DTSD/diện tích sử dụng/sàn): {int(h.co_nhan_san.sum()):,}; trong đó cột diện tích = số sàn: {int(h.dt_bang_so_san.sum()):,}")
    say(f"Có con số sau nhãn đất (DT đất/công nhận/sổ/thổ cư): {int(h.co_nhan_dat.sum()):,}; trong đó cột diện tích = số đất: {int(h.dt_bang_so_dat.sum()):,}")
    say(f"Cột diện tích = số sàn VÀ ≠ số đất (nhãn rõ cả hai): {int((h.dt_bang_so_san & h.co_nhan_dat & ~h.dt_bang_so_dat).sum()):,}")

    # C3. diện tích ≈ số tầng × một con số m² khác (≤ 5%), số tầng ≥ 2
    def floors_match(a, fc, v):
        if not (fc >= 2):
            return False
        return any((not close(a, x, 0.05)) and close(a, fc * x, 0.05) for x in v if x >= 10)
    h["dt_bang_tang_x_so"] = [floors_match(a, fc, v) for a, fc, v in zip(h.area, h.floor_count, dv)]
    say(f"\n=== C3. Diện tích ≈ số tầng × số m² khác (±5%, số tầng ≥ 2, số tầng hợp nhất gốc+regex) ===")
    for loai, g in [("Tất cả nhà", h)] + [(k, h[h.loai == k]) for k in HOUSE]:
        say(f"  {loai}: {int(g.dt_bang_tang_x_so.sum()):,} / {len(g):,} ({g.dt_bang_tang_x_so.mean() * 100:.2f}%) | trong số tin có ≥1 số m² khác và số tầng ≥ 2: {int(g.dt_bang_tang_x_so.sum()):,} / {int(((g.n_so_m2 >= 1) & (g.floor_count >= 2)).sum()):,}")

    # C5. tổng hợp tin nghi
    # không nghi nếu cột diện tích bằng đúng con số có nhãn "đất" (ví dụ biệt thự 1128 m² đất, 2 tầng × 570 m² xây dựng)
    h["nghi_manh"] = (h.dt_bang_tang_x_so | h.dt_bang_so_san) & ~h.dt_bang_so_dat
    h["nghi_yeu_sau60"] = h.sau > 60
    say("\n=== C5. Tin nghi là diện tích sàn ===")
    for loai, g in [("Tất cả nhà", h)] + [(k, h[h.loai == k]) for k in HOUSE]:
        say(f"  {loai}: nghi mạnh {int(g.nghi_manh.sum()):,} ({g.nghi_manh.mean() * 100:.2f}%) | chỉ dựa chiều sâu > 60 m: {int((g.nghi_yeu_sau60 & ~g.nghi_manh).sum()):,} | hợp: {int((g.nghi_manh | g.nghi_yeu_sau60).sum()):,} ({(g.nghi_manh | g.nghi_yeu_sau60).mean() * 100:.2f}%)")

    # ảnh hưởng: ln giá/m² của tin nghi trừ trung vị ln giá/m² của tin KHÔNG nghi cùng đơn vị
    for lab, mask in [("nghi mạnh", h.nghi_manh), ("chiều sâu > 60 m (không kể nghi mạnh)", h.nghi_yeu_sau60 & ~h.nghi_manh)]:
        ref = h[~h.nghi_manh & ~h.nghi_yeu_sau60].groupby("unit_cv").y.agg(["median", "size"])
        s = h[mask].join(ref, on="unit_cv")
        s = s[s["size"] >= 3]
        dlt = s.y - s["median"]
        say(f"  Ảnh hưởng ({lab}): {len(s):,} tin ở đơn vị có ≥ 3 tin không nghi | chênh ln trung vị {dlt.median():+.3f} (giá/m² ×{np.exp(dlt.median()):.2f}) | "
            f"25%–75%: {dlt.quantile(0.25):+.3f} đến {dlt.quantile(0.75):+.3f} | giá/m² trung vị nhóm nghi {s.ppm.median():.1f} so với phần còn lại cùng đơn vị {np.exp(s['median']).median():.1f} triệu/m²")

    # C4. 20 ví dụ đáng ngờ nhất
    h["diem"] = (2 * h.dt_bang_tang_x_so + 2 * h.dt_bang_so_san + (h.sau > 40).astype(int) + (h.sau > 60).astype(int)) * (~h.dt_bang_so_dat)
    top = h[h.diem > 0].sort_values(["diem", "sau"], ascending=False).head(20)
    say("\n=== C4. 20 ví dụ đáng ngờ nhất ===")
    for _, r in top.iterrows():
        sn = snippet(r.desc, [r"\bDTSD\b|diện\s*tích\s*sử\s*dụng|tổng\s*(?:diện\s*tích|dt)\s*sàn|\b(?:DT|diện\s*tích)\s*sàn", r"\b(?:DT|diện\s*tích)\s*đất", RE_M2.pattern])
        say(f"- id {r.id} | {r.loai} | DT {r.area:g} m² | MT {r.frontage_width if r.frontage_width == r.frontage_width else '—'} m | sâu {r.sau:.0f} m | tầng {r.floor_count if r.floor_count == r.floor_count else '—'} | "
            f"{r.ppm:.1f} tr/m² | tầng×số: {r.dt_bang_tang_x_so} | DT=số sàn: {bool(r.dt_bang_so_san)} | số m² trong mô tả: {dv[_]}")
        say(f"    «{sn}»")
    h[["scope_row", "id", "loai", "area", "frontage_width", "floor_count", "sau", "ppm", "n_so_m2", "dt_bang_so_san", "dt_bang_so_dat",
       "dt_bang_tang_x_so", "nghi_manh", "nghi_yeu_sau60"]].to_parquet("results/w2/mentor_C_flags.parquet")

if PART == "BA":
    from scipy.stats import pearsonr, spearmanr, skew
    b["nhom"] = np.where(b.loai == "Đất", "Đất", "Nhà")
    raw = d.copy()                                       # cột GỐC của df_scope, như R5
    raw["nhom"] = b.nhom.values
    raw["ln_ppm"] = b.y.values
    pos_log = lambda s: np.log(s.where(s > 0))           # ≤ 0 coi là thiếu (log không xác định)

    # ---------- B2. Pearson r và 1/(1−r²) cho hai cặp, mọi tin có mặt tiền > 0 ----------
    say("=== B2. Cặp diện tích – mặt tiền: Pearson r và 1/(1−r²) (VIF của cặp hai biến) ===")
    rows = []
    for src, fr in [("cột gốc", raw.frontage_width), ("hợp nhất gốc + regex", b.frontage_width)]:
        for g in ["Nhà", "Đất"]:
            m = (b.nhom == g).values & (fr > 0).values
            la = np.log(b.area.values[m]); f = fr.values[m]
            for lab, x in [("ln mặt tiền", np.log(f)), ("mặt tiền/√diện tích", f / np.sqrt(b.area.values[m]))]:
                r = pearsonr(la, x)[0]
                rows.append(dict(nguon_mat_tien=src, nhom=g, cap=f"ln diện tích – {lab}", n=int(m.sum()), r=round(r, 3), vif_cap=round(1 / (1 - r * r), 3)))
    B2 = pd.DataFrame(rows); say(B2.to_string(index=False)); B2.to_csv("results/w2/mentor_B2_cap.csv", index=False, encoding="utf-8-sig")

    # ---------- B3. VIF bộ đặc trưng số của mô hình nền ----------
    def vif(X):
        X = np.asarray(X, float); out = []
        for j in range(X.shape[1]):
            yy = X[:, j]; Z = np.column_stack([np.ones(len(X)), np.delete(X, j, axis=1)])
            beta, *_ = np.linalg.lstsq(Z, yy, rcond=None); res = yy - Z @ beta
            out.append(1 / (res @ res / ((yy - yy.mean()) @ (yy - yy.mean()))))
        return out
    say("\n=== B3. VIF bộ đặc trưng số của mô hình nền (giá trị hợp nhất: cột gốc trước, regex bổ sung; chỉ tin đủ mọi cột) ===")
    VLAB = {"ln_area": "ln diện tích", "mt_tren_can_dt": "mặt tiền/√diện tích", "ln_road": "ln độ rộng đường",
            "floor_count": "số tầng", "bedroom_count": "phòng ngủ", "bathroom_count": "phòng tắm"}
    rows = []
    for g, cols in [("Nhà", list(VLAB)), ("Đất", list(VLAB)), ("Đất", ["ln_area", "mt_tren_can_dt", "ln_road"])]:
        h = b[b.nhom == g][cols].replace([np.inf, -np.inf], np.nan).dropna()
        v = vif(h.values) if len(h) > len(cols) + 5 else [np.nan] * len(cols)
        r = dict(nhom=g, bo=", ".join(VLAB[c] for c in cols), n=len(h), n_nhom=int((b.nhom == g).sum()))
        r |= {VLAB[c]: round(x, 2) for c, x in zip(cols, v)}
        rows.append(r)
    B3 = pd.DataFrame(rows); say(B3.to_string(index=False)); B3.to_csv("results/w2/mentor_B3_vif.csv", index=False, encoding="utf-8-sig")
    for c in ["frontage_width", "road_width", "floor_count", "bedroom_count", "bathroom_count"]:
        say(f"  nguồn {c}:", {g: b[b.nhom == g][f"{c}_nguon"].value_counts().to_dict() for g in ["Nhà", "Đất"]})

    # ---------- B4. Độ rộng đường theo nhóm (đề xuất, chưa đưa vào mô hình) ----------
    say("\n=== B4. Độ rộng đường theo nhóm (giá trị hợp nhất) ===")
    bins = [0, 3, 5, 7.5, 10.5, np.inf]; labs = ["< 3 m", "3 – < 5 m", "5 – < 7,5 m", "7,5 – < 10,5 m", "≥ 10,5 m"]
    rw = b.road_width.where(b.road_width > 0)
    b["nhom_duong"] = pd.cut(rw, bins, right=False, labels=labs).astype(object).fillna("Thiếu")
    rows = []
    for g in ["Nhà", "Đất"]:
        s = b[b.nhom == g]
        for k in labs + ["Thiếu"]:
            t = s[s.nhom_duong == k]
            rows.append(dict(nhom=g, do_rong_duong=k, n=len(t), pct=round(len(t) / len(s) * 100, 1), gia_m2_trung_vi=round(t.ppm.median(), 1)))
    B4 = pd.DataFrame(rows); say(B4.to_string(index=False)); B4.to_csv("results/w2/mentor_B4_duong.csv", index=False, encoding="utf-8-sig")

    # ---------- A. Pearson vs Spearman trên cùng tập tin (cặp đủ giá trị), cột gốc như hình Spearman cũ ----------
    say("\n=== A. Pearson vs Spearman (cột gốc; ≤ 0 coi là thiếu trước khi lấy log) ===")
    raw["ln_area"] = np.log(raw.area); raw["ln_front"] = pos_log(raw.frontage_width); raw["ln_road"] = pos_log(raw.road_width)
    say("  Số tin có giá trị ≤ 0 (hình cũ: log = −∞, Spearman vẫn xếp hạng):",
        {c: int((raw[c] <= 0).sum()) for c in ["frontage_width", "road_width", "floor_count", "bedroom_count", "bathroom_count"]})
    ALAB = {"ln_area": "ln(diện tích)", "ln_front": "ln(mặt tiền)", "ln_road": "ln(độ rộng đường)", "floor_count": "số tầng",
            "bedroom_count": "số phòng ngủ", "bathroom_count": "số phòng tắm", "ln_ppm": "ln(giá/m²)"}
    FE = {"Nhà": ["ln_area", "ln_front", "ln_road", "floor_count", "bedroom_count", "bathroom_count", "ln_ppm"],
          "Đất": ["ln_area", "ln_front", "ln_road", "ln_ppm"]}
    rows = []
    for g, cols in FE.items():
        s = raw[raw.nhom == g]
        for i, a in enumerate(cols):
            for c in cols[i + 1:]:
                t = s[[a, c]].dropna()
                if len(t) < 30:
                    continue
                p, sp = pearsonr(t[a], t[c])[0], spearmanr(t[a], t[c])[0]
                lo = t.quantile(0.01); hi = t.quantile(0.99)
                tt = t[(t[a].between(lo[a], hi[a])) & (t[c].between(lo[c], hi[c]))]
                pt = pearsonr(tt[a], tt[c])[0]
                rows.append(dict(nhom=g, a=a, c=c, cap=f"{ALAB[a]} – {ALAB[c]}", n=len(t), pearson=round(p, 3), spearman=round(sp, 3),
                                 chenh=round(sp - p, 3), pearson_cat_1_99=round(pt, 3), n_cat=len(tt),
                                 lech_a=round(skew(t[a]), 2), lech_c=round(skew(t[c]), 2), so_gia_tri_a=t[a].nunique(), so_gia_tri_c=t[c].nunique()))
    A = pd.DataFrame(rows)
    say(A[["nhom", "cap", "n", "pearson", "spearman", "chenh", "pearson_cat_1_99", "lech_a", "lech_c"]].to_string(index=False))
    A.to_csv("results/w2/mentor_A_pearson_spearman.csv", index=False, encoding="utf-8-sig")

    gap = A[A.chenh.abs() > 0.10].reset_index(drop=True)
    say(f"\nCặp chênh > 0,10: {len(gap)}")
    if len(gap):
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
        INK, MUTED, GRID, BLUE, ACC = "#1f2937", "#6b7280", "#e5e7eb", "#3b82c4", "#c2410c"
        k = len(gap); ncol = min(3, k); nrow = int(np.ceil(k / ncol))
        fig, axs = plt.subplots(nrow, ncol, figsize=(5.2 * ncol, 4.4 * nrow), squeeze=False)
        rng = np.random.default_rng(SEED)
        for ax, (_, r) in zip(axs.flat, gap.iterrows()):
            t = raw[raw.nhom == r.nhom][[r.a, r.c]].dropna()
            sm = t.sample(min(6000, len(t)), random_state=SEED)
            jx = rng.uniform(-0.15, 0.15, len(sm)) if r.so_gia_tri_a < 30 else 0
            jy = rng.uniform(-0.15, 0.15, len(sm)) if r.so_gia_tri_c < 30 else 0
            ax.scatter(sm[r.a] + jx, sm[r.c] + jy, s=4, alpha=0.18, color=BLUE, linewidths=0)
            # đường trung vị theo 20 nhóm phân vị của trục ngang: lộ hình dạng quan hệ
            qb = pd.qcut(t[r.a].rank(method="first"), 20, labels=False)
            md = t.groupby(qb).agg(x=(r.a, "median"), y=(r.c, "median"))
            ax.plot(md.x, md.y, color=ACC, lw=2, label="Trung vị theo nhóm")
            ax.set_xlabel(ALAB[r.a], color=MUTED); ax.set_ylabel(ALAB[r.c], color=MUTED)
            vn = lambda x: f"{x:.2f}".replace(".", ",")
            n_vn = f"{r.n:,}".replace(",", ".")
            ax.set_title(f"{r.nhom}: Pearson {vn(r.pearson)}; Spearman {vn(r.spearman)} (n = {n_vn})", loc="left", fontsize=10.5, color=INK)
            ax.tick_params(colors=MUTED); ax.grid(color=GRID, lw=0.6); ax.set_axisbelow(True)
        for ax in list(axs.flat)[k:]:
            ax.axis("off")
        axs.flat[0].legend(frameon=False, fontsize=9, loc="upper left")
        fig.suptitle("Các cặp có Pearson và Spearman chênh nhau hơn 0,10 (điểm: tối đa 6.000 tin lấy ngẫu nhiên)", x=0.01, ha="left", fontsize=12.5, color=INK, fontweight="bold")
        fig.tight_layout(); fig.savefig("figures/fig_pearson_spearman_gap.png", dpi=220); plt.close(fig)
        say("Đã lưu figures/fig_pearson_spearman_gap.png")
log.close()
