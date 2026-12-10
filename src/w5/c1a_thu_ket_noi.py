# w5 Bước 1a (3): thử kết nối LLM (OpenRouter mô hình miễn phí, DeepSeek deepseek-flash tắt suy nghĩ).
# Mỗi nhà cung cấp ≤ 3 lượt gọi suy luận, mỗi lượt 5 tin lấy từ phần GIỮ LẠI (chỉ văn bản đã che SĐT/email, không gửi giá).
# Không in khóa, không in văn bản tin. Chạy: python src/w5/c1a_thu_ket_noi.py
#   → results/w5/c1a_mo_hinh_free.csv, results/w5/log_c1a_thu_ket_noi.txt; cache/w5/llm_thu/*.jsonl (kết quả nhãn, ngoài git)
import hashlib, json, sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "src/w5")
import llm_khach as K

F_IN = Path("data/processed/w5/df_cc_b0b.parquet")
F_FREE, F_LOG = Path("results/w5/c1a_mo_hinh_free.csv"), Path("results/w5/log_c1a_thu_ket_noi.txt")
D_CACHE = Path("cache/w5/llm_thu")
UU_TIEN_FREE = ["deepseek/", "qwen/", "meta-llama/llama-3.3-70b", "google/gemma", "mistralai/"]
TU_KHOA = [r"tầng", r"lầu", r"căn\s*(?:số|mã)?\s*[a-z]?\d", r"view", r"nhìn", r"hướng", r"chính\s*chủ", r"bán\s*lại", r"chuyển\s*nhượng",
           r"mở\s*bán", r"chủ\s*đầu\s*tư", r"cđt", r"giỏ\s*hàng", r"booking", r"quỹ\s*căn", r"cắt\s*lỗ", r"sông", r"hồ", r"công\s*viên"]
HE_THONG = ("Bạn đọc tin rao bán căn hộ chung cư ở Việt Nam và trích thông tin. Chỉ ghi điều tin NÓI RÕ, không đoán. "
            "Trả về DUY NHẤT một JSON dạng {\"ket_qua\": [{\"id\": ..., \"tang_so\": số nguyên hoặc null, \"tang_nhom\": \"thap|trung|cao|khong_ro\", "
            "\"view\": \"mat_nuoc|cong_vien|thanh_pho|noi_khu|khong_ro\", \"nguoi_dang\": \"chu_dau_tu|ban_lai|khong_ro\"}]}, "
            "mỗi tin một phần tử, đúng id đã cho. tang_so là tầng của căn đang bán (không phải số tầng của tòa, tầng hầm, tầng tiện ích); "
            "mã căn như A-1205 thì tầng 12. tang_nhom theo chữ của tin. view phải có đối tượng cụ thể (sông/hồ/biển → mat_nuoc; công viên → cong_vien; "
            "thành phố/landmark → thanh_pho; nội khu/bể bơi → noi_khu); 'view đẹp' không kèm đối tượng → khong_ro. "
            "nguoi_dang: chu_dau_tu nếu là chủ đầu tư/đại lý phân phối (mở bán, giỏ hàng, booking, quỹ căn, chính sách bán hàng); "
            "ban_lai nếu chủ nhà/môi giới bán căn đã mua (chính chủ, bán lại, chuyển nhượng).")
def tao_prompt(lo):
    return [{"role": "system", "content": HE_THONG},
            {"role": "user", "content": "\n\n".join(f"### id: {i}\n{v}" for i, v in lo)}]

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def main():
    import requests
    LOG = open(F_LOG, "w", encoding="utf-8")
    def say(*a):
        s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
    say(f"===== w5 Bước 1a (3): thử kết nối LLM ({time.strftime('%Y-%m-%d %H:%M')}) =====")
    k_or, k_ds = K.doc_khoa("OPENROUTER_API_KEY"), K.doc_khoa("DEEPSEEK_API_KEY")
    say(f"  Khóa: OPENROUTER_API_KEY {'có' if k_or else 'KHÔNG CÓ'}; DEEPSEEK_API_KEY {'có' if k_ds else 'KHÔNG CÓ'} (không in giá trị)")

    # ---- 15 tin phần giữ lại (seed 42), văn bản = câu chứa từ khóa của tiêu đề + mô tả, đã che ----
    S = pd.read_parquet(F_IN, columns=["id", "phan", "du_an", "name", "description"])
    G = S[(S.phan == "giu_lai") & (S.du_an != "")].reset_index(drop=True)
    assert (G.phan == "giu_lai").all()
    idx = np.random.default_rng(42).choice(len(G), 15, replace=False)
    tin = []
    for i in idx:
        vb = K.che(str(G["name"][i]) + ". " + str(G.description[i] or ""))
        tin.append((G.id[i], K.cau_chua_tu_khoa(vb, TU_KHOA, toi_da=1200, ke=0) or vb[:600]))
    say(f"  15 tin phần giu_lai (seed 42); độ dài văn bản gửi (ký tự): trung vị {int(np.median([len(v) for _, v in tin]))}, tối đa {max(len(v) for _, v in tin)}")

    tong = []
    # ---- OpenRouter ----
    if k_or:
        H = {"Authorization": f"Bearer {k_or}"}
        r = requests.get("https://openrouter.ai/api/v1/models", timeout=60)
        say(f"\n--- OpenRouter: GET /api/v1/models → HTTP {r.status_code}")
        free = pd.DataFrame([dict(id=m["id"], ten=m.get("name"), ngu_canh=m.get("context_length"),
                                  max_ra=(m.get("top_provider") or {}).get("max_completion_tokens"))
                             for m in r.json().get("data", []) if m["id"].endswith(":free")]).sort_values("id")
        free.to_csv(F_FREE, index=False, encoding="utf-8-sig")
        say(f"  Mô hình miễn phí (id kết thúc ':free'): {len(free)} → {F_FREE.as_posix()}")
        r = requests.get("https://openrouter.ai/api/v1/key", headers=H, timeout=60)
        d = (r.json() or {}).get("data", {}) if r.status_code == 200 else {}
        say(f"  GET /api/v1/key → HTTP {r.status_code}; lượt miễn phí trong ngày: {d.get('free_model_daily_requests')}; "
            f"hạn mức tín dụng (limit) {d.get('limit')}, còn {d.get('limit_remaining')}; is_free_tier {d.get('is_free_tier')}; usage_daily {d.get('usage_daily')}")
        chon = next((m for p in UU_TIEN_FREE for m in free.id if m.startswith(p)), None) or (free.sort_values("ngu_canh", ascending=False).id.iloc[0] if len(free) else None)
        say(f"  Mô hình chọn (theo thứ tự ưu tiên {UU_TIEN_FREE}): {chon}")
        if chon:
            kh = K.Khach("openrouter", chon, k_or, tran_usd=1.0, tran_luot=3, tran_free_ngay=950, file_trang_thai=D_CACHE / "trang_thai_openrouter.json")
            f = D_CACHE / "thu_openrouter.jsonl"
            if f.exists(): f.unlink()   # phép thử: luôn gọi lại từ đầu (file là kết quả nháp của chính script này)
            tk = K.doc_lo(kh, tin, tao_prompt, f, co_lo=5, max_tokens=1500, goi_lai_thieu=False,
                          nhat_ky=lambda x: say(f"    lượt: {x}"))
            tong.append(("openrouter", chon, tk, kh.luot_phien))
    # ---- DeepSeek ----
    if k_ds:
        r = requests.get("https://api.deepseek.com/models", headers={"Authorization": f"Bearer {k_ds}"}, timeout=60)
        ids = [m["id"] for m in (r.json() or {}).get("data", [])] if r.status_code == 200 else []
        say(f"\n--- DeepSeek: GET /models → HTTP {r.status_code}; mô hình: {ids}")
        if "deepseek-flash" in ids:
            kh = K.Khach("deepseek", "deepseek-flash", k_ds, tran_usd=1.0, tran_luot=3, file_trang_thai=D_CACHE / "trang_thai_deepseek.json",
                         gia_vao=0.30, gia_ra=1.20, extra={"thinking": {"type": "disabled"}})
            f = D_CACHE / "thu_deepseek.jsonl"
            if f.exists(): f.unlink()
            tk = K.doc_lo(kh, tin, tao_prompt, f, co_lo=5, max_tokens=1500, goi_lai_thieu=False,
                          nhat_ky=lambda x: say(f"    lượt: {x}"))
            tong.append(("deepseek", "deepseek-flash", tk, kh.luot_phien))
        else:
            say("  Không có 'deepseek-flash' trong danh sách → không gọi.")
    say("\n--- Tóm tắt ---")
    for nha, mh, tk, nl in tong:
        ok = [x for x in tk if x.get("trang_thai") == "ok"]
        say(f"  {nha} ({mh}): {nl} lượt POST (trần 3); lượt thành công {len(ok)}; tin khớp {sum(x.get('khop', 0) for x in tk)}/15; "
            f"JSON đọc được {sum(1 for x in tk if x.get('json_doc_duoc'))}/{len(tk)}; giây/lượt {[x.get('giay') for x in tk]}; "
            f"token vào {sum(x.get('token_vao', 0) for x in tk)}, ra {sum(x.get('token_ra', 0) for x in tk)}; chi phí {sum(x.get('chi_phi_usd', 0) for x in tk):.6f} USD")
        f = D_CACHE / f"thu_{nha}.jsonl"
        if f.exists():
            R = pd.DataFrame([json.loads(l) for l in f.read_text(encoding="utf-8").splitlines()])
            say(f"    trường có giá trị (không in nội dung tin): " + "; ".join(f"{c} {int((R[c].notna() & (R[c].astype(str) != 'khong_ro')).sum())}/{len(R)}" for c in ["tang_so", "tang_nhom", "view", "nguoi_dang"] if c in R))
    say(f"\n  md5 {F_FREE.as_posix()}: {md5(F_FREE) if F_FREE.exists() else '-'}")
    LOG.close()

if __name__ == "__main__":
    main()
