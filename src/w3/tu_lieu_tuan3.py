# Tư liệu báo cáo tuần 3 (không chạy mô hình nào; chỉ đọc số đã có).
#   hinh   : figures/fig_w3_anh_tong.png: ΔR² và KTC 95% của các biến thể ảnh (M1, M2, M3, M4, M6, v5 − v4, D1, D2, E1, E2).
#   tu_lieu: docs/w3/tu_lieu_bao_cao_tuan3.md: chép nguyên từ sổ, results_summary, decision_log; bảng số phép thử tuần 3.
# Chạy từ thư mục gốc: PYTHONIOENCODING=utf-8 C:\Users\ADMIN\miniconda3\python.exe src/w3/tu_lieu_tuan3.py <chế độ>
import sys, re
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/w3"
MODE = sys.argv[1]

if MODE == "hinh":
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    t1 = pd.read_csv(OUT / "t1_anh.csv", encoding="utf-8-sig").set_index("phep")
    t2 = pd.read_csv(OUT / "t2_dinov3.csv", encoding="utf-8-sig").set_index("phep")
    t9 = pd.read_csv(OUT / "t9_anh06.csv", encoding="utf-8-sig").set_index("phep")
    DONG = [("M1", t1, "M1", "ResNet50 (Sentinel-2)\nthêm vào v4"),
            ("M2", t1, "M2", "Chỉ số phổ\nthêm vào v4"),
            ("M3", t1, "M3", "Địa hình\nthêm vào v4"),
            ("v5 − v4", t1, "v5 − v4 (tuần 2)", "55 cột ảnh\nthêm vào v4\n(tuần 2)"),
            ("M4", t1, "M4", "55 cột ảnh\nthêm vào v3"),
            ("M6", t1, "M6", "55 cột ảnh\nthêm vào v2"),
            ("D1", t2, "D1", "DINOv3\n(Sentinel-2)\nthêm vào v4"),
            ("D2", t2, "D2", "DINOv3 so với\nResNet50\n(Sentinel-2)"),
            ("E1", t9, "E1", "DINOv3\n(ảnh 0,6 m)\nthêm vào v4"),
            ("E2", t9, "E2", "Ảnh 0,6 m so\nvới Sentinel-2\n(DINOv3)")]
    d = np.array([t.loc[k, "dR2"] for _, t, k, _ in DONG])
    lo = np.array([t.loc[k, "lo"] for _, t, k, _ in DONG])
    hi = np.array([t.loc[k, "hi"] for _, t, k, _ in DONG])
    fig, ax = plt.subplots(figsize=(13, 5.6))
    x = np.arange(len(DONG))
    ax.bar(x, d, color="#4a78b5", width=0.6)
    ax.errorbar(x, d, yerr=[d - lo, hi - d], fmt="none", ecolor="black", capsize=4, lw=1)
    ax.axhline(0, color="black", lw=0.8)
    ax.set_xticks(x); ax.set_xticklabels([n for *_, n in DONG], fontsize=8)
    ax.set_ylabel("Mức thay đổi R² của ln(giá/m²)\n(vạch: khoảng tin cậy 95%)")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.3f}".replace(".", ",")))
    fig.tight_layout()
    fig.savefig(ROOT / "figures/fig_w3_anh_tong.png", dpi=200)
    print("Đã lưu figures/fig_w3_anh_tong.png")

if MODE == "tu_lieu":
    so = (ROOT / "docs/w3/SO_VIEC_TUAN3.md").read_text(encoding="utf-8")
    rs = (ROOT / "results_summary.md").read_text(encoding="utf-8")
    dl = (ROOT / "decision_log.md").read_text(encoding="utf-8")
    bang = so[so.index("## 2. Bảng tổng"):so.index("## 3. Khuôn của một mục")].rstrip().rstrip("-").rstrip()
    muc = so[so.index("### T0. Kiểm mốc v6"):]
    i_ab = rs.index("## AB. Tuần 3")
    j_ab = rs.find("\n## ", i_ab + 1)                   # tiêu đề cấp 2 kế tiếp sau mục AB (hết mục AB)
    ab = rs[i_ab:j_ab if j_ab > 0 else len(rs)].rstrip()
    assert "### AB9." in ab, "mục AB thiếu bảng T10"
    dq = dl[dl.index("## 17/11/2026: quyết định đầu tuần 3"):].rstrip()
    t9 = pd.read_csv(OUT / "t9_anh06.csv", encoding="utf-8-sig")
    n9 = len(t9) - 2                                    # trừ hai dòng đặt cạnh (M1, D1)
    t9_so_v6 = "có" if n9 == 3 else "không"
    pt = [("T0", "Kiểm mốc v6", "phép đo", 0), ("T1", "Tách đóng góp của ảnh (M1–M6)", "mô tả", 6),
          ("T2", "DINOv3 so với ResNet50 (D1, D2)", "mô tả", 2), ("T3", "XGBoost so với v6", "so theo cặp", 1),
          ("T4", "Ranh giới phường, định vị đơn vị, chấm tay", "phép đo", 0), ("T6", "OSM nhiều bán kính so với v6", "so theo cặp", 1),
          ("T7", "Nhãn tay 50 tin cho regex", "phép đo", 0), ("T9", "Ảnh 0,6 m (E1, E2)", "mô tả", 2),
          ("T10", "Chỉ số thang gốc", "chỉ số phụ", 0)]
    if n9 == 3:
        pt.append(("T9", "(v6 + ảnh 0,6 m) − v6 (có điều kiện)", "so theo cặp", 1))
    bang_pt = "| Việc | Nội dung | Loại | Số phép thử |\n|---|---|---|---:|\n" + "\n".join(f"| {a} | {b} | {c} | {d} |" for a, b, c, d in pt)
    tong = sum(d for *_, d in pt); mt = sum(d for _, _, c, d in pt if c == "mô tả"); sc = sum(d for _, _, c, d in pt if c == "so theo cặp")
    bang_pt += f"\n| **Tổng tuần 3** | | {mt} mô tả, {sc} so theo cặp | **{tong}** |"
    md = ("# Tư liệu báo cáo tuần 3\n\n"
          "Chép nguyên từ `docs/w3/SO_VIEC_TUAN3.md`, `results_summary.md` (mục AB đến hết) và `decision_log.md` (mục 17/11/2026 đến hết); không diễn giải. "
          "Tạo bởi `src/w3/tu_lieu_tuan3.py`.\n\n"
          "Hình: `figures/fig_w3_anh_tong.png` (các biến thể ảnh), `figures/fig_w3_t4_dinh_vi.png` (định vị đơn vị).\n\n"
          "---\n\n# Phần 1. Sổ việc: bảng tổng\n\n" + bang.replace("## 2. Bảng tổng", "").strip() +
          "\n\n---\n\n# Phần 2. Sổ việc: các mục T0–T10\n\n" + muc.strip() +
          "\n\n---\n\n# Phần 3. Số phép thử tuần 3 theo từng việc\n\n" + bang_pt +
          f"\n\nPhép đo (T0, T4, T7) và chỉ số phụ (T10) không tính (decision_log điểm 87, 155, 182). Phép so có điều kiện của T2 không chạy; của T9: {t9_so_v6} chạy.\n"
          "\n---\n\n# Phần 4. results_summary.md, mục AB đến hết\n\n" + ab +
          "\n\n---\n\n# Phần 5. decision_log.md, mục 17/11/2026 đến hết\n\n" + dq + "\n")
    (ROOT / "docs/w3/tu_lieu_bao_cao_tuan3.md").write_text(md, encoding="utf-8")
    print(f"Đã lưu docs/w3/tu_lieu_bao_cao_tuan3.md ({len(md):,} ký tự); tổng phép thử tuần 3: {tong}")
