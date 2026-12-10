# w5 Bước 1b (2): đo độ đúng của regex đặc điểm so với nhãn điều phối (150 tin). Không dùng giá.
# Chạy: python src/w5/c1b_do_dung.py → results/w5/c1b_do_dung.csv, results/w5/log_c1b.txt (phần regex)
# Hàm `cham` dùng chung cho c1b_thu_llm.py.
import hashlib, sys, time
from collections import Counter
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "src/w5")
import regex_dac_diem as R

F_NHAN, MD5_NHAN = Path("data/labels/w5/nhan_dieu_phoi.csv"), "8fc870449a88d8b895938b3f4494b478"
F_ID, F_REGEX = Path("data/labels/w5/mau_150_id.csv"), Path("data/processed/w5/dac_diem_regex.parquet")
F_OUT, F_LOG = Path("results/w5/c1b_do_dung.csv"), Path("results/w5/log_c1b.txt")
COT_SO = ["tang_so", "chiet_khau_pct", "nam_ban_giao"]
COT_CHAM = R.COT                       # 13 cột bảng nhãn + nhieu_can
MAC_DINH_CHU = {"khong_ro", "", "thuong", "thuong_mai", "khong"}

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def chuan(c, v):
    """Chuẩn hóa một giá trị: số → float hoặc None; chữ → chuỗi thường, None/NaN → mặc định của cột."""
    if c in COT_SO:
        try:
            x = float(v)
            return None if np.isnan(x) else x
        except (TypeError, ValueError):
            return None
    if v is None or (isinstance(v, float) and np.isnan(v)): return R.MAC_DINH[c]
    s = str(v).strip().lower()
    return s if s else R.MAC_DINH[c]

def la_mac_dinh(c, v): return v is None if c in COT_SO else v in MAC_DINH_CHU

def bang_nhan():
    """Nhãn điều phối + nhóm mẫu; cột nhieu_can suy từ ghi_chu bắt đầu NHIEU_CAN."""
    assert md5(F_NHAN) == MD5_NHAN
    N = pd.read_csv(F_NHAN, dtype={"id": str}); I = pd.read_csv(F_ID, dtype={"id": str})
    assert (N.id.values == I.id.values).all()
    N["nhom"] = np.where(I.nhom_mau.values == "ngau_nhien", "ngau_nhien", "lam_giau")
    N["nhieu_can"] = np.where(N.ghi_chu.fillna("").str.strip().str.upper().str.startswith("NHIEU_CAN"), "co", "khong")
    return N

def cham(N, P, nguon):
    """N: bảng nhãn (bang_nhan); P: DataFrame có cột id + các cột đọc được (thiếu tin → coi như mặc định, đếm riêng).
    Trả DataFrame dài: nguon × cot × nhom."""
    P = P.drop_duplicates("id").set_index("id")
    rows = []
    for c in COT_CHAM:
        if c not in P.columns: continue
        for nhom in ["ngau_nhien", "lam_giau", "tat_ca"]:
            sub = N if nhom == "tat_ca" else N[N.nhom == nhom]
            if c in R.COT_CAN: sub = sub[sub.nhieu_can != "co"]           # tin nhiều căn: không chấm cột của căn
            nhan = [chuan(c, v) for v in sub[c]]
            doc = [chuan(c, P.at[i, c]) if i in P.index else chuan(c, None) for i in sub.id]
            khop = [(a is None and b is None) or (a is not None and b is not None and abs(a - b) < 1e-6) if c in COT_SO else a == b
                    for a, b in zip(nhan, doc)]
            gan_doc = [not la_mac_dinh(c, b) for b in doc]; gan_nhan = [not la_mac_dinh(c, a) for a in nhan]
            tp_p = sum(k for k, g in zip(khop, gan_doc) if g); n_p = sum(gan_doc)
            tp_r = sum(k for k, g in zip(khop, gan_nhan) if g); n_r = sum(gan_nhan)
            nham = Counter((str(a), str(b)) for a, b, k in zip(nhan, doc, khop) if not k)
            rows.append(dict(nguon=nguon, cot=c, nhom=nhom, n_cham=len(sub), n_thieu_tin=int(sum(i not in P.index for i in sub.id)),
                             n_doc_gan=n_p, precision=round(tp_p / n_p, 3) if n_p else np.nan,
                             n_nhan_gan=n_r, recall=round(tp_r / n_r, 3) if n_r else np.nan,
                             khop=round(sum(khop) / len(sub), 3) if len(sub) else np.nan,
                             nham_lan="; ".join(f"{a}→{b}:{n}" for (a, b), n in nham.most_common(6))))
    return pd.DataFrame(rows)

def main():
    LOG = open(F_LOG, "w", encoding="utf-8")
    def say(*a):
        s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
    say(f"===== w5 Bước 1b (2): độ đúng regex so với nhãn điều phối ({time.strftime('%Y-%m-%d %H:%M')}) =====")
    N = bang_nhan()
    say(f"  nhãn {F_NHAN.as_posix()} md5 {MD5_NHAN} (đạt); {len(N)} tin: ngau_nhien {int((N.nhom == 'ngau_nhien').sum())}, lam_giau {int((N.nhom == 'lam_giau').sum())}; "
        f"NHIEU_CAN {int((N.nhieu_can == 'co').sum())} (không chấm cột của căn)")
    say(f"  regex {F_REGEX.as_posix()} md5 {md5(F_REGEX)}; regex_dac_diem.py md5 {md5(Path('src/w5/regex_dac_diem.py'))}")
    P = pd.read_parquet(F_REGEX, columns=["id"] + COT_CHAM); P["id"] = P.id.astype(str)
    P = P[P.id.isin(set(N.id))]
    say(f"  tin của mẫu có trong file regex: {len(P)}/{len(N)}")
    D = cham(N, P, "regex")
    D.to_csv(F_OUT, index=False, encoding="utf-8-sig")
    say("\n  cột             | ngẫu nhiên: P (n doc gán) R (n nhãn gán) khớp | làm giàu: P R khớp | 150: P R khớp")
    f = lambda x: "  -  " if pd.isna(x) else f"{x:.2f}"
    for c in COT_CHAM:
        d = D[D.cot == c].set_index("nhom")
        say(f"  {c:15s} | " + " | ".join(f"{f(d.at[g, 'precision'])} ({d.at[g, 'n_doc_gan']}) {f(d.at[g, 'recall'])} ({d.at[g, 'n_nhan_gan']}) {f(d.at[g, 'khop'])}"
                                       for g in ["ngau_nhien", "lam_giau", "tat_ca"]))
    say(f"\n  Ghi {F_OUT.as_posix()} md5 {md5(F_OUT)}")
    LOG.close()

if __name__ == "__main__":
    main()
