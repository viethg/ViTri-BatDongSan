# #7 của rà soát độc lập (decision_log điểm 336): thêm file md5 đầu vào (.json cùng tên) cho OOF chung cư và TP. HCM, như OOF nhà đất (eval_lib.save_oof).
# GHI SAU khi tạo OOF (25/11/2026): md5 là của file đầu vào hiện có trên đĩa (không chứng minh được đầu vào lúc tạo OOF; chạy thử của script chấm tái tạo OOF lệch 0 trên chính các file này).
# Commit = lần commit gần nhất chạm script sinh OOF.
# Chạy: python src/w4/ghi_md5_oof.py → results/w4/oof_cc/*.parquet.json, results/w4/oof_hcm/*.parquet.json
import sys, json, hashlib, subprocess, glob, os
sys.path.insert(0, "src/lib")
from eval_lib import ROOT

md5 = lambda p: hashlib.md5((ROOT / p).read_bytes()).hexdigest()
commit = lambda f: subprocess.run(["git", "log", "-1", "--format=%H", "--", f], cwd=ROOT, capture_output=True, text=True).stdout.strip()
DAU_VAO = {
    "oof_cc": ["data/processed/df_scope_cc.parquet", "results/w4/cc_folds.parquet", "data/interim/cc_regex_features.parquet",
               "data/interim/cc_vi_tri_a.parquet", "data/interim/cc_vi_tri_b.parquet", "data/interim/cc_lech_vi_tri.parquet"],
    "oof_hcm": ["data/processed/df_scope_hcm.parquet", "results/w4/hcm_folds.parquet", "results/w4/hcm_groups.parquet",
                "data/interim/hcm_tab_features.parquet", "data/interim/hcm_regex_v2.parquet", "cache/w4/hcm/h7_vec_che.npy", "cache/w4/hcm/h7_van_ban_che.parquet"]}
SCRIPT = {"oof_cc": {"c0": "src/w4/cc_mo_hinh.py", "c1": "src/w4/cc_mo_hinh.py", "c2": "src/w4/cc_mo_hinh.py", "_": "src/w4/cc_mo_hinh_vi_tri.py"},
          "oof_hcm": {"h7": "src/w4/hcm_h7_phep_thu.py", "_": "src/w4/hcm_mo_hinh.py"}}
for thu_muc, files in DAU_VAO.items():
    dv = {os.path.basename(f): (md5(f) if (ROOT / f).exists() else "không có") for f in files}
    for pq in sorted(glob.glob(str(ROOT / "results/w4" / thu_muc / "*.parquet"))):
        ten = os.path.basename(pq); bac = ten.split("__")[0]
        sc = SCRIPT[thu_muc].get(bac, SCRIPT[thu_muc]["_"])
        meta = {"md5": dv, "md5_file_oof": md5(os.path.relpath(pq, ROOT)), "script": sc, "git_commit_script": commit(sc),
                "ghi_chu": "Ghi sau khi tạo OOF (25/11/2026, rà soát độc lập #7, decision_log điểm 336); md5 đầu vào lấy từ file hiện có trên đĩa."}
        json.dump(meta, open(pq + ".json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(thu_muc, ten, "→", meta["md5_file_oof"][:8], sc)
