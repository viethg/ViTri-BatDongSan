# T0 (sổ việc tuần 3): kiểm mốc v6. Pipeline tuần 2 có còn ra đúng số đã báo cáo không.
# Chỉ PHẦN CV, kịch bản chính, lần chia s42. Không dự đoán tin nào của tập kiểm tra cuối (assert trong p1_model_lib).
# KHÔNG ghi results/w2/registry.csv, KHÔNG ghi đè OOF của W2: đây là phép kiểm tái lập, không phải lượt chạy mô hình mới.
# Đầu ra: results/w3/log_t0_kiem_moc.txt (nhật ký), results/w3/t0_kiem_moc.csv (bảng phép kiểm).
# Chạy từ thư mục gốc: C:\Users\ADMIN\miniconda3\python.exe src/w3/t0_kiem_moc.py
import sys, json, time, subprocess
from pathlib import Path
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import md5_file, P1_FILES, metrics, git_commit, ROOT
from features import V6, V6_PARAMS
from p1_model_lib import Data

OUT = ROOT / "results/w3"
OUT.mkdir(parents=True, exist_ok=True)
LOG = open(OUT / "log_t0_kiem_moc.txt", "a", encoding="utf-8")
rows = []


def say(s=""):
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def check(ten, ky_vong, thuc_te, khop, nguon):
    rows.append(dict(phep_kiem=ten, ky_vong=str(ky_vong), thuc_te=str(thuc_te), khop="khớp" if khop else "LỆCH", nguon=nguon))
    say(f"[{'khớp' if khop else 'LỆCH'}] {ten}: kỳ vọng {ky_vong} | thực tế {thuc_te} | nguồn {nguon}")


def sh(*a):
    return subprocess.run(a, capture_output=True, text=True, encoding="utf-8", cwd=ROOT).stdout.strip()


say(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} | T0 kiểm mốc v6 | commit {git_commit()} =====")

# 1. git: trạng thái và vị trí so với tag đóng băng
st = [l for l in sh("git", "status", "--short").splitlines()
      if not (l.endswith(".docx") or l.rstrip("/").endswith("reports"))]
check("git status sạch (trừ docx của người dùng và reports/)", "không có dòng nào", st or "không có dòng nào", not st, "git status --short")
check("git describe --tags", "dong_bang_gen2_20261116[-n-g...] (biết số commit sau tag)", sh("git", "describe", "--tags"), True,
      "git describe --tags (chỉ ghi nhận)")

# 2. md5 hai file tầng 1 so với docs/w2/gen2/BAN_DO_FILE.md mục 4
for k, exp in [("df_scope_p1", "0028bac9c33c79cef81b40871f2d728a"), ("folds_p1", "c81f8c0cf0d4055866bb14169f6cf4e3")]:
    got = md5_file(P1_FILES[k])
    check(f"md5 {P1_FILES[k]}", exp, got, got == exp, "docs/w2/gen2/BAN_DO_FILE.md mục 4")

# 2b. (thêm, ngoài sổ) md5 mọi file đầu vào của v6 so với md5 ghi kèm OOF v6 s42 lúc tuần 2 ghi
oof_path = ROOT / "results/w2/oof_p1/v6__fold_don_vi_s42.parquet"
meta = json.load(open(str(oof_path) + ".json", encoding="utf-8"))
for k, exp in meta["md5"].items():
    if k in ("df_scope_p1", "folds_p1"):
        continue
    got = md5_file(P1_FILES[k])
    check(f"md5 {P1_FILES[k]} (thêm)", exp, got, got == exp, "results/w2/oof_p1/v6__fold_don_vi_s42.parquet.json")
man = pd.read_csv(ROOT / "results/w2/manifest_p1.csv", encoding="utf-8-sig").set_index("path")
for rel in ["results/w2/flags_p1.parquet", "results/w2/oof_p1/v6__fold_don_vi_s42.parquet"]:
    exp = man.loc[rel, "md5"] if rel in man.index else "(không có trong manifest)"
    got = md5_file(rel)
    check(f"md5 {rel} (thêm)", exp, got, got == exp, "results/w2/manifest_p1.csv")

# 3. cấu hình v6 trong features.py khớp cấu hình đã chọn ở tuần 2
ch = json.load(open(ROOT / "results/w2/p1_v6_chon.json", encoding="utf-8"))
check("V6_PARAMS (features.py) = tham số v6_thu_24 (p1_v6_chon.json)", f"{ch['cau_hinh']}: {ch['tham_so']}", V6_PARAMS,
      ch["tham_so"] == V6_PARAMS and ch["cau_hinh"] == "v6_thu_24", "results/w2/p1_v6_chon.json")
check("V6 có co_toa_can_ho", f"co_toa_can_ho = {ch['co_toa_can_ho']}", f"{'có' if 'co_toa_can_ho' in V6 else 'không'} ({len(V6)} cột)",
      ("co_toa_can_ho" in V6) == (ch["co_toa_can_ho"] == "co"), "results/w2/p1_v6_chon.json")

# 4. chạy lại v6 trên s42 và so với OOF đã lưu
col = "fold_don_vi_s42"
t0 = time.time()
D = Data()
p = D.run_gbm(V6, col, V6_PARAMS)
say(f"Chạy lại v6 {col}: {time.time() - t0:.0f} giây")
m = ~np.isnan(p)
check("số tin có dự đoán (phần CV)", 43187, int(m.sum()), int(m.sum()) == 43187, "PROTOCOL 1.8 (phần CV 43.187 tin)")
r = metrics(D.y[m], p[m])
reg = pd.read_csv(ROOT / "results/w2/registry.csv", encoding="utf-8-sig")
rv = reg[(reg.bac == "v6") & (reg.lan_chia == col)].iloc[0]
check("R² v6 s42 (làm tròn 4 chữ số)", "0,8410", f"{r['R2']:.4f}".replace(".", ","), round(r["R2"], 4) == 0.8410, "docs/w3/SO_VIEC_TUAN3.md T0; báo cáo tuần 2 Bảng 11")
check("R² v6 s42 (đủ chữ số, so registry)", f"{rv.R2:.10f}", f"{r['R2']:.10f}", abs(r["R2"] - rv.R2) < 1e-9, f"results/w2/registry.csv run_id {rv.run_id}")
check("MdAPE v6 s42", f"{rv.MdAPE_pct:.4f}%", f"{r['MdAPE_pct']:.4f}%", abs(r["MdAPE_pct"] - rv.MdAPE_pct) < 1e-6, f"results/w2/registry.csv run_id {rv.run_id}")
t = pd.read_parquet(oof_path)
q = p[t.scope_row.values]
d = np.abs(q - t.pred.values)
check("OOF khớp file đã lưu: cùng tập scope_row", f"{len(t)} tin", f"{int(m.sum())} tin, chung {np.isin(np.where(m)[0], t.scope_row.values).sum()}",
      len(t) == m.sum() and np.isin(np.where(m)[0], t.scope_row.values).all(), "results/w2/oof_p1/v6__fold_don_vi_s42.parquet")
check("OOF khớp file đã lưu: lệch tuyệt đối lớn nhất", "≤ 1e-9 (cùng code, cùng seed)", f"{d.max():.3e}", d.max() <= 1e-9, "results/w2/oof_p1/v6__fold_don_vi_s42.parquet")
check("OOF khớp file đã lưu: y giống hệt", "lệch 0", f"{np.abs(D.y[t.scope_row.values] - t.y.values).max():.3e}",
      np.array_equal(D.y[t.scope_row.values], t.y.values), "results/w2/oof_p1/v6__fold_don_vi_s42.parquet")

T = pd.DataFrame(rows)
T.to_csv(OUT / "t0_kiem_moc.csv", index=False, encoding="utf-8-sig")
say(f"Tổng: {len(T)} phép kiểm, {int((T.khop == 'khớp').sum())} khớp, {int((T.khop != 'khớp').sum())} lệch")
