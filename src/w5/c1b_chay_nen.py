# w5 Bước 1b (5): chạy LLM nền trên phần kham_pha rồi kiem_chung (KHÔNG đọc phần giu_lai, kể cả văn bản), chỉ tin có từ khóa của các cột cần LLM.
# Thứ tự nhà cung cấp: OpenRouter :free (≤ 950 lượt/ngày UTC) → DeepSeek (cộng dồn cả bước ≤ 0,90 USD, gồm phép thử) → hết cả hai: chờ sang ngày UTC
# mới rồi dùng lại OpenRouter; OpenRouter lỗi kéo dài và DeepSeek hết tiền → dừng, ghi số tin còn thiếu.
# Chạy tiếp được khi đứt (JSONL theo phần ở cache/w5/llm_chay/). Dừng êm: tạo file cache/w5/llm_chay/DUNG.
# Không in văn bản tin, không in/ghi khóa. Cấu hình đọc từ results/w5/c1b_chay_cau_hinh.json (do c1b_chon_nguon.py ghi).
# Chạy: python src/w5/c1b_chay_nen.py [--dem] [--gop]
#   --dem: chỉ đếm số tin sẽ gửi rồi thoát;  --gop: chỉ gộp JSONL hiện có thành data/processed/w5/dac_diem_llm.parquet
import hashlib, json, re, sys, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "src/w5")
import llm_khach as K
import llm_prompt_dac_diem as LP

F_IN, MD5_IN = Path("data/processed/w5/df_cc_b0b.parquet"), "a938b43155983dedacefe74d69b996a4"
F_CH = Path("results/w5/c1b_chay_cau_hinh.json")
D = Path("cache/w5/llm_chay"); F_DUNG = D / "DUNG"
F_LOG, F_OUT = Path("results/w5/log_c1b_chay.txt"), Path("data/processed/w5/dac_diem_llm.parquet")
F_TT_OR = Path("cache/w5/llm_thu/trang_thai_openrouter.json")       # chung với phép thử → trần 950/ngày UTC tính cả lượt thử
F_TT_DS_THU, F_TT_DS = Path("cache/w5/llm_thu_c1b/trang_thai_deepseek.json"), D / "trang_thai_deepseek.json"
TRAN_DS_CA_BUOC, TRAN_OR_NGAY = 0.90, 950
PHAN = ["kham_pha", "kiem_chung"]
THU_TU = ["kiem_chung", "kham_pha"]   # Bước 1c (điểm 432): kiểm chứng chạy trước, phần khám phá còn lại sau
KW_COT = {   # từ khóa lọc tin gửi đi, theo cột
    "tang_so": [r"tầng\s*(?:số\s*)?\d", r"lầu\s*\d", r"mã\s*căn", r"căn\s*(?:hộ\s*)?(?:số\s*)?[a-z]{0,2}\d?\s*[-.]?\s*\d{3,4}\b", r"\b[a-z]{1,2}\d{0,2}\s*[-.]\s*\d{1,2}\s*[-.]\s*\d{2}\b"],
    "tang_nhom": [r"tầng\s*(?:thấp|trung|cao|trệt)"],
    "view": [r"view", r"nhìn\s*(?:ra|thẳng|xuống|về|trọn|toàn)", r"tầm\s*nhìn", r"ngắm"],
    "can_goc": [r"căn\s*góc", r"mặt\s*thoáng", r"góc\s*(?:2|3|hai|ba)\s*mặt"],
    "nguoi_dang": [r"chính\s*chủ", r"bán\s*lại", r"nhượng", r"mở\s*bán", r"giỏ\s*hàng", r"quỹ\s*căn", r"booking", r"chủ\s*đầu\s*tư", r"\bcđt\b", r"nhà\s*mình", r"gia\s*đình"],
    "noi_that": [r"nội\s*thất", r"\bfull\b", r"bàn\s*giao", r"\bthô\b"],
    "so_hong": [r"sổ", r"hđmb", r"hợp\s*đồng"],
    "loai_hinh": [r"xã\s*hội", r"noxh", r"tái\s*định\s*cư", r"tập\s*thể", r"\bktt\b", r"mini", r"ccmn", r"condotel", r"officetel", r"50\s*năm", r"dịch\s*vụ"],
    "tinh_trang": [r"bàn\s*giao", r"xây", r"thi\s*công", r"ở\s*ngay", r"đang\s*ở", r"cho\s*thuê", r"chưa\s*ở"],
    "uu_dai": [r"chiết\s*khấu", r"ưu\s*đãi", r"hỗ\s*trợ", r"ân\s*hạn", r"tặng", r"miễn\s*phí", r"\bck\b"],
    "chiet_khau_pct": [r"chiết\s*khấu", r"\bck\b"],
}

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def gia_deepseek(now=None):
    """deepseek-flash, USD / 1M token (vào cache miss, ra). Cao điểm 01–04 và 06–10 UTC, thứ Hai–thứ Sáu (NHAT_KY_W5.md)."""
    now = now or datetime.now(timezone.utc)
    cao = now.weekday() < 5 and (1 <= now.hour < 4 or 6 <= now.hour < 10)
    return (0.30, 1.20) if cao else (0.15, 0.60)

def doc_tin(cot):
    import pyarrow.parquet as pq
    T = pq.read_table(F_IN, columns=["id", "phan", "name", "description"], filters=[("phan", "in", PHAN)]).to_pandas()
    assert set(T.phan.unique()) <= set(PHAN) and not (T.phan == "giu_lai").any()
    pat = re.compile("|".join(p for c in cot for p in KW_COT.get(c, [])))
    co = np.array([bool(pat.search((str(a) + " . " + (b if isinstance(b, str) else "")).lower())) for a, b in zip(T["name"], T.description)])
    return T, co

def da_xong():
    s = {}
    for p in PHAN:
        f = D / f"{p}.jsonl"
        if f.exists():
            for line in f.read_text(encoding="utf-8").splitlines():
                try: s[str(json.loads(line)["id"])] = p
                except Exception: pass
    return s

def gop(say):
    rows = []
    for p in PHAN:
        f = D / f"{p}.jsonl"
        if not f.exists(): continue
        for line in f.read_text(encoding="utf-8").splitlines():
            try: r = json.loads(line)
            except Exception: continue
            o = LP.chuan_hoa_ket_qua(r); o.pop("_gia_tri_la", None)
            rows.append({"id": str(r["id"]), **o, "nguon": "llm", "mo_hinh": r.get("_mo_hinh"), "phan": p})
    P = pd.DataFrame(rows).drop_duplicates("id", keep="first")
    P.to_parquet(F_OUT, index=False)
    say(f"  Gộp {len(P):,} tin → {F_OUT.as_posix()} md5 {md5(F_OUT)}; theo phần {P.phan.value_counts().to_dict() if len(P) else {}}")

def main():
    D.mkdir(parents=True, exist_ok=True)
    LOG = open(F_LOG, "a", encoding="utf-8")
    def say(*a):
        s = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] " + " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
    if "--gop" in sys.argv: gop(say); return
    CH = json.loads(F_CH.read_text(encoding="utf-8"))
    cot, cach, lo_ds, mh_or = CH["cot_can_llm"], CH["cach_gui"], int(CH["co_lo_deepseek"]), CH.get("mo_hinh_openrouter_id")
    say(f"===== w5 Bước 1b (5): chạy LLM nền — cột cần LLM {cot}; văn bản '{cach}'; OpenRouter {mh_or}; DeepSeek {lo_ds} tin/lượt =====")
    assert md5(F_IN) == MD5_IN
    DOT1 = ["tang_so", "tang_nhom", "view", "can_goc"]
    cot_loc = [c for c in cot if c in DOT1] or cot   # lọc theo cột đợt 1 cần LLM (cột khác vẫn được trích, vì prompt hỏi đủ 12 cột)
    say(f"  Lọc tin theo từ khóa của: {cot_loc}")
    T, co = doc_tin(cot_loc)
    say(f"  Đọc {len(T):,} tin phần {PHAN} (không đọc giu_lai; assert đạt). Có từ khóa của cột cần LLM: {int(co.sum()):,} "
        f"({'; '.join(f'{p} {int(co[T.phan.values == p].sum()):,}/{int((T.phan == p).sum()):,}' for p in PHAN)})")
    xong = da_xong()
    G = T[co].copy(); G["thu_tu"] = G.phan.map({p: i for i, p in enumerate(THU_TU)}); G = G.sort_values(["thu_tu"], kind="stable")
    con = G[~G.id.astype(str).isin(xong)]
    say(f"  Đã có kết quả {len(xong):,}; SẼ GỬI {len(con):,} tin ({'; '.join(f'{p} {int((con.phan == p).sum()):,}' for p in PHAN)})")
    if "--dem" in sys.argv: LOG.close(); return
    tin = {p: [(str(i), LP.van_ban_gui(a, b, cach)) for i, a, b in zip(con.id[con.phan == p], con["name"][con.phan == p], con.description[con.phan == p])] for p in PHAN}
    del T, G

    k_or, k_ds = K.doc_khoa("OPENROUTER_API_KEY"), K.doc_khoa("DEEPSEEK_API_KEY")
    chi_thu = json.loads(F_TT_DS_THU.read_text(encoding="utf-8")).get("chi_phi_usd", 0.0) if F_TT_DS_THU.exists() else 0.0
    tran_ds = max(0.0, TRAN_DS_CA_BUOC - chi_thu)
    say(f"  DeepSeek: phép thử đã dùng {chi_thu:.4f} USD → trần chạy nền {tran_ds:.4f} USD (cả bước ≤ {TRAN_DS_CA_BUOC}). Khóa OR {'có' if k_or else 'không'}, DS {'có' if k_ds else 'không'}")
    def ghi_loi(http, mo_ta): say(f"    [lỗi] HTTP {http}: {mo_ta}")
    kor = K.Khach("openrouter", mh_or, k_or, tran_usd=1e9, tran_free_ngay=TRAN_OR_NGAY, file_trang_thai=F_TT_OR, so_lan_429=4, ghi_loi=ghi_loi, timeout=240,
                  extra={"reasoning": {"enabled": False}}) if (k_or and mh_or) else None   # như phép thử (c1b_thu_llm.py lần 2)
    if kor: assert mh_or.endswith(":free")
    kds = K.Khach("deepseek", "deepseek-flash", k_ds, tran_usd=tran_ds, file_trang_thai=F_TT_DS, gia_vao=0.30, gia_ra=1.20,
                  extra={"thinking": {"type": "disabled"}}, so_lan_429=4, ghi_loi=ghi_loi) if k_ds else None

    tk_all = {"openrouter": [], "deepseek": []}
    t_log = 0.0; or_loi_lien = 0; or_tam_dung_den = 0.0
    def bao_cao(bat_buoc=False):
        nonlocal t_log
        if not bat_buoc and time.time() - t_log < 600: return
        t_log = time.time(); x = da_xong()
        tong = {p: len(tin[p]) + sum(1 for v in xong.values() if v == p) for p in PHAN}
        st_or = kor.st["free_ngay"].get(kor._ngay(), 0) if kor else 0
        say(f"  TIẾN ĐỘ: " + "; ".join(f"{p} {sum(1 for v in x.values() if v == p):,}/{tong[p]:,}" for p in PHAN)
            + f" | OpenRouter lượt hôm nay (UTC) {st_or}/{TRAN_OR_NGAY}, lượt phiên {len(tk_all['openrouter'])}"
            + f" | DeepSeek lượt {len(tk_all['deepseek'])}, chi phí chạy nền {kds.st['chi_phi_usd'] if kds else 0:.4f}/{tran_ds:.4f} USD")

    def da_thu(tk, n):   # số tin của khối đã thực sự gửi (lượt bị chặn bởi trần thì chưa gửi)
        return min(n, sum(x.get("so_tin", 0) for x in tk if not str(x.get("trang_thai", "")).startswith("dừng")))
    ly_do = None
    for vong in range(2):                  # vòng 2: gửi lại tin chưa có kết quả (bị trần chặn giữa khối, lỗi mạng, JSON hỏng)
        x0 = da_xong()
        con_vong = {q: [t for t in tin[q] if t[0] not in x0] for q in PHAN}
        if not any(con_vong.values()): break
        say(f"  Vòng {vong + 1}: còn {sum(len(v) for v in con_vong.values()):,} tin")
        for p in THU_TU:
            ds_tin = con_vong[p]; i = 0
            while i < len(ds_tin):
                if F_DUNG.exists(): ly_do = "DUNG"; break
                bao_cao()
                dung_or = kor is not None and time.time() >= or_tam_dung_den and kor.st["free_ngay"].get(kor._ngay(), 0) < TRAN_OR_NGAY
                if dung_or:
                    lo = ds_tin[i:i + 25 * 4]
                    tk = K.doc_lo_stt(kor, lo, LP.tao_prompt, D / f"{p}.jsonl", co_lo=25, max_tokens=8000, nghi_giay=3.2)
                    tk_all["openrouter"] += tk
                    if kor.st["chi_phi_usd"] > 0: say(f"  DỪNG: OpenRouter báo chi phí {kor.st['chi_phi_usd']} > 0"); ly_do = "chi_phi_or"; break
                    ok = sum(1 for x in tk if x.get("trang_thai") == "ok" and x.get("khop", 0) > 0)
                    if ok == 0:
                        or_loi_lien += 1
                        if or_loi_lien >= 3: or_tam_dung_den = time.time() + 1800; or_loi_lien = 0; say("  OpenRouter lỗi kéo dài (3 khối liền) → tạm dùng DeepSeek 30 phút")
                    else: or_loi_lien = 0
                    i += da_thu(tk, len(lo)); continue
                if kds is not None and kds.st["chi_phi_usd"] < tran_ds:
                    kds.gia_vao, kds.gia_ra = gia_deepseek()
                    lo = ds_tin[i:i + lo_ds * 4]
                    tk = K.doc_lo_stt(kds, lo, LP.tao_prompt, D / f"{p}.jsonl", co_lo=lo_ds, max_tokens=8000)
                    tk_all["deepseek"] += tk
                    i += da_thu(tk, len(lo)); continue
                if kor is not None and kor.st["free_ngay"].get(kor._ngay(), 0) >= TRAN_OR_NGAY:
                    mai = (datetime.now(timezone.utc) + timedelta(days=1)).replace(hour=0, minute=5, second=0, microsecond=0)
                    say(f"  OpenRouter hết {TRAN_OR_NGAY} lượt hôm nay, DeepSeek hết trần → chờ tới {mai:%Y-%m-%d %H:%M} UTC"); bao_cao(True)
                    while datetime.now(timezone.utc) < mai and not F_DUNG.exists(): time.sleep(60)
                    continue
                if kor is not None and time.time() < or_tam_dung_den:
                    ly_do = "or_loi_ds_het"; say("  OpenRouter lỗi kéo dài, DeepSeek hết trần → dừng."); break
                ly_do = "het_nha_cung_cap"; say("  Không còn nhà cung cấp nào → dừng."); break
            if ly_do: break
        if ly_do: break
    if ly_do == "DUNG": say("  Gặp file DUNG → dừng êm.")
    bao_cao(True)
    x = da_xong(); thieu = {p: len(tin[p]) + sum(1 for v in xong.values() if v == p) - sum(1 for v in x.values() if v == p) for p in PHAN}
    say(f"  KẾT THÚC. Tin còn thiếu theo phần: {thieu}")
    gop(say); LOG.close()

if __name__ == "__main__":
    main()
