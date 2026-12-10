# vin2_e: chạy E0 → E4 theo thứ tự; chạy lại thì bỏ qua mọi phần đã có tệp (an toàn khi mất điện).
#   python src/vin2/e_chay.py
# Ra: results/vin2/e_oof_<cấu hình>.parquet (id, moc, y, pred); e_ss/<a>__vs__<b>.json; e0_*.csv; e_so_sanh.csv; e4_*.csv; e_trang_thai.json; log_e.txt
# E3 (LLM) ở src/vin2/e_llm_toa.py; chi phí ước tính ≥ 1 USD thì dừng chờ người dùng (e_trang_thai.json: e3 = "cho_hoi").
import itertools, json, sys
from pathlib import Path
import numpy as np, pandas as pd
import e_chung as C
log = C.Log(); OUT = C.OUT
F_TT = OUT / "e_trang_thai.json"
def tt(): return json.loads(F_TT.read_text(encoding="utf-8")) if F_TT.exists() else {}
def tt_ghi(**kw): t = tt(); t.update(kw); C.ghi(t, F_TT)
log(f"===== e_chay.py =====")
G = C.nap(log)

def oof(ma, **kw):
    f = OUT / f"e_oof_{ma}.parquet"
    if f.exists(): return pd.read_parquet(f)
    o = C.chay(G, ma, log, **kw); C.ghi(o, f); log(f"  xong {ma}: {f.name}"); return o
def ss(a, b, **kw):
    f = OUT / "e_ss" / f"{a}__vs__{b}.json"
    if f.exists(): return json.loads(f.read_text(encoding="utf-8"))
    r = C.so_sanh(G, oof(a, **kw), oof(b)); r.update(a=a, b=b, giu=bool(C.luat_giu(r))); C.ghi(r, f)
    log(f"  {a} − {b}: Δ(R) {r['d_R']:+.2f} [{r['d_R_lo']:+.2f}; {r['d_R_hi']:+.2f}] (cụm pk [{r['d_R_lo_pk']:+.2f}; {r['d_R_hi_pk']:+.2f}]) | tháng âm {r['so_thang_am']}/5 "
        f"| Δ(i) sửa {r['d_isua']:+.2f} | Δ 02–03 {r['d_02_03']:+.2f} → {'GIỮ' if r['giu'] else 'không giữ'}")
    return r

# ---------- E0 ----------
if not (OUT / "e0_c3_chi_so.csv").exists():
    rows = [dict(moc=m, **G["tach"][m][2]) for m in C.MOC]
    T = pd.DataFrame(rows); T.loc[len(T)] = dict(moc="(R) gộp", **{c: int(T[c].sum()) for c in T.columns if c != "moc"}); C.ghi(T, OUT / "e0_tach.csv")
    for r in T.itertuples(): log(f"  E0 {r.moc}: học {r.hoc:,} | tin trong tháng {r.thang:,} | bỏ chưa rõ {r.bo_chua_ro:,} | bỏ pk mới {r.bo_pk_moi:,} | kiểm tra {r.kiem_tra:,}")
    cs = C.chi_so_day_du(G, oof("c3")); C.ghi(cs, OUT / "e0_c3_chi_so.csv")
    for r in cs.to_dict("records"): log(f"  c3 {r['tap']:11s} {C.D.fmt(r)}")

# ---------- E1 ----------
E1 = ["d1", "d6", "d7", "d6+d7", "d6+d7+d1"]
R1 = {ma: ss(ma, "c3") for ma in E1}
if "best_e1" not in tt():
    ok = [ma for ma in E1 if R1[ma]["giu"]]
    best = min(ok, key=lambda m: R1[m]["MdAPE_R_a"]) if ok else "c3"
    tt_ghi(best_e1=best, e1_qua_luat=ok); log(f"  E1: qua luật {ok or 'không ý nào'} → bản gộp tốt nhất E1 = {best}")
best = tt()["best_e1"]

# ---------- E2 ----------
ss("d2l", "c3")
if best != "c3": ss(f"{best}+d2l", best)

# ---------- E3 ----------
import e_llm_toa as L3
trang = L3.chay(log)
tt_ghi(e3=trang)
if trang != "xong":
    log(f"  E3 dừng: {trang}. Chạy lại script sau khi người dùng quyết."); sys.exit(0)
toa_llm = L3.cot_toa_moi(G)
ss("d1L", "c3", toa_llm=toa_llm)
best_L = best.replace("d1", "d1L") if "d1" in best.split("+") else (f"{best}+d1L" if best != "c3" else "d1L")
if best_L != "d1L": ss(best_L, best, toa_llm=toa_llm)

# ---------- bản gộp cuối ----------
if "cuoi" not in tt():
    them = []
    r2 = json.loads((OUT / "e_ss" / (f"{best}+d2l__vs__{best}.json" if best != "c3" else "d2l__vs__c3.json")).read_text(encoding="utf-8"))
    if r2["giu"]: them.append("d2l")
    r3 = json.loads((OUT / "e_ss" / (f"{best_L}__vs__{best}.json" if best_L != "d1L" else "d1L__vs__c3.json")).read_text(encoding="utf-8"))
    parts = best.split("+") if best != "c3" else []
    if r3["giu"]: parts = [p for p in parts if p != "d1"] + ["d1L"]
    parts += them
    cuoi = "+".join(sorted(set(parts), key=lambda p: ["d1", "d1L", "d2l", "d6", "d7"].index(p))) if parts else "c3"
    tt_ghi(cuoi=cuoi); log(f"  Bản gộp cuối: {cuoi}")
cuoi = tt()["cuoi"]
if cuoi != "c3": ss(cuoi, "c3", toa_llm=toa_llm)
if not (OUT / "e_cuoi_chi_so.csv").exists():
    C.ghi(C.chi_so_day_du(G, oof(cuoi, toa_llm=toa_llm)), OUT / "e_cuoi_chi_so.csv")

# ---------- bảng so sánh E1–E3, Holm theo số phép so của đợt (các phép đã định trước) ----------
KH = [(m, "c3") for m in E1] + [("d2l", "c3")] + ([(f"{best}+d2l", best)] if best != "c3" else []) + [("d1L", "c3")] + ([(best_L, best)] if best_L != "d1L" else [])
T = pd.DataFrame([json.loads((OUT / "e_ss" / f"{a_}__vs__{b_}.json").read_text(encoding="utf-8")) for a_, b_ in KH])
T["p_holm"] = C.D.holm(T.p_R.values)
C.ghi(T, OUT / "e_so_sanh.csv"); log(f"  Bảng so sánh: {len(T)} phép, Holm m = {len(T)}")

# ---------- E4: tinh chỉnh tham số trên bản gộp cuối (chọn trên 11/2025–01/2026, báo trên 02–03/2026) ----------
SPACE = dict(lr_n=[(0.04, 400), (0.02, 1000), (0.01, 2000)], num_leaves=[15, 31, 63, 127], min_child_samples=[10, 30, 100, 300],
             subsample=[0.7, 0.8, 1.0], colsample_bytree=[0.5, 0.8, 1.0], reg_lambda=[0, 1, 10], objective=["regression", "regression_l1", "huber"])
grid = list(itertools.product(*SPACE.values())); idx = np.random.default_rng(C.SEED).choice(len(grid), 40, replace=False)
CF = []
for k, i in enumerate(idx, 1):
    g = dict(zip(SPACE, grid[i]))
    CF.append(dict(cau_hinh=f"e4_{k:02d}", learning_rate=g["lr_n"][0], n_estimators=g["lr_n"][1], num_leaves=g["num_leaves"], min_child_samples=g["min_child_samples"],
                   subsample=g["subsample"], subsample_freq=1, colsample_bytree=g["colsample_bytree"], reg_lambda=float(g["reg_lambda"]), objective=g["objective"],
                   random_state=C.SEED, n_jobs=C.D.NJ, verbose=-1))
C.ghi(pd.DataFrame(CF), OUT / "e4_cau_hinh.csv") if not (OUT / "e4_cau_hinh.csv").exists() else None
md = lambda o: np.median(np.abs(np.exp(o.pred.values - o.y.values) - 1)) * 100
CHON, BAO = ["2025-11", "2025-12", "2026-01"], ["2026-02", "2026-03"]
goc = oof(cuoi, toa_llm=toa_llm); goc = goc[goc.moc.isin(C.MOC)].reset_index(drop=True)
rows = [dict(cau_hinh="goc (tham số c3)", MdAPE_chon=md(goc[goc.moc.isin(CHON)]), MdAPE_bao=md(goc[goc.moc.isin(BAO)]))]
for cf in CF:
    f = OUT / "e_tam" / "e4" / f"{cf['cau_hinh']}.json"
    if not f.exists():
        p = {k: v for k, v in cf.items() if k != "cau_hinh"}
        o = C.chay(G, cuoi, log, params=p, toa_llm=toa_llm, moc=C.MOC, thu_muc=f"e4_{cf['cau_hinh']}")
        C.ghi(dict(cau_hinh=cf["cau_hinh"], MdAPE_chon=md(o[o.moc.isin(CHON)]), MdAPE_bao=md(o[o.moc.isin(BAO)])), f)
        log(f"  E4 {cf['cau_hinh']}: chọn {md(o[o.moc.isin(CHON)]):.2f}% | báo {md(o[o.moc.isin(BAO)]):.2f}%")
    rows.append(json.loads(f.read_text(encoding="utf-8")))
T4 = pd.DataFrame(rows).merge(pd.DataFrame(CF)[["cau_hinh", "learning_rate", "n_estimators", "num_leaves", "min_child_samples", "subsample", "colsample_bytree", "reg_lambda", "objective"]],
                              on="cau_hinh", how="left")
C.ghi(T4, OUT / "e4_ket_qua.csv")
chon = T4.iloc[1:].sort_values("MdAPE_chon").iloc[0]
log(f"  E4 chọn {chon.cau_hinh} (MdAPE 11/2025–01/2026 {chon.MdAPE_chon:.2f}% so với gốc {T4.iloc[0].MdAPE_chon:.2f}%); "
    f"trên 02–03/2026: {chon.MdAPE_bao:.2f}% so với gốc {T4.iloc[0].MdAPE_bao:.2f}%")
a = pd.concat([pd.read_parquet(OUT / "e_tam" / f"e4_{chon.cau_hinh}" / f"{m}.parquet") for m in BAO], ignore_index=True)
b = goc[goc.moc.isin(BAO)].reset_index(drop=True); assert (a.id.values == b.id.values).all()
pk = G["S"].set_index("id").phan_khu.reindex(a.id).values.astype(str)
r = C.D.so_cap(a.y.values, a.pred.values, b.pred.values, np.char.add(pk, "|" + a.moc.values.astype(str)))
cs = C.D.chi_so(a.y.values, a.pred.values, np.char.add(pk, "|" + a.moc.values.astype(str)))
C.ghi(dict(chon=chon.cau_hinh, **{k: (v if not isinstance(v, np.generic) else v.item()) for k, v in r.items()}, **{f"chon_{k}": v for k, v in cs.items()}), OUT / "e4_chon.json")
log(f"  E4 Δ (chọn − gốc) trên 02–03/2026: {r['dMdAPE']:+.2f} [{r['d_lo']:+.2f}; {r['d_hi']:+.2f}] (khối phân khu × tháng) | cấu hình chọn: {C.D.fmt(cs)}")
tt_ghi(e4="xong"); log("===== xong E0–E4 =====")
