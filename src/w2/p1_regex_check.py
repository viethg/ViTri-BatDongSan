# Giai đoạn 2 (mục B4, PROTOCOL 3.4): kiểm regex MỚI trên 40 tin holdout và 150 tin mẫu, dung sai 0,1 m cho mét; tầng/phòng khớp đúng.
# NHÃN LÀ NHÃN LLM ĐỌC VĂN BẢN (src/w2/step_regex_holdout.py, src/w2/step_prelabel.py), KHÔNG PHẢI NHÃN NGƯỜI.
# Nhãn đọc nguyên văn từ hai script cũ bằng ast (không chép tay). Mẫu 150 tin đã dùng để sửa regex nên số khớp trên mẫu này lạc quan.
# Chạy: python src/w2/p1_regex_check.py → results/w2/holdout_check_p1.csv, results/w2/prelabel_check_p1.csv, results/w2/log_p1_regex_check.txt
import ast, sys
import numpy as np, pandas as pd
sys.path.insert(0, "src/lib")
import regex_extract as rex

LOG = open("results/w2/log_p1_regex_check.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

def labels(path):
    for node in ast.parse(open(path, encoding="utf-8").read()).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == "L":
            return eval(compile(ast.Expression(node.value), path, "eval"), {"_": None})
TOL_M = 0.1
tab = pd.read_parquet("data/interim/tab_features_p1.parquet").set_index("id")

def check(name, d, L, cols, specs):
    lab = pd.DataFrame([L[i] for i in d.id], columns=cols, index=d.id).astype(float)
    ex = pd.DataFrame([rex.extract(a, b) for a, b in zip(d["name"], d["description"])], index=d.id)
    t = tab.reindex(d.id)
    in_p1 = d.id.isin(tab.index).values
    nha = (d.property_type_name != "Đất").values
    rows = []
    for lc, rc, mc, ten, tol, house_only in specs:
        m = nha if house_only else np.ones(len(d), bool)
        y = lab[lc].values
        for nguon, p, mm in [("regex mới", ex[rc].values, m), ("hợp nhất p1", t[mc].values, m & in_p1)]:
            yy, pp = y[mm], p[mm].astype(float)
            hl, hp = ~np.isnan(yy), ~np.isnan(pp)
            ok = np.abs(yy - pp) <= tol + 1e-9
            rows.append(dict(mau=name, dac_trung=ten, nguon=nguon, n=int(mm.sum()), nhan_co=int(hl.sum()), nguon_co=int(hp.sum()), ca_hai=int((hl & hp).sum()),
                             khop_khi_ca_hai_pct=round(ok[hl & hp].mean() * 100, 1) if (hl & hp).any() else np.nan,
                             tim_duoc_pct=round((hl & hp & ok).sum() / max(hl.sum(), 1) * 100, 1), nguon_co_ma_nhan_trong=int((hp & ~hl).sum())))
        yy, pp = y[m], ex[rc].values[m]
        bad = np.flatnonzero((~np.isnan(yy) & ~(~np.isnan(pp) & (np.abs(yy - pp) <= tol + 1e-9))) | (np.isnan(yy) & ~np.isnan(pp)))
        if len(bad):
            say(f"  {name} | {ten} | regex sai/bỏ sót: " + "; ".join(f"{d.id.values[m][i]} nhãn {yy[i]:g} regex {pp[i]:g}" for i in bad))
    return pd.DataFrame(rows)

SPEC = lambda f, r, fl, bd, bt: [(f, "re_frontage", "frontage_width", "Mặt tiền", TOL_M, False), (r, "re_road_width", "road_width", "Độ rộng đường", TOL_M, False),
                                 (fl, "re_floors", "floor_count", "Số tầng (nhà)", 0, True), (bd, "re_bedrooms", "bedroom_count", "Phòng ngủ (nhà)", 0, True),
                                 (bt, "re_bathrooms", "bathroom_count", "Phòng vệ sinh (nhà)", 0, True)]
hd = pd.read_csv("results/w2/holdout_sample.csv")
H = check("holdout 40", hd, labels("src/w2/step_regex_holdout.py"), ["f", "r", "fl", "bd", "bt", "goc"], SPEC("f", "r", "fl", "bd", "bt"))
H.to_csv("results/w2/holdout_check_p1.csv", index=False, encoding="utf-8-sig")
ls = pd.read_csv("data/labels/label_sample.csv")
P = check("mẫu 150", ls, labels("src/w2/step_prelabel.py"), ["frontage_m", "road_width_m", "floor_count", "bedroom_count", "bathroom_count", "is_corner", "is_level4", "co_so"],
          SPEC("frontage_m", "road_width_m", "floor_count", "bedroom_count", "bathroom_count"))
P.to_csv("results/w2/prelabel_check_p1.csv", index=False, encoding="utf-8-sig")
say("\nNhãn LLM (KHÔNG phải nhãn người); dung sai 0,1 m:")
say(pd.concat([H, P]).to_string(index=False))
LOG.close()
