# geo_i bước 2: mỗi (hướng, bậc) học LightGBM PARAMS_V4 (seed 42, n_jobs 3) trên phần CV của hai thành phố nguồn
# (TP. HCM, Hà Nội rút ngẫu nhiên tối đa 150.000 tin mỗi thành phố, default_rng(42); Đà Nẵng dùng hết), dự đoán toàn bộ phần CV thành phố đích.
# Không có cột chỉ thành phố, không x/y tuyệt đối. Mỗi ô ghi ngay results/geo/i_oof/<đích>_<bậc>.parquet (tạm rồi os.replace); chạy lại bỏ qua ô đã có.
# Chạy: python src/geo/i2_mo_hinh.py [--thu]   (--thu: 5.000 tin mỗi nguồn, 20 cây, ra results/geo/i_thu/)
import sys, os, time, json, traceback, gc
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, lightgbm as lgb, psutil
try:
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
except Exception:
    pass
from p1_model_lib import PARAMS_V4
from i_lib import DL, OUT, HUONG, BAC, CAT, N_MAX, cot, cols_bac, chi_so, ghi_pq, Log, cho_ram

THU = "--thu" in sys.argv
OO = OUT + ("i_thu/" if THU else "i_oof/"); os.makedirs(OO, exist_ok=True)
log = Log(OUT + ("i_thu/i_log_thu.txt" if THU else "i_log.txt"))
PARAMS = {**PARAMS_V4, "n_jobs": 3, "random_state": 42}
NMAX = 5000 if THU else N_MAX
if THU: PARAMS["n_estimators"] = 20
t0 = time.time()
log(f"\n===== i2_mo_hinh{' THỬ' if THU else ''} {time.strftime('%Y-%m-%d %H:%M:%S')}, pid {os.getpid()} =====")
L0, OSM = cot(None)
D = {tp: pd.read_parquet(DL.format(tp)) for tp in HUONG}
loai = sorted(set().union(*[set(d.loai) for d in D.values()])); huong = sorted(set().union(*[set(d.huong) for d in D.values()]))
for d in D.values():
    d["loai"] = pd.Categorical(d.loai, categories=loai); d["huong"] = pd.Categorical(d.huong, categories=huong)


def rut(tp):
    d = D[tp]
    if len(d) <= NMAX:
        return d
    idx = np.sort(np.random.default_rng(42).choice(len(d), NMAX, replace=False))
    return d.iloc[idx]


R = {tp: rut(tp) for tp in HUONG}
mo_ta = {tp: dict(n_cv=len(D[tp]), n_hoc=len(R[tp])) for tp in HUONG}
log("Rút nguồn (seed 42): " + "; ".join(f"{tp} {v['n_hoc']:,}/{v['n_cv']:,}" for tp, v in mo_ta.items()))
json.dump(mo_ta, open(OO + "i_rut.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

so_loi = 0
for dich, nguon in HUONG.items():
    tr = pd.concat([R[n] for n in nguon], ignore_index=True); te = D[dich]
    for bac in BAC:
        f = OO + f"{dich}_{bac}.parquet"
        if os.path.exists(f):
            log(f"  {dich} {bac}: đã có, bỏ qua"); continue
        try:
            cho_ram(log)
            ts = time.time(); cols = cols_bac(bac, L0, OSM)
            m = lgb.LGBMRegressor(**PARAMS).fit(tr[cols], tr.y.values)
            pr = m.predict(te[cols]); assert np.isfinite(pr).all()
            tmp = f + ".tmp.parquet"
            pd.DataFrame({"id": te.id.values, "y": te.y.values, "pred": pr, "nhom": te.nhom.values, "phuong": te.phuong.values}).to_parquet(tmp, index=False)
            os.replace(tmp, f)
            cs = chi_so(te.y.values, pr); lech = np.median(te.y.values - pr)
            log(f"  {dich} ← {'+'.join(nguon)} {bac} ({len(cols)} cột, học {len(tr):,} tin): thô R² {cs['R2']:.4f}, MdAPE {cs['MdAPE']:.2f}%, "
                f"PPE10 {cs['PPE10']:.1f}%; trung vị phần dư {lech:+.3f} ({time.time() - ts:.0f} s; tổng {time.time() - t0:.0f} s; "
                f"RAM trống {psutil.virtual_memory().available / 1e9:.1f} GB)")
        except Exception:
            so_loi += 1; log(f"LỖI {dich} {bac}:\n" + traceback.format_exc())
    del tr; gc.collect()
log(f"i2_mo_hinh xong: {so_loi} ô lỗi ({time.time() - t0:.0f} s)")
sys.exit(1 if so_loi else 0)
