# geo_t T0a: tìm các ô S2 cấp 4 của Open Buildings v3 phủ tin (kể cả vành 150 m), HEAD từng file để biết dung lượng,
# chọn ô theo trần 6 GB (quá trần → các ô ít nhất chứa ≥ 80% số tin). Ra results/geo/t_o.csv. Không đọc giá.
# Chạy: python src/geo/t0a_o.py
import sys, time
sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd, requests
import t_lib as T

log = T.Log(T.RES + "t_log.txt")
log(f"\n===== T0a chọn ô {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
b = T.nap_tin()
log(f"Tin (phát triển + kiểm tra cuối mới, chỉ tọa độ): {len(b):,}; vùng: {b.vung.nunique()}")
tok = {}
for dx, dy in [(0, 0), (T.BK, 0), (-T.BK, 0), (0, T.BK), (0, -T.BK)]:
    lo, la = T.lonlat(b.X.values + dx, b.Y.values + dy)
    tok[(dx, dy)] = T.s2_cap4(lo, la)
chinh = pd.Series(tok[(0, 0)])
tat = sorted(set(np.concatenate(list(tok.values()))))
rows = []
for o in tat:
    r = requests.head(T.URL.format(o=o), timeout=60, allow_redirects=True)
    rows.append(dict(o=o, n_tin=int((chinh == o).sum()), n_vung=int(b.vung[(chinh == o).values].nunique()), http=r.status_code,
                     gb=int(r.headers.get("Content-Length", 0)) / 1e9, cho_range=r.headers.get("Accept-Ranges", "")))
R = pd.DataFrame(rows).sort_values("n_tin", ascending=False).reset_index(drop=True)
R["ti_le_tin"] = R.n_tin / len(b)
tong = R.gb[R.http == 200].sum()
if tong <= T.TRAN_GB:
    R["tai"] = (R.http == 200) & ((R.n_tin > 0) | True)
    ly_do = f"tổng {tong:.2f} GB ≤ trần {T.TRAN_GB} GB → tải mọi ô"
else:
    # quy tắc (ghi trước khi tải): trong mọi tập con ô có tổng ≤ trần, lấy tập chứa nhiều tin nhất (hòa → nhẹ hơn); phải ≥ 80% số tin
    import itertools
    ok = [i for i in R.index if R.http[i] == 200]; tot = (-1.0, 0.0, ())
    for k in range(1, len(ok) + 1):
        for S in itertools.combinations(ok, k):
            gb = R.gb[list(S)].sum(); cs = R.ti_le_tin[list(S)].sum()
            if gb <= T.TRAN_GB and (cs, -gb) > (tot[0], -tot[1]):
                tot = (cs, gb, S)
    cs, gb, S = tot
    R["tai"] = R.index.isin(S)
    assert cs >= 0.80, "không tập ô nào ≤ trần mà chứa ≥ 80% số tin"
    ly_do = f"tổng {tong:.2f} GB > trần {T.TRAN_GB} GB → tải tập ô chứa nhiều tin nhất trong trần: {list(R.o[list(S)])}, {cs:.1%} số tin ({gb:.2f} GB)"
R.to_csv(T.RES + "t_o.csv", index=False, encoding="utf-8-sig")
log(R.round(3).to_string(index=False)); log(ly_do)
v = b.assign(o=chinh.values).groupby("vung").o.agg(lambda s: ",".join(sorted(set(s))))
log("Ô theo vùng:\n" + v.to_string())
