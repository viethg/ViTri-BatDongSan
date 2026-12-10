# w5 Bước 1b (3): thử LLM trên 150 tin của mẫu nhãn (DeepSeek deepseek-flash tắt thinking; OpenRouter mô hình :free), chấm như c1b_do_dung.
# Không gửi giá, không in văn bản tin, không in/ghi khóa. Trần phép thử: DeepSeek ≤ 0,15 USD; OpenRouter miễn phí ≤ 60 lượt; không dùng tín dụng trả phí.
# Chạy: python src/w5/c1b_thu_llm.py [--lam-lai]   (mặc định chạy tiếp: cấu hình nào đã đủ 150 tin thì không gọi lại)
#   → results/w5/c1b_thu_llm.csv, results/w5/c1b_thu_llm_luot.csv, nối vào results/w5/log_c1b.txt; JSONL ở cache/w5/llm_thu_c1b/ (ngoài git)
import hashlib, json, shutil, sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "src/w5")
import llm_khach as K
import llm_prompt_dac_diem as LP
import c1b_do_dung as DD

F_VB = Path("data/labels/w5/mau_150_van_ban.csv")
D = Path("cache/w5/llm_thu_c1b")
F_OUT, F_LUOT, F_LOG = Path("results/w5/c1b_thu_llm.csv"), Path("results/w5/c1b_thu_llm_luot.csv"), Path("results/w5/log_c1b.txt")
F_TT_OR = Path("cache/w5/llm_thu/trang_thai_openrouter.json")      # đếm lượt miễn phí/ngày UTC chung với chạy nền
TRAN_DS_USD, TRAN_OR_LUOT = 0.15, 60
GIA_VAO, GIA_RA = 0.30, 1.20                                         # deepseek-flash, mức giờ cao điểm (an toàn)
UNG_VIEN_OR = ["baidu/ernie-5.5-flash-preview:free", "nvidia/nemotron-3.5-lightning:free", "nvidia/nemotron-3-ultra-550b-a55b:free",
               "nvidia/nemotron-3.5-super-vl:free", "particle-ai/particle-1:free", "google/gemma-4-31b-it:free", "google/gemma-4-26b-a4b-it:free",
               "recursive/flint-v1.1:free"]   # ngữ cảnh lớn trước, bỏ mô hình suy nghĩ (nano-omni-reasoning), mô hình 1,7B, toolcall, bản trùng flint-latest

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def doc_jsonl(p):
    p = Path(p)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []

def main():
    lam_lai = "--lam-lai" in sys.argv
    LOG = open(F_LOG, "a", encoding="utf-8")
    def say(*a):
        s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
    say(f"\n===== w5 Bước 1b (3): thử LLM trên 150 tin ({time.strftime('%Y-%m-%d %H:%M')}; UTC {time.strftime('%H:%M', time.gmtime())}) =====")
    if lam_lai and D.exists(): shutil.rmtree(D); say("  --lam-lai: xóa kết quả thử cũ trong cache/w5/llm_thu_c1b/")
    D.mkdir(parents=True, exist_ok=True)
    k_ds, k_or = K.doc_khoa("DEEPSEEK_API_KEY"), K.doc_khoa("OPENROUTER_API_KEY")
    say(f"  Khóa: DEEPSEEK_API_KEY {'có' if k_ds else 'KHÔNG CÓ'}; OPENROUTER_API_KEY {'có' if k_or else 'KHÔNG CÓ'} (không in giá trị)")
    def ghi_loi(http, mo_ta): say(f"    [lỗi] HTTP {http}: {mo_ta}")

    N = DD.bang_nhan()
    V = pd.read_csv(F_VB, dtype={"id": str}); assert (V.id.values == N.id.values).all()
    VB = {c: [(i, LP.van_ban_gui(a, b, c)) for i, a, b in zip(V.id, V.tieu_de, V.mo_ta)] for c in ["cau", "full"]}
    for c, t in VB.items():
        L = [len(v) for _, v in t]
        say(f"  văn bản '{c}': ký tự trung vị {int(np.median(L))}, p90 {int(np.percentile(L, 90))}, tối đa {max(L)}; rỗng {sum(x == 0 for x in L)}")
    say(f"  prompt hệ thống {len(LP.HE_THONG)} ký tự; md5 llm_prompt_dac_diem.py {md5(Path('src/w5/llm_prompt_dac_diem.py'))}")

    luot_all, ket = [], {}
    def chay(ma, kh, tin, co_lo, nghi=0.0, json_mode=True, chi_tham_do=False):
        f = D / f"{ma}.jsonl"
        tk = K.doc_lo_stt(kh, tin, LP.tao_prompt, f, co_lo=co_lo, max_tokens=8000, json_mode=json_mode, nghi_giay=nghi,
                          goi_lai_thieu=not chi_tham_do, nhat_ky=lambda x: say(f"    {ma} lượt: {x}"))
        with open(D / f"{ma}_luot.jsonl", "a", encoding="utf-8") as g:
            for x in tk: g.write(json.dumps({**x, "cau_hinh": ma}, ensure_ascii=False) + "\n")
        return tk

    # ---------------- DeepSeek ----------------
    ds = K.Khach("deepseek", "deepseek-flash", k_ds, tran_usd=TRAN_DS_USD, file_trang_thai=D / "trang_thai_deepseek.json",
                 gia_vao=GIA_VAO, gia_ra=GIA_RA, extra={"thinking": {"type": "disabled"}}, so_lan_429=4, ghi_loi=ghi_loi) if k_ds else None
    def cham_cau_hinh(ma):
        R = doc_jsonl(D / f"{ma}.jsonl")
        P = pd.DataFrame([{**LP.chuan_hoa_ket_qua(r), "id": str(r["id"])} for r in R]) if R else pd.DataFrame(columns=["id"] + LP.COT_LLM)
        return DD.cham(N, P, ma), P
    def diem(Dm):   # trung bình precision trên 150 tin qua 12 cột (bỏ cột không có tin gán), rồi recall
        x = Dm[Dm.nhom == "tat_ca"]; return (round(x.precision.mean(), 4), round(x.recall.mean(), 4))
    if ds:
        for ma, cach in [("D-cau-25", "cau"), ("D-full-25", "full")]:
            say(f"\n--- {ma}: deepseek-flash, văn bản '{cach}', 25 tin/lượt ---")
            chay(ma, ds, VB[cach], 25)
            ket[ma] = cham_cau_hinh(ma)
            say(f"  {ma}: trung bình precision / recall (150 tin, 12 cột) = {diem(ket[ma][0])}; chi phí cộng dồn phép thử DeepSeek {ds.st['chi_phi_usd']:.4f} USD")
        best = max(["D-cau-25", "D-full-25"], key=lambda m: diem(ket[m][0]))
        cach_best = "cau" if best == "D-cau-25" else "full"
        say(f"\n  Cách gửi tốt hơn: '{cach_best}' ({best}; luật: trung bình precision trên 150 tin qua 12 cột, hòa thì recall)")
        say(f"\n--- D-best-50: deepseek-flash, văn bản '{cach_best}', 50 tin/lượt ---")
        chay("D-best-50", ds, VB[cach_best], 50)
        ket["D-best-50"] = cham_cau_hinh("D-best-50")
        say(f"  D-best-50: {diem(ket['D-best-50'][0])}; chi phí cộng dồn phép thử DeepSeek {ds.st['chi_phi_usd']:.4f} USD (trần {TRAN_DS_USD})")
    else:
        cach_best = "cau"; say("  Không có khóa DeepSeek → bỏ D-*; OpenRouter dùng văn bản 'cau'.")

    # ---------------- OpenRouter :free ----------------
    if k_or:
        import requests
        r = requests.get("https://openrouter.ai/api/v1/key", headers={"Authorization": f"Bearer {k_or}"}, timeout=60)
        d = (r.json() or {}).get("data", {}) if r.status_code == 200 else {}
        say(f"\n--- OpenRouter: GET /key → HTTP {r.status_code}; lượt miễn phí trong ngày {d.get('free_model_daily_requests')}; usage_daily {d.get('usage_daily')} ---")
        # lượt :free đã dùng cho phép thử ở các lần chạy trước (vd. --or-da-dung=13: lần 1 dùng 11, chẩn đoán dùng 2) → trần 60 tính chung
        da_dung = next((int(x.split("=")[1]) for x in sys.argv if x.startswith("--or-da-dung=")), 0); dung_duoc = []
        say(f"  lượt :free phép thử đã dùng trước lần chạy này: {da_dung}")
        for mh in UNG_VIEN_OR:
            assert mh.endswith(":free")
            if len(dung_duoc) >= 2 or da_dung >= TRAN_OR_LUOT: break
            ma = "O-" + mh.split("/")[1].replace(":free", "")
            f = D / f"{ma}.jsonl"
            kh = K.Khach("openrouter", mh, k_or, tran_usd=0.0001, tran_luot=TRAN_OR_LUOT - da_dung, tran_free_ngay=950, file_trang_thai=F_TT_OR,
                         so_lan_429=1, ghi_loi=ghi_loi, timeout=240,
                         extra={"reasoning": {"enabled": False}})   # lần chạy 1: không tắt → 4 mô hình trả hết 8.000 token (finish=length); xem c1b_tham_do_or.py
            kh.st["chi_phi_usd"] = 0.0   # trần chi phí riêng phép thử: mô hình :free phải trả 0; >0 thì dừng
            say(f"  thăm dò {mh} (1 lượt 25 tin; 429 hai lần liên tiếp → bỏ qua)")
            if not f.exists() or len(doc_jsonl(f)) == 0:
                tk = chay(ma, kh, VB[cach_best][:25], 25, chi_tham_do=True)
                if tk and tk[0].get("http") == 400:
                    say("    HTTP 400 → thử lại một lần không có response_format")
                    tk = chay(ma, kh, VB[cach_best][:25], 25, json_mode=False, chi_tham_do=True)
                ok = bool(tk) and tk[-1].get("trang_thai") == "ok" and tk[-1].get("khop", 0) > 0
            else:
                ok = True
            if kh.st["chi_phi_usd"] > 0:
                say(f"  DỪNG: {mh} báo chi phí {kh.st['chi_phi_usd']} > 0 (không được dùng tín dụng trả phí)"); da_dung += kh.luot_phien; break
            if not ok:
                say(f"  → bỏ qua {mh}"); da_dung += kh.luot_phien
                if f.exists(): f.rename(D / f"{ma}_tham_do_loi.jsonl")
                continue
            kh.so_lan_429 = 3
            chay(ma, kh, VB[cach_best], 25, nghi=3.5)
            da_dung += kh.luot_phien
            dung_duoc.append(ma); ket[ma] = cham_cau_hinh(ma)
            say(f"  {ma}: {diem(ket[ma][0])}; lượt OpenRouter của phép thử đến giờ {da_dung} (trần {TRAN_OR_LUOT})")
        say(f"  OpenRouter: mô hình chạy đủ: {dung_duoc}; tổng lượt miễn phí phép thử {da_dung}")

    # ---------------- Tổng hợp ----------------
    rows, luot_rows = [], []
    for ma, (Dm, P) in ket.items():
        L = pd.DataFrame(doc_jsonl(D / f"{ma}_luot.jsonl"))
        L = L[L.get("so_tin", pd.Series(dtype=float)).notna()] if len(L) else L
        ok = L[L.trang_thai == "ok"] if len(L) else L
        st = dict(so_luot=len(L), so_luot_loi=int((L.trang_thai != "ok").sum()) if len(L) else 0,
                  giay_moi_luot_tb=round(ok.giay.mean(), 1) if len(ok) else np.nan, token_vao=int(L.token_vao.fillna(0).sum()) if len(L) else 0,
                  token_ra=int(L.token_ra.fillna(0).sum()) if len(L) else 0, chi_phi_usd=round(float(L.chi_phi_usd.fillna(0).sum()), 5) if len(L) else 0.0,
                  luot_json_loi=int((~L.json_doc_duoc.fillna(False).astype(bool)).sum()) if len(L) and "json_doc_duoc" in L else 0,
                  ti_le_tin_thieu=round(1 - P.id.nunique() / len(N), 3), gia_tri_la=int(P["_gia_tri_la"].sum()) if len(P) else 0)
        say(f"\n  {ma}: {st}")
        for _, x in Dm.iterrows(): rows.append({**x.to_dict(), "cau_hinh": ma, **st})
        if len(L): luot_rows.append(L.assign(cau_hinh=ma))
    O = pd.DataFrame(rows)
    if len(O):
        O = O[["cau_hinh"] + [c for c in O.columns if c not in ("cau_hinh", "nguon")]]
        O.to_csv(F_OUT, index=False, encoding="utf-8-sig")
        pd.concat(luot_rows).to_csv(F_LUOT, index=False, encoding="utf-8-sig")
        say("\n  precision trên nhóm ngẫu nhiên (n tin bộ đọc gán) / trên 150 tin:")
        for c in LP.COT_LLM:
            say(f"  {c:15s} " + " | ".join(f"{m}: " + ("-" if pd.isna(a) else f"{a:.2f}") + f" ({n}) / " + ("-" if pd.isna(b) else f"{b:.2f}")
                                         for m in ket for a, n, b in [(*O[(O.cau_hinh == m) & (O.cot == c) & (O.nhom == 'ngau_nhien')][['precision', 'n_doc_gan']].values[0],
                                                                       O[(O.cau_hinh == m) & (O.cot == c) & (O.nhom == 'tat_ca')].precision.values[0])]))
        say(f"\n  Ghi {F_OUT.as_posix()} md5 {md5(F_OUT)}; {F_LUOT.as_posix()} md5 {md5(F_LUOT)}")
    if ds: say(f"  Chi phí DeepSeek của phép thử (cộng dồn file trạng thái): {ds.st['chi_phi_usd']:.4f} USD (trần {TRAN_DS_USD})")
    LOG.close()

if __name__ == "__main__":
    main()
