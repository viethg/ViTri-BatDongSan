"""Thư viện gọi LLM cho w5 (OpenRouter, DeepSeek). Import không có tác dụng phụ.

- Khóa: biến môi trường, hoặc file .env (python-dotenv nếu có; không thì tự đọc dòng KEY=...). Không in, không ghi khóa.
- Gộp nhiều tin mỗi lượt; cắt văn bản thành câu chứa từ khóa; kiểm số dòng trả về khớp số tin, gọi lại tin thiếu.
- Ghi từng phần ra file JSONL, chạy tiếp được khi đứt (tin đã có kết quả thì bỏ qua).
- Trần chi phí (mặc định 1 USD mỗi nhà cung cấp); trần lượt OpenRouter miễn phí (mặc định 950/ngày, đếm trong file trạng thái);
  trần tổng số lượt gọi (tham số, để phép thử chỉ gọi ≤ 3 lượt). Lỗi 429: chờ (Retry-After / X-RateLimit-Reset / lũy thừa) rồi thử lại.
Giá DeepSeek (api-docs.deepseek.com/quick_start/pricing, đọc 04/12/2026): deepseek-flash, giờ cao điểm (lấy mức cao để an toàn)
cache miss 0,30 USD / 1M token vào, 1,20 USD / 1M token ra. OpenRouter: lấy `usage.cost` nếu API trả về (mô hình :free = 0).
"""
import json, os, re, time, unicodedata
from datetime import datetime, timezone
from pathlib import Path

PHONE = re.compile(r"\+?\d(?:[\s.\-]?\d){8,}")
EMAIL = re.compile(r"[\w.+\-]+@[\w\-]+(?:\.[\w\-]+)+")
def che(s):
    s = unicodedata.normalize("NFC", s) if isinstance(s, str) else ""
    return EMAIL.sub("[EMAIL]", PHONE.sub("[SĐT]", s))

def doc_khoa(ten, env_file=".env"):
    """Trả giá trị khóa hoặc None. Không in."""
    v = os.environ.get(ten)
    if v: return v.strip()
    p = Path(env_file)
    if not p.exists(): return None
    try:
        from dotenv import dotenv_values
        return (dotenv_values(p).get(ten) or "").strip() or None
    except Exception:
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith(ten + "="): return line.split("=", 1)[1].strip().strip('"').strip("'") or None
    return None

def cau_chua_tu_khoa(van_ban, tu_khoa, toi_da=1200, ke=0):
    """Tách câu (theo . ! ? ; xuống dòng), giữ câu có ít nhất một từ khóa (regex, chữ thường) và `ke` câu kề; cắt ở `toi_da` ký tự.
    Không có câu nào khớp thì trả chuỗi rỗng (không gửi)."""
    cau = [c.strip() for c in re.split(r"(?<=[.!?;])\s+|\n+", van_ban or "") if c.strip()]
    pat = re.compile("|".join(tu_khoa), re.I)
    giu = set()
    for i, c in enumerate(cau):
        if pat.search(c.lower()):
            giu.update(range(max(0, i - ke), min(len(cau), i + ke + 1)))
    s = " ".join(cau[i] for i in sorted(giu))
    return s[:toi_da]

class HetTran(Exception):
    pass

class Khach:
    def __init__(self, nha, model, khoa, tran_usd=1.0, tran_luot=None, tran_free_ngay=950, file_trang_thai=None,
                 gia_vao=None, gia_ra=None, extra=None, timeout=180, so_lan_429=6, ghi_loi=None):
        self.nha, self.model, self._khoa = nha, model, khoa
        self.url = {"openrouter": "https://openrouter.ai/api/v1/chat/completions", "deepseek": "https://api.deepseek.com/chat/completions"}[nha]
        self.tran_usd, self.tran_luot, self.tran_free_ngay = tran_usd, tran_luot, tran_free_ngay
        self.gia_vao, self.gia_ra = gia_vao, gia_ra
        self.extra = extra or {}
        self.timeout = timeout
        self.ft = Path(file_trang_thai) if file_trang_thai else None
        self.st = {"chi_phi_usd": 0.0, "luot": 0, "free_ngay": {}}
        if self.ft and self.ft.exists(): self.st.update(json.loads(self.ft.read_text(encoding="utf-8")))
        self.luot_phien = 0
        self.so_lan_429 = so_lan_429          # số lần thử lại khi gặp 429 (thăm dò mô hình miễn phí: 1)
        self.ghi_loi = ghi_loi                # hàm(http, mo_ta) gọi ở MỌI lượt không phải 200 (kể cả 429); không nhận khóa

    def _luu(self):
        if self.ft:
            self.ft.parent.mkdir(parents=True, exist_ok=True); self.ft.write_text(json.dumps(self.st, ensure_ascii=False), encoding="utf-8")

    def _ngay(self): return datetime.now(timezone.utc).strftime("%Y-%m-%d")   # OpenRouter đặt lại 00:00 UTC

    def goi(self, messages, json_mode=True, max_tokens=2000, so_lan_429=None):
        """Một lượt gọi. Trả dict(noi_dung, token_vao, token_ra, chi_phi_usd, giay, http). Mọi lần POST đều tính là một lượt."""
        import requests
        free = self.nha == "openrouter" and self.model.endswith(":free")
        cho = 5.0
        so_lan_429 = self.so_lan_429 if so_lan_429 is None else so_lan_429
        for lan in range(so_lan_429 + 1):
            if self.tran_luot is not None and self.luot_phien >= self.tran_luot: raise HetTran(f"đã đủ {self.tran_luot} lượt")
            if self.st["chi_phi_usd"] >= self.tran_usd: raise HetTran(f"chạm trần chi phí {self.tran_usd} USD")
            if free and self.st["free_ngay"].get(self._ngay(), 0) >= self.tran_free_ngay: raise HetTran(f"chạm trần {self.tran_free_ngay} lượt miễn phí/ngày")
            body = {"model": self.model, "messages": messages, "max_tokens": max_tokens, "temperature": 0}
            if json_mode: body["response_format"] = {"type": "json_object"}
            if self.nha == "openrouter": body["usage"] = {"include": True}
            body.update(self.extra)
            t0 = time.time()
            try:
                r = requests.post(self.url, headers={"Authorization": f"Bearer {self._khoa}", "Content-Type": "application/json"}, json=body, timeout=self.timeout)
            except requests.RequestException as e:   # mạng / hết giờ chờ: tính một lượt, trả lỗi (không có mã HTTP)
                self.luot_phien += 1; self.st["luot"] += 1; self._luu()
                if self.ghi_loi: self.ghi_loi(None, f"{type(e).__name__}")
                return dict(noi_dung=None, loi=f"mạng: {type(e).__name__}", token_vao=0, token_ra=0, chi_phi_usd=0.0, giay=time.time() - t0, http=None)
            giay = time.time() - t0
            self.luot_phien += 1; self.st["luot"] += 1
            if free: self.st["free_ngay"][self._ngay()] = self.st["free_ngay"].get(self._ngay(), 0) + 1
            self._luu()
            if r.status_code != 200 and self.ghi_loi:
                self.ghi_loi(r.status_code, f"{self.nha}/{self.model} lần {lan + 1}; " + re.sub(r"\s+", " ", r.text[:200]))
            if r.status_code == 429:
                h = r.headers
                if h.get("Retry-After"): cho = float(h["Retry-After"])
                elif h.get("X-RateLimit-Reset"):
                    try: cho = max(1.0, float(h["X-RateLimit-Reset"]) / 1000 - time.time())
                    except ValueError: pass
                cho = min(cho, 120.0)
                time.sleep(cho); cho = min(cho * 2, 120.0)
                continue
            if r.status_code != 200:
                return dict(noi_dung=None, loi=f"HTTP {r.status_code}: {r.text[:300]}", token_vao=0, token_ra=0, chi_phi_usd=0.0, giay=giay, http=r.status_code)
            try: j = r.json()
            except ValueError: j = {}
            u = j.get("usage") or {}
            tv, tr = int(u.get("prompt_tokens") or 0), int(u.get("completion_tokens") or 0)
            if "cost" in u and u["cost"] is not None: cp = float(u["cost"])
            elif self.gia_vao is not None: cp = tv * self.gia_vao / 1e6 + tr * self.gia_ra / 1e6
            else: cp = 0.0
            self.st["chi_phi_usd"] += cp; self._luu()
            nd = ((j.get("choices") or [{}])[0].get("message") or {}).get("content")
            return dict(noi_dung=nd, loi=None, token_vao=tv, token_ra=tr, chi_phi_usd=cp, giay=giay, http=200,
                        finish=(j.get("choices") or [{}])[0].get("finish_reason"), nha_cung_cap=j.get("provider"))
        return dict(noi_dung=None, loi="429 lặp lại", token_vao=0, token_ra=0, chi_phi_usd=0.0, giay=0.0, http=429)

def doc_json(s):
    """Đọc JSON từ nội dung trả về (bỏ rào ```json nếu có). Trả object hoặc None."""
    if not s: return None
    s = s.strip()
    m = re.search(r"```(?:json)?\s*(.*?)```", s, re.S)
    if m: s = m.group(1)
    try: return json.loads(s)
    except Exception:
        m = re.search(r"\{.*\}", s, re.S)
        if m:
            try: return json.loads(m.group(0))
            except Exception: return None
    return None

def doc_lo(khach, tin, tao_prompt, file_ra, co_lo=20, max_tokens=4000, goi_lai_thieu=True, nhat_ky=None):
    """tin: list (id, van_ban). tao_prompt(list (id, van_ban)) → messages; mô hình phải trả {"ket_qua": [{"id": ..., ...}, ...]}.
    Ghi mỗi kết quả một dòng JSONL vào file_ra; bỏ qua id đã có (chạy tiếp được). Tin thiếu trong câu trả lời được gom gọi lại một lần.
    Trả danh sách thống kê từng lượt."""
    file_ra = Path(file_ra); file_ra.parent.mkdir(parents=True, exist_ok=True)
    da_co = set()
    if file_ra.exists():
        for line in file_ra.read_text(encoding="utf-8").splitlines():
            try: da_co.add(str(json.loads(line)["id"]))
            except Exception: pass
    con = [(str(i), v) for i, v in tin if str(i) not in da_co]
    tk, thieu_lan2, lan2 = [], [], False
    while con:
        lo, con = con[:co_lo], con[co_lo:]
        try: kq = khach.goi(tao_prompt(lo), max_tokens=max_tokens)
        except HetTran as e:
            tk.append(dict(trang_thai=f"dừng: {e}", so_tin=len(lo))); break
        j = doc_json(kq["noi_dung"]); rows = (j or {}).get("ket_qua") if isinstance(j, dict) else None
        ids_gui = [i for i, _ in lo]
        nhan = {str(r.get("id")): r for r in rows if isinstance(r, dict)} if isinstance(rows, list) else {}
        ok = [i for i in ids_gui if i in nhan]
        with open(file_ra, "a", encoding="utf-8") as f:
            for i in ok: f.write(json.dumps({**nhan[i], "id": i, "_mo_hinh": khach.model}, ensure_ascii=False) + "\n")
        thieu = [x for x in lo if x[0] not in nhan]
        tk.append(dict(trang_thai="ok" if kq["loi"] is None else kq["loi"], so_tin=len(lo), so_dong_tra=len(nhan), khop=len(ok),
                       json_doc_duoc=j is not None, giay=round(kq["giay"], 2), token_vao=kq["token_vao"], token_ra=kq["token_ra"],
                       chi_phi_usd=kq["chi_phi_usd"], finish=kq.get("finish")))
        if nhat_ky: nhat_ky(tk[-1])
        if thieu and goi_lai_thieu: thieu_lan2 += thieu
        if not con and thieu_lan2 and not lan2:
            con, thieu_lan2, lan2 = thieu_lan2, [], True
    return tk

def doc_lo_stt(khach, tin, tao_prompt, file_ra, co_lo=25, max_tokens=8000, goi_lai_thieu=True, nhat_ky=None, json_mode=True, nghi_giay=0.0,
               dung_khi_loi=None):
    """Như doc_lo nhưng mô hình trả {"ket_qua": [{"stt": 1, ...}, ...]} với stt = thứ tự tin trong lô (1..n), để rút gọn đầu ra.
    tin: list (id, van_ban). tao_prompt(list van_ban) → messages. Ghi JSONL (id, các trường, _mo_hinh); bỏ qua id đã có.
    dung_khi_loi(thong_ke_luot) → True thì dừng (vd. thăm dò mô hình miễn phí). Trả danh sách thống kê từng lượt."""
    file_ra = Path(file_ra); file_ra.parent.mkdir(parents=True, exist_ok=True)
    da_co = set()
    if file_ra.exists():
        for line in file_ra.read_text(encoding="utf-8").splitlines():
            try: da_co.add(str(json.loads(line)["id"]))
            except Exception: pass
    con = [(str(i), v) for i, v in tin if str(i) not in da_co]
    tk, thieu_lan2, lan2 = [], [], False
    while con:
        lo, con = con[:co_lo], con[co_lo:]
        try: kq = khach.goi(tao_prompt([v for _, v in lo]), max_tokens=max_tokens, json_mode=json_mode)
        except HetTran as e:
            tk.append(dict(trang_thai=f"dừng: {e}", so_tin=len(lo))); break
        j = doc_json(kq["noi_dung"]); rows = (j or {}).get("ket_qua") if isinstance(j, dict) else (j if isinstance(j, list) else None)
        nhan = {}
        if isinstance(rows, list):
            for r in rows:
                if not isinstance(r, dict): continue
                try: k = int(r.get("stt"))
                except (TypeError, ValueError): continue
                if 1 <= k <= len(lo): nhan[k] = r
        with open(file_ra, "a", encoding="utf-8") as f:
            for k, r in sorted(nhan.items()):
                f.write(json.dumps({**{a: b for a, b in r.items() if a != "stt"}, "id": lo[k - 1][0], "_mo_hinh": khach.model}, ensure_ascii=False) + "\n")
        thieu = [lo[k - 1] for k in range(1, len(lo) + 1) if k not in nhan]
        tk.append(dict(trang_thai="ok" if kq["loi"] is None else kq["loi"][:120], http=kq.get("http"), so_tin=len(lo), khop=len(nhan),
                       json_doc_duoc=j is not None, giay=round(kq["giay"], 2), token_vao=kq["token_vao"], token_ra=kq["token_ra"],
                       chi_phi_usd=kq["chi_phi_usd"], finish=kq.get("finish"), nha_cung_cap=kq.get("nha_cung_cap")))
        if nhat_ky: nhat_ky(tk[-1])
        if dung_khi_loi and dung_khi_loi(tk[-1]): break
        if thieu and goi_lai_thieu: thieu_lan2 += thieu
        if not con and thieu_lan2 and not lan2:
            con, thieu_lan2, lan2 = thieu_lan2, [], True
        if con and nghi_giay: time.sleep(nghi_giay)
    return tk
