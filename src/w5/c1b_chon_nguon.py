# w5 Bước 1b (4): chọn nguồn (regex hoặc một cấu hình LLM) cho từng cột, theo precision trên NHÓM NGẪU NHIÊN; hòa → recall → chi phí.
# Không nguồn nào đạt precision ≥ 0,9 → khong_dat. Kèm cột tham khảo: lựa chọn theo precision trên cả 150 tin (vì nhóm ngẫu nhiên có ít tin gán).
# Không gọi API. Chạy: python src/w5/c1b_chon_nguon.py → results/w5/c1b_chon_nguon.csv, results/w5/c1b_chay_cau_hinh.json, nối log_c1b.txt
import hashlib, json, time
from pathlib import Path
import numpy as np, pandas as pd

F_RX, F_LLM = Path("results/w5/c1b_do_dung.csv"), Path("results/w5/c1b_thu_llm.csv")
F_OUT, F_CH, F_LOG = Path("results/w5/c1b_chon_nguon.csv"), Path("results/w5/c1b_chay_cau_hinh.json"), Path("results/w5/log_c1b.txt")
NGUONG, N_NHO = 0.9, 10
DOT1 = ["tang_so", "tang_nhom", "view", "can_goc"]

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def main():
    LOG = open(F_LOG, "a", encoding="utf-8")
    def say(*a):
        s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
    say(f"\n===== w5 Bước 1b (4): chọn nguồn từng cột ({time.strftime('%Y-%m-%d %H:%M')}) =====")
    RX = pd.read_csv(F_RX).rename(columns={"nguon": "cau_hinh"}); RX["chi_phi_usd"] = 0.0
    L = pd.read_csv(F_LLM)
    A = pd.concat([RX, L[RX.columns.intersection(L.columns)]], ignore_index=True)
    # chi phí xếp hạng: regex 0 < OpenRouter :free (0 USD nhưng giới hạn lượt; cộng 1e-9) < DeepSeek (chi phí thật trên 150 tin)
    A["chi_phi_xep"] = A.chi_phi_usd + np.where(A.cau_hinh.str.startswith("O-"), 1e-9, 0)
    rows = []
    for c in A.cot.unique():
        nn = A[(A.cot == c) & (A.nhom == "ngau_nhien")].set_index("cau_hinh"); tc = A[(A.cot == c) & (A.nhom == "tat_ca")].set_index("cau_hinh")
        ung = pd.DataFrame({"P_nn": nn.precision, "n_nn": nn.n_doc_gan, "R_nn": nn.recall, "P_150": tc.precision, "n_150": tc.n_doc_gan,
                            "R_150": tc.recall, "chi_phi": nn.chi_phi_xep})
        def chon(cot_p, cot_r):
            u = ung[ung[cot_p].notna()].sort_values([cot_p, cot_r, "chi_phi"], ascending=[False, False, True], na_position="last")
            return (u.index[0], u.iloc[0]) if len(u) else (None, None)
        m, x = chon("P_nn", "R_nn"); m2, x2 = chon("P_150", "R_150")
        dat = x is not None and x.P_nn >= NGUONG
        ghi = []
        if x is not None and x.n_nn < N_NHO: ghi.append(f"nhóm ngẫu nhiên chỉ {int(x.n_nn)} tin được gán")
        if x is None: ghi.append("không nguồn nào gán giá trị ở nhóm ngẫu nhiên")
        rows.append(dict(cot=c, nguon_chon=m if dat else "khong_dat", nguon_tot_nhat=m, P_nn=None if x is None else x.P_nn,
                         n_nn=None if x is None else int(x.n_nn), R_nn=None if x is None else x.R_nn, P_150=None if x is None else x.P_150,
                         n_150=None if x is None else int(x.n_150), R_150=None if x is None else x.R_150,
                         can_llm=bool(dat and m != "regex"),
                         tham_khao_chon_theo_150=(m2 if x2 is not None and x2.P_150 >= NGUONG else "khong_dat"),
                         tham_khao_P_150=None if x2 is None else x2.P_150,
                         precision_nn_moi_nguon="; ".join(f"{k}={'-' if pd.isna(v.P_nn) else f'{v.P_nn:.2f}'}({int(v.n_nn)})" for k, v in ung.iterrows()),
                         ghi_chu="; ".join(ghi)))
    O = pd.DataFrame(rows); O.to_csv(F_OUT, index=False, encoding="utf-8-sig")
    for _, r in O.iterrows():
        say(f"  {r.cot:15s} → {r.nguon_chon:12s} (tốt nhất {r.nguon_tot_nhat}: P_nn {r.P_nn} n={r.n_nn}, R_nn {r.R_nn}; P_150 {r.P_150}) "
            f"| theo 150 tin: {r.tham_khao_chon_theo_150} {r.tham_khao_P_150} {('| ' + r.ghi_chu) if r.ghi_chu else ''}")
    can = O[O.can_llm].cot.tolist()
    say(f"\n  Cột cần LLM (theo luật nhóm ngẫu nhiên): {can}; thuộc đợt 1: {[c for c in can if c in DOT1]}")
    # cấu hình cho chạy nền
    ds = L[L.cau_hinh.str.startswith("D-") & (L.nhom == "tat_ca")].groupby("cau_hinh").precision.mean()
    orr = L[L.cau_hinh.str.startswith("O-") & (L.nhom == "tat_ca")].groupby("cau_hinh").precision.mean()
    cach = "cau" if ds.get("D-cau-25", 0) >= ds.get("D-full-25", 0) else "full"
    lo_ds = 50 if ("D-best-50" in ds and ds["D-best-50"] >= max(ds.get("D-cau-25", 0), ds.get("D-full-25", 0)) - 0.01) else 25
    ch = dict(cot_can_llm=can, chay_nen=bool([c for c in can if c in DOT1]), cach_gui=cach, co_lo_deepseek=lo_ds,
              mo_hinh_openrouter=(orr.idxmax() if len(orr) else None), precision_tb_150=dict(ds) | dict(orr))
    if ch["mo_hinh_openrouter"]:
        ch["mo_hinh_openrouter_id"] = next((m for m in json.loads(json.dumps(MO_HINH)) if ("O-" + m.split("/")[1].replace(":free", "")) == ch["mo_hinh_openrouter"]), None)
    F_CH.write_text(json.dumps(ch, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    say(f"  Cấu hình chạy nền → {F_CH.as_posix()}: {ch}")
    say(f"  Ghi {F_OUT.as_posix()} md5 {md5(F_OUT)}")
    LOG.close()

MO_HINH = ["baidu/ernie-5.5-flash-preview:free", "nvidia/nemotron-3.5-lightning:free", "nvidia/nemotron-3-ultra-550b-a55b:free",
           "nvidia/nemotron-3.5-super-vl:free", "particle-ai/particle-1:free", "google/gemma-4-31b-it:free", "google/gemma-4-26b-a4b-it:free",
           "recursive/flint-v1.1:free"]

if __name__ == "__main__":
    main()
