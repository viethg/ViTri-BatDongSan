"""Prompt hệ thống + cách dựng văn bản gửi LLM cho đặc điểm căn hộ (w5 Bước 1b). Import không có tác dụng phụ.
Định nghĩa theo docs/w5/NHAN_DAC_DIEM.md (bảng nhãn + 15 quy ước bổ sung), rút gọn. Không chứa ví dụ lấy từ 150 tin chấm.
Prompt hệ thống KHÔNG đổi giữa các lượt (để DeepSeek dùng cache tiền tố).
"""
import re, sys
sys.path.insert(0, "src/w5")
import llm_khach as K

COT_LLM = ["tang_so", "tang_nhom", "view", "can_goc", "nguoi_dang", "noi_that", "so_hong", "loai_hinh", "tinh_trang", "uu_dai",
           "chiet_khau_pct", "nhieu_can"]
COT_CAN_LLM = ["tang_so", "tang_nhom", "view", "can_goc", "noi_that", "so_hong"]
MAC_DINH_LLM = {"tang_so": None, "tang_nhom": "khong_ro", "view": "khong_ro", "can_goc": "khong_ro", "nguoi_dang": "khong_ro",
                "noi_that": "khong_ro", "so_hong": "khong_ro", "loai_hinh": "thuong_mai", "tinh_trang": "khong_ro", "uu_dai": "khong",
                "chiet_khau_pct": None, "nhieu_can": "khong"}

HE_THONG = """Bạn đọc tin rao bán căn hộ chung cư ở Việt Nam (tiêu đề + mô tả) và trích đặc điểm. Chỉ ghi điều tin NÓI RÕ; không đoán, không suy từ giá. Không chắc → giá trị mặc định.

CÁC TRƯỜNG (giá trị cho phép; mặc định in đậm bằng dấu *):
- nhieu_can: co | *khong*. co nếu tin bán NHIỀU căn (danh sách nhiều căn, giỏ hàng/quỹ căn liệt kê nhiều căn, tin tổng hợp). Khi nhieu_can=co thì mọi trường của căn (tang_so, tang_nhom, view, can_goc, noi_that, so_hong) để mặc định.
- tang_so: số nguyên | *null*. Tầng của CĂN ĐANG BÁN: "tầng 12", "tầng 12A" → 12; mã căn "A-1205"/"1205" (2 chữ số cuối là số căn, phần trước là tầng) → 12; "lầu N" → N. KHÔNG lấy số tầng của tòa ("tòa 30 tầng"), tầng hầm, tầng tiện ích/thương mại, tiến độ xây, số phòng ở dòng liên hệ, mã căn bị che số. Tầng ghi dạng khoảng ("16–20") → null.
- tang_nhom: thap | trung | cao | *khong_ro*. Chỉ theo CHỮ của tin ("tầng thấp", "tầng trung", "tầng cao"). "Tầng đẹp" → khong_ro. Có số tầng mà không có chữ → khong_ro.
- view: mat_nuoc | cong_vien | thanh_pho | noi_khu | *khong_ro*. View cụ thể của căn: sông/hồ/biển → mat_nuoc; công viên NGOÀI dự án → cong_vien; "view thành phố", "view Landmark", "toàn cảnh thành phố" → thanh_pho; view nội khu, bể bơi/hồ bơi nội khu, công viên nội khu → noi_khu. "View đẹp", "view thoáng" không có đối tượng → khong_ro. Nhiều loại → loại nêu trước.
- can_goc: co | *khong_ro*. "Căn góc", "hai mặt thoáng", "3 mặt thoáng" → co.
- noi_that: tho | co_ban | day_du | cao_cap | *khong_ro*. "Bàn giao thô", "không nội thất" → tho; "nội thất cơ bản", "nội thất liền tường" (kể cả "full nội thất liền tường"), nội thất/thiết bị theo tiêu chuẩn bàn giao của chủ đầu tư ("bàn giao thiết bị cao cấp", "bàn giao hoàn thiện") → co_ban; "full nội thất", "đầy đủ nội thất" → day_du; cao_cap chỉ khi căn đã được làm thêm nội thất cao cấp/nhập khẩu ngoài phần bàn giao.
- so_hong: co_so | hdmb | cho_so | *khong_ro*. co_so khi sổ ĐÃ có ("đã có sổ", "sổ sẵn", "sổ hồng chính chủ"); ở căn đã bàn giao/đã có người ở thì "sổ hồng lâu dài", "pháp lý: sổ hồng" → co_so. Ở dự án đang xây/chưa bàn giao, "sở hữu lâu dài", "sổ hồng lâu dài" chỉ là hình thức sở hữu → khong_ro (hoặc hdmb nếu nhắc hợp đồng mua bán). "Hợp đồng mua bán", "HĐMB" mà chưa nói có sổ → hdmb. "Chờ sổ", "sắp ra sổ" → cho_so.
- nguoi_dang: chu_dau_tu | ban_lai | *khong_ro*. chu_dau_tu: chủ đầu tư hoặc đại lý phân phối (mở bán, giỏ hàng, booking, quỹ căn, chính sách bán hàng, chiết khấu/ân hạn của chủ đầu tư, phòng kinh doanh, "giá gốc chủ đầu tư"). ban_lai cần câu như "chính chủ", "chủ bán", "tôi bán", "bán lại", "chuyển nhượng", "sang nhượng", "nhà mình", "gia đình cần bán", "đã thanh toán x%", "nhượng lại suất", "chuyển đổi đầu tư". Chỉ có "cần bán", "bán nhanh", "bán gấp" → khong_ro. Câu nói rõ người bán thắng chữ "giỏ hàng/quỹ căn" → ban_lai; nội dung là chính sách bán hàng của chủ đầu tư thắng tiêu đề kiểu "bán gấp" → chu_dau_tu; hai phía ngang nhau → khong_ro.
- uu_dai: co | *khong*. co khi BÊN BÁN (chủ đầu tư, đại lý, chủ nhà) đưa ra chiết khấu, hỗ trợ lãi suất, ân hạn nợ gốc, thanh toán giãn, quà tặng (chỗ đậu xe, gói nội thất, phí quản lý). "Ngân hàng hỗ trợ vay, lãi suất ưu đãi x%", "bớt lộc", "có thương lượng" → khong.
- chiet_khau_pct: số | *null*. % chiết khấu nêu rõ ("lên tới 15%" → 15). Nhiều mức → mức cao nhất.
- loai_hinh: *thuong_mai* | noxh | tai_dinh_cu | tap_the | mini | condotel_50nam. "Nhà ở xã hội", "NOXH" → noxh; "tái định cư" → tai_dinh_cu; "tập thể", "KTT" → tap_the; "chung cư mini", "CCMN" → mini; "condotel", "officetel", "sở hữu 50 năm", "căn hộ thương mại dịch vụ", "HĐMB 50 năm" → condotel_50nam. Được lấy từ đoạn giới thiệu dự án.
- tinh_trang: dang_xay | da_ban_giao | *khong_ro*. "Đang xây", "dự kiến bàn giao quý …" → dang_xay; "đã bàn giao", "đang ở", "đã có người ở", "đang cho thuê", "dọn vào ở ngay", "gần như chưa ở", "giao nhà ngay" → da_ban_giao. Được lấy từ đoạn giới thiệu dự án.

QUY TẮC CHUNG: trường của căn (tầng, view, căn góc, nội thất, sổ) chỉ lấy từ câu nói về CHÍNH CĂN ĐANG BÁN; câu trong đoạn giới thiệu dự án hoặc nói về căn khác → mặc định. "Tầng penthouse" của căn thường vẫn ghi tang_so nếu có số.

ĐẦU RA: DUY NHẤT một JSON {"ket_qua": [...]}, mỗi tin một phần tử trên MỘT dòng, theo đúng thứ tự, khóa "stt" là số thứ tự tin đã cho. CHỈ ghi các trường KHÁC mặc định (trường bỏ qua = mặc định). Ví dụ dạng: {"ket_qua": [
{"stt": 1, "tang_so": 12, "view": "mat_nuoc", "nguoi_dang": "ban_lai"},
{"stt": 2},
{"stt": 3, "nhieu_can": "co", "uu_dai": "co", "chiet_khau_pct": 10}
]}"""

def tao_prompt(ds_van_ban):
    return [{"role": "system", "content": HE_THONG},
            {"role": "user", "content": "\n\n".join(f"### Tin {k}\n{v}" for k, v in enumerate(ds_van_ban, 1))}]

TU_KHOA = [r"tầng", r"lầu", r"mã\s*căn", r"căn\s*(?:số\s*)?[a-z]{0,2}\s*[-.]?\s*\d", r"căn\s*góc", r"mặt\s*thoáng", r"view", r"nhìn", r"sông", r"hồ", r"biển",
           r"công\s*viên", r"nội\s*khu", r"landmark", r"thành\s*phố",
           r"chính\s*chủ", r"chủ\s*nhà", r"bán\s*lại", r"nhượng", r"nhà\s*mình", r"gia\s*đình", r"\btôi\b", r"\bmình\b", r"cắt\s*lỗ", r"đã\s*thanh\s*toán", r"đầu\s*tư",
           r"mở\s*bán", r"\bcđt\b", r"giỏ\s*hàng", r"booking", r"quỹ", r"kinh\s*doanh", r"\bpkd\b", r"đại\s*lý", r"\bf1\b", r"chính\s*sách", r"ra\s*mắt", r"đặt\s*chỗ", r"ngoại\s*giao",
           r"nội\s*thất", r"\bfull\b", r"\bđồ\b", r"bàn\s*giao", r"\bthô\b", r"liền\s*tường", r"thiết\s*bị", r"hoàn\s*thiện",
           r"sổ", r"hđmb", r"hợp\s*đồng", r"pháp\s*lý", r"sở\s*hữu", r"lâu\s*dài", r"50\s*năm",
           r"xã\s*hội", r"noxh", r"tái\s*định\s*cư", r"tập\s*thể", r"\bktt\b", r"mini", r"ccmn", r"condotel", r"officetel", r"dịch\s*vụ", r"khách\s*sạn",
           r"xây", r"thi\s*công", r"cất\s*nóc", r"tiến\s*độ", r"ở\s*ngay", r"đang\s*ở", r"đã\s*ở", r"chưa\s*ở", r"cho\s*thuê", r"cư\s*dân", r"dọn\s*vào",
           r"chiết\s*khấu", r"\bck\b", r"ưu\s*đãi", r"hỗ\s*trợ", r"lãi", r"ân\s*hạn", r"tặng", r"quà", r"miễn\s*phí", r"thanh\s*toán", r"giãn",
           r"danh\s*sách", r"\blist\b", r"nhiều\s*căn", r"các\s*căn", r"tổng\s*hợp"]
TOI_DA = 2000

def van_ban_gui(tieu_de, mo_ta, cach, tu_khoa=TU_KHOA):
    """cach='full': tiêu đề + mô tả, cắt ở 2.000 ký tự. cach='cau': tiêu đề + các câu của mô tả chứa ít nhất một từ khóa, cắt ở 2.000.
    Đã che SĐT/email. Trả chuỗi rỗng nếu không có gì để gửi."""
    td = K.che(tieu_de if isinstance(tieu_de, str) else "").strip()
    mt = K.che(mo_ta if isinstance(mo_ta, str) else "")
    if cach == "full": s = (td + ". " + mt).strip()
    else: s = (td + ". " + K.cau_chua_tu_khoa(mt, tu_khoa, toi_da=TOI_DA, ke=0)).strip()
    return s[:TOI_DA].strip(" .")

def chuan_hoa_ket_qua(r):
    """Một dòng JSONL của LLM → dict đủ 12 cột (thiếu = mặc định; giá trị lạ = mặc định, đếm riêng). Tin nhiều căn → cột của căn về mặc định."""
    HOP_LE = {"tang_nhom": {"thap", "trung", "cao", "khong_ro"}, "view": {"mat_nuoc", "cong_vien", "thanh_pho", "noi_khu", "khong_ro"},
              "can_goc": {"co", "khong_ro"}, "nguoi_dang": {"chu_dau_tu", "ban_lai", "khong_ro"}, "noi_that": {"tho", "co_ban", "day_du", "cao_cap", "khong_ro"},
              "so_hong": {"co_so", "hdmb", "cho_so", "khong_ro"}, "loai_hinh": {"thuong_mai", "noxh", "tai_dinh_cu", "tap_the", "mini", "condotel_50nam"},
              "tinh_trang": {"dang_xay", "da_ban_giao", "khong_ro"}, "uu_dai": {"co", "khong"}, "nhieu_can": {"co", "khong"}}
    o, la = {}, 0
    for c in COT_LLM:
        v = r.get(c, None)
        if c in ("tang_so", "chiet_khau_pct"):
            try:
                x = float(str(v).replace("%", "").replace(",", ".")) if v not in (None, "", "null") else None
            except ValueError:
                x, la = None, la + 1
            if c == "tang_so" and x is not None and not (0 <= x <= 80): x, la = None, la + 1
            o[c] = x
        else:
            s = str(v).strip().lower() if v not in (None, "") else MAC_DINH_LLM[c]
            if s not in HOP_LE[c]: s, la = MAC_DINH_LLM[c], la + 1
            o[c] = s
    if o["nhieu_can"] == "co":
        for c in COT_CAN_LLM: o[c] = MAC_DINH_LLM[c]
    o["_gia_tri_la"] = la
    return o
