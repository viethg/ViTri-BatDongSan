# w5 Bước 1c (điểm 433): đọc mô tả bằng deepseek/deepseek-v4.1-flash-1017 qua OpenRouter TRẢ PHÍ, ghim MỘT nhà cung cấp, tắt dự phòng.
# Trần 1 USD theo usage.cost (cộng dồn phép thử + chạy, file cache/w5/llm_or_tra_phi/chi_phi.json). Prompt, văn bản 'cau', 25 tin/lượt như 1b.
# Không đọc văn bản phần giu_lai. Không in văn bản tin, không in/ghi khóa.
#   --thu   : 150 tin nhãn → results/w5/c1c_thu_or.csv; điều kiện: precision 150 tin ≥ 0,9 ở tang_so, tang_nhom, can_goc, view_dep
#   --chay  : nền; pha 1 = kham_pha chưa có kết quả → gộp + chụp bản kham_pha; pha 2 = kiem_chung chưa có; pha 3 = đọc lại tin ernie đã đọc
#   --gop   : gộp mọi nguồn theo ưu tiên OpenRouter-DeepSeek > DeepSeek gọi thẳng > ernie → data/processed/w5/dac_diem_llm.parquet
# Dừng êm: tạo cache/w5/llm_or_tra_phi/DUNG.
import json, re, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "src/w5")
import llm_khach as K
import llm_prompt_dac_diem as LP
import c1b_do_dung as DD

MO_HINH = "deepseek/deepseek-v4.1-flash-1017"
NHA = "sail-research/fp4"                       # rẻ nhất (0,02 / 0,20 USD mỗi 1M token, 04/12); điều kiện chất lượng kiểm bằng --thu
TRAN_USD, SO_LUONG = 1.0, 4
D = Path("cache/w5/llm_or_tra_phi"); F_CP, F_DUNG = D / "chi_phi.json", D / "DUNG"
D_CU = Path("cache/w5/llm_chay")                # kết quả ernie / DeepSeek gọi thẳng (Bước 1b)
F_IN, MD5_IN = Path("data/processed/w5/df_cc_b0b.parquet"), "a938b43155983dedacefe74d69b996a4"
F_GOP, F_TAT_CA = Path("data/processed/w5/dac_diem_llm.parquet"), Path("data/processed/w5/dac_diem_llm_tat_ca.parquet")
F_SNAP_KP = Path("data/processed/w5/dac_diem_llm_kham_pha_or.parquet")
F_LOG = Path("results/w5/log_c1c_or.txt")
UU_TIEN = {MO_HINH: 0, "deepseek-flash": 1, "baidu/ernie-5.5-flash-preview:free": 2}
DOT1 = ["tang_so", "tang_nhom", "can_goc"]
EXTRA = {"provider": {"order": [NHA], "allow_fallbacks": False}, "reasoning": {"enabled": False}}

class ChiPhiChung:
    """Trần chi phí dùng chung cho mọi luồng, lưu ra file (cộng dồn qua các lần chạy)."""
    def __init__(self):
        self.lock = threading.Lock()
        self.v = json.loads(F_CP.read_text(encoding="utf-8")) if F_CP.exists() else {"chi_phi_usd": 0.0, "luot": 0, "nha_cung_cap": {}}
    def con(self): return self.v["chi_phi_usd"] < TRAN_USD
    def cong(self, cp, ncc):
        with self.lock:
            self.v["chi_phi_usd"] += cp; self.v["luot"] += 1
            self.v["nha_cung_cap"][str(ncc)] = self.v["nha_cung_cap"].get(str(ncc), 0) + 1
            F_CP.parent.mkdir(parents=True, exist_ok=True); F_CP.write_text(json.dumps(self.v, ensure_ascii=False), encoding="utf-8")

class KhachChung(K.Khach):
    def __init__(self, chung, khoa, ghi_loi):
        # gia_vao/gia_ra chỉ dùng khi API không trả usage.cost (đặt cao hơn giá thật để an toàn)
        super().__init__("openrouter", MO_HINH, khoa, tran_usd=1e9, gia_vao=0.10, gia_ra=1.0, extra=EXTRA, so_lan_429=4, ghi_loi=ghi_loi, timeout=240)
        self.chung = chung
    def goi(self, messages, **kw):
        if not self.chung.con(): raise K.HetTran(f"chạm trần {TRAN_USD} USD (OpenRouter trả phí)")
        if F_DUNG.exists(): raise K.HetTran("gặp file DUNG")
        kq = super().goi(messages, **kw)
        self.chung.cong(kq.get("chi_phi_usd", 0.0), kq.get("nha_cung_cap"))
        return kq

def mo_log():
    LOG = open(F_LOG, "a", encoding="utf-8"); lk = threading.Lock()
    def say(*a):
        s = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] " + " ".join(str(x) for x in a)
        with lk: print(s, flush=True); print(s, file=LOG, flush=True)
    return LOG, say

def doc_jsonl(p):
    p = Path(p)
    if not p.exists(): return []
    out = []
    for l in p.read_text(encoding="utf-8").splitlines():
        try: out.append(json.loads(l))
        except Exception: pass
    return out

# ---------------- phép thử 150 tin ----------------
def thu(say):
    k = K.doc_khoa("OPENROUTER_API_KEY"); assert k, "thiếu OPENROUTER_API_KEY"
    chung = ChiPhiChung()
    N = DD.bang_nhan(); V = pd.read_csv("data/labels/w5/mau_150_van_ban.csv", dtype={"id": str}); assert (V.id.values == N.id.values).all()
    tin = [(i, LP.van_ban_gui(a, b, "cau")) for i, a, b in zip(V.id, V.tieu_de, V.mo_ta)]
    f = D / "thu_150.jsonl"
    kh = KhachChung(chung, k, lambda h, m: say(f"    [lỗi] HTTP {h}: {m}"))
    tk = K.doc_lo_stt(kh, tin, LP.tao_prompt, f, co_lo=25, max_tokens=8000, nhat_ky=lambda x: say(f"    thử lượt: {x}"))
    ncc = sorted({str(x.get("nha_cung_cap")) for x in tk if x.get("trang_thai") == "ok"})
    say(f"  Nhà cung cấp trả lời: {ncc}; chi phí cộng dồn {chung.v['chi_phi_usd']:.5f} USD")
    R = doc_jsonl(f)
    P = pd.DataFrame([{**LP.chuan_hoa_ket_qua(r), "id": str(r["id"])} for r in R])
    C = DD.cham(N, P, "OR-" + NHA)
    # view_dep (mặt nước hoặc công viên), như c1c_dac_trung
    Nn = N[N.nhieu_can != "co"]; Pv = P.drop_duplicates("id").set_index("id").reindex(Nn.id)
    vd = lambda v: np.isin(pd.Series(v).fillna("khong_ro").astype(str).str.lower().values, ["mat_nuoc", "cong_vien"]).astype(int)
    rows = []
    for nhom, m in [("ngau_nhien", Nn.nhom.values == "ngau_nhien"), ("lam_giau", Nn.nhom.values == "lam_giau"), ("tat_ca", np.ones(len(Nn), bool))]:
        a, b = vd(Nn.view.values)[m], vd(Pv.view.values)[m]
        rows.append(dict(nguon="OR-" + NHA, cot="view_dep", nhom=nhom, n_cham=int(m.sum()), n_doc_gan=int(b.sum()),
                         precision=round((a & b).sum() / b.sum(), 3) if b.sum() else np.nan, n_nhan_gan=int(a.sum()),
                         recall=round((a & b).sum() / a.sum(), 3) if a.sum() else np.nan, khop=round((a == b).mean(), 3)))
    C = pd.concat([C, pd.DataFrame(rows)], ignore_index=True)
    C.to_csv("results/w5/c1c_thu_or.csv", index=False, encoding="utf-8-sig")
    t = C[C.nhom == "tat_ca"].set_index("cot"); nn = C[C.nhom == "ngau_nhien"].set_index("cot")
    say("  cột            | 150 tin: P (n gán) R | ngẫu nhiên: P (n)")
    for c in ["tang_so", "tang_nhom", "can_goc", "view_dep", "nhieu_can", "view", "nguoi_dang", "so_hong", "noi_that", "uu_dai", "tinh_trang", "loai_hinh", "chiet_khau_pct"]:
        if c in t.index: say(f"  {c:14s} | {t.at[c, 'precision']} ({t.at[c, 'n_doc_gan']}) {t.at[c, 'recall']} | {nn.at[c, 'precision']} ({nn.at[c, 'n_doc_gan']})")
    dat = {c: bool(t.at[c, "precision"] >= 0.9) for c in ["tang_so", "tang_nhom", "can_goc", "view_dep"]}
    say(f"  Điều kiện điểm 433 (precision 150 tin ≥ 0,9): {dat} → {'ĐẠT, được chạy' if all(dat.values()) else 'KHÔNG ĐẠT đủ — báo điều phối'}")
    (D / "thu_dat.json").write_text(json.dumps(dict(dat=dat, nha_cung_cap=ncc), ensure_ascii=False), encoding="utf-8")
    return all(dat.values())

# ---------------- gộp ----------------
def gop(say, chup_kham_pha=False):
    rows = []
    for p in ["kham_pha", "kiem_chung"]:
        for f in [D_CU / f"{p}.jsonl"] + sorted(D.glob(f"or_{p}_t*.jsonl")):
            for r in doc_jsonl(f):
                o = LP.chuan_hoa_ket_qua(r); o.pop("_gia_tri_la", None)
                rows.append({"id": str(r["id"]), **o, "mo_hinh": r.get("_mo_hinh"), "phan": p})
    T = pd.DataFrame(rows)
    T["uu_tien"] = T.mo_hinh.map(UU_TIEN).fillna(9)
    T = T.sort_values(["id", "uu_tien"], kind="stable")
    T.drop(columns="uu_tien").to_parquet(F_TAT_CA, index=False)
    G = T.drop_duplicates("id", keep="first").drop(columns="uu_tien").assign(nguon="llm")
    G.to_parquet(F_GOP, index=False)
    say(f"  Gộp: {len(T):,} lượt đọc → {len(G):,} tin; theo phần × mô hình {G.groupby(['phan', 'mo_hinh']).size().to_dict()}; "
        f"{F_GOP.as_posix()} md5 {K_md5(F_GOP)}; bảng mọi lượt đọc {F_TAT_CA.as_posix()}")
    if chup_kham_pha:
        G[G.phan == "kham_pha"].to_parquet(F_SNAP_KP, index=False)
        say(f"  Chụp bản kham_pha cho 1c: {F_SNAP_KP.as_posix()} md5 {K_md5(F_SNAP_KP)} ({int((G.phan == 'kham_pha').sum()):,} tin)")
    return G

def K_md5(p):
    import hashlib; h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

# ---------------- chạy nền ----------------
def chay(say):
    dat = json.loads((D / "thu_dat.json").read_text(encoding="utf-8")) if (D / "thu_dat.json").exists() else None
    assert dat and all(dat["dat"].values()), "phép thử 150 tin chưa đạt → không chạy"
    k = K.doc_khoa("OPENROUTER_API_KEY"); chung = ChiPhiChung()
    import pyarrow.parquet as pq, c1b_chay_nen as CN
    assert K_md5(F_IN) == MD5_IN
    T = pq.read_table(F_IN, columns=["id", "phan", "name", "description"], filters=[("phan", "in", ["kham_pha", "kiem_chung"])]).to_pandas()
    assert not (T.phan == "giu_lai").any(); T["id"] = T.id.astype(str)
    pat = re.compile("|".join(p for c in DOT1 for p in CN.KW_COT[c]))
    T = T[[bool(pat.search((str(a) + " . " + (b if isinstance(b, str) else "")).lower())) for a, b in zip(T["name"], T.description)]]
    say(f"  Tin có từ khóa cột đợt 1: {len(T):,} ({T.phan.value_counts().to_dict()}); nhà cung cấp ghim {NHA}, allow_fallbacks = false; {SO_LUONG} luồng; "
        f"chi phí đã dùng {chung.v['chi_phi_usd']:.5f} / {TRAN_USD} USD")
    def da_doc():
        s = {}
        for p in ["kham_pha", "kiem_chung"]:
            for r in doc_jsonl(D_CU / f"{p}.jsonl"): s.setdefault(str(r["id"]), set()).add(r.get("_mo_hinh"))
            for f in D.glob(f"or_{p}_t*.jsonl"):
                for r in doc_jsonl(f): s.setdefault(str(r["id"]), set()).add(r.get("_mo_hinh"))
        return s
    def mot_pha(ten, p, chon):
        s = da_doc(); X = T[(T.phan == p) & T.id.map(lambda i: chon(s.get(i, set())))]
        tin = [(i, LP.van_ban_gui(a, b, "cau")) for i, a, b in zip(X.id, X["name"], X.description)]
        say(f"  === {ten}: {len(tin):,} tin phần {p} ===")
        if not tin: return "xong"
        phan_luong = [tin[j::SO_LUONG] for j in range(SO_LUONG)]
        tk_all = []
        def lam(j):
            kh = KhachChung(chung, k, lambda h, m: say(f"    [lỗi] luồng {j}: HTTP {h}: {m}"))
            for vong in range(2):   # vòng 2: gửi lại tin còn thiếu
                xong = {str(r["id"]) for r in doc_jsonl(D / f"or_{p}_t{j}.jsonl")}
                con = [t for t in phan_luong[j] if t[0] not in xong]
                if not con: break
                for i0 in range(0, len(con), 100):
                    tk = K.doc_lo_stt(kh, con[i0:i0 + 100], LP.tao_prompt, D / f"or_{p}_t{j}.jsonl", co_lo=25, max_tokens=8000)
                    tk_all.extend(tk)
                    if any(str(x.get("trang_thai", "")).startswith("dừng") for x in tk): return "dừng"
            return "xong"
        t0 = time.time(); stop = threading.Event()
        def bao():
            while not stop.wait(600):
                ok = [x for x in tk_all if x.get("trang_thai") == "ok"]
                say(f"  TIẾN ĐỘ {ten}: lượt ok {len(ok)}, tin khớp {sum(x.get('khop', 0) for x in ok):,}/{len(tin):,}; lượt lỗi {len(tk_all) - len(ok)}; "
                    f"chi phí cộng dồn {chung.v['chi_phi_usd']:.4f} USD; nhà cung cấp {chung.v['nha_cung_cap']}")
        threading.Thread(target=bao, daemon=True).start()
        with ThreadPoolExecutor(SO_LUONG) as ex: kq = list(ex.map(lam, range(SO_LUONG)))
        stop.set()
        ok = [x for x in tk_all if x.get("trang_thai") == "ok"]
        say(f"  {ten} kết thúc ({time.time() - t0:.0f} s): {kq}; lượt ok {len(ok)}, lỗi {len(tk_all) - len(ok)}; tin khớp {sum(x.get('khop', 0) for x in ok):,}/{len(tin):,}; "
            f"token vào {sum(x.get('token_vao', 0) for x in tk_all):,}, ra {sum(x.get('token_ra', 0) for x in tk_all):,}; chi phí cộng dồn {chung.v['chi_phi_usd']:.4f} USD; "
            f"nhà cung cấp {chung.v['nha_cung_cap']}")
        return "dừng" if "dừng" in kq else "xong"
    chua = lambda ms: len(ms) == 0
    r1 = mot_pha("PHA 1 (khám phá còn lại)", "kham_pha", chua)
    gop(say, chup_kham_pha=True); say(f"  XONG PHA 1 ({r1})")
    if r1 == "dừng": return
    r2 = mot_pha("PHA 2 (kiểm chứng còn lại)", "kiem_chung", chua)
    gop(say); say(f"  XONG PHA 2 ({r2})")
    if r2 == "dừng": return
    r3 = mot_pha("PHA 3 (đọc lại tin ernie)", "kham_pha", lambda ms: MO_HINH not in ms and "baidu/ernie-5.5-flash-preview:free" in ms)
    gop(say); say(f"  XONG PHA 3 ({r3})")

def main():
    D.mkdir(parents=True, exist_ok=True)
    LOG, say = mo_log()
    say(f"===== w5 Bước 1c — OpenRouter trả phí {MO_HINH} @ {NHA} ({' '.join(sys.argv[1:])}) =====")
    if "--thu" in sys.argv: thu(say)
    elif "--chay" in sys.argv: chay(say)
    elif "--gop" in sys.argv: gop(say)
    LOG.close()

if __name__ == "__main__":
    main()
