# PoC: kiểm độ bền đầu vào (300 tin giả mỗi thành phố, giá trị biên) và kiểm app headless (AppTest, mọi màn, 3 thành phố). decision_log điểm 401.
# Tin giả tự sinh (seed 42), không lấy từ tập khóa. Đi qua ĐÚNG đường app gọi: giao_tiep.du_doan(nhap, tp) với lõi thật.
# Đạt khi: không lỗi (exception); mỗi tin có giá/m² hữu hạn > 0 hoặc thông báo từ chối có nội dung.
import sys, time, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import giao_tiep as G
from kiem_khop import kq, say

DIEN_TICH = [0.01, 0.5, 1.0, 3.0, 15.0, 80.0, 150.0, 5000.0, 1e5, 1e7]
SO = [None, None, 0.0, 0.1, 2.0, 4.5, 99.0, 1000.0, 1e9]
CHU_LA = ["", " ", "\n\n\t", "🏠🏠🔥 nhà đẹp ✅✅", "\x00\x01\x02 ký tự điều khiển", "‮đảo chiều‬ ​​ không độ rộng", "<script>alert(1)</script> & <b>đậm</b>",
          "1234567890 " * 50, "ÀÁẢÃẠ àáảãạ ĐđƯưƠơ " * 20, "Bán nhà mặt tiền 5m, 3 tầng, 4 phòng ngủ, sổ hồng riêng, hẻm ô tô, giá 12 tỷ, 80m2.",
          "nhà " * 6000, "chung cư cho thuê căn hộ", "tiếng Anh only: house for sale near the beach, 3 bedrooms"]

def tao(tp, n=300):
    rng = np.random.default_rng(42); ds = G.doc_danh_sach(tp).reset_index(drop=True); out = []
    for i in range(n):
        r = ds.iloc[int(rng.integers(len(ds)))]; kieu = rng.random()
        quan, phuong, pk, duong = r.quan, r.phuong, r.phuong_khoa, r.ten
        if kieu < 0.15: duong = "Đường Không Tồn Tại " + str(i)                                    # đường không có
        elif kieu < 0.22: phuong, pk = "Phường Không Có " + str(i), "Phường Không Có " + str(i)      # phường không có
        elif kieu < 0.25: duong = G.DUONG_KHAC
        elif kieu < 0.28: duong = ""                                                                # tên đường rỗng
        ch = lambda L: L[int(rng.integers(len(L)))]
        out.append(dict(quan=quan, phuong=phuong, phuong_khoa=pk, duong=duong, loai=ch(G.LOAI), dien_tich=ch(DIEN_TICH), mat_tien=ch(SO), do_rong_duong=ch(SO),
                        so_tang=ch(SO), phong_ngu=ch(SO), phong_tam=ch(SO), huong=ch([None] + G.HUONG), thang=ch(G.THANG), tieu_de=ch(CHU_LA), mo_ta=ch(CHU_LA)))
    return out

def chay(tp, ds_nhap):
    o = []
    for nhap in ds_nhap:
        try:
            r = G.du_doan(nhap, tp)
            if r.get("tu_choi"):
                ok = any(m == "tu_choi" and len(t) > 10 for m, t in r["canh_bao"]); o.append(dict(kieu="từ chối", dat=bool(ok), loi=""))
            else:
                ok = np.isfinite(r["gia_m2"]) and r["gia_m2"] > 0; o.append(dict(kieu="có giá", dat=bool(ok), loi="" if ok else f"giá/m² {r['gia_m2']}"))
        except Exception as e:
            o.append(dict(kieu="LỖI", dat=False, loi=f"{type(e).__name__}: {str(e)[:200]}"))
            say(f"    {tp} độ bền: LỖI {type(e).__name__}: {str(e)[:200]}\n{traceback.format_exc()[-1500:]}")
    return o

def tong(tp, o):
    d = pd.DataFrame(o); n_loi = int((d.kieu == "LỖI").sum())
    return [kq(f"{tp} độ bền", "300 tin giá trị biên: không sập, có giá hoặc từ chối rõ ràng", len(d), float((~d.dat).sum()), "0 tin hỏng", bool(d.dat.all()),
               f"có giá {int((d.kieu == 'có giá').sum())}, từ chối {int((d.kieu == 'từ chối').sum())}, lỗi {n_loi}")]

def chay_app():
    """AppTest headless: mỗi màn, mỗi thành phố; màn (a) bấm Định giá với lựa chọn đầu tiên và một mô tả mẫu."""
    from streamlit.testing.v1 import AppTest
    R = []; f = str(Path(__file__).resolve().parent / "app.py")
    def mo():
        at = AppTest.from_file(f, default_timeout=600); at.run(); return at
    def loi_app(at):
        """Ngoại lệ chưa bắt + câu lỗi app đã bắt (G.LOI_APP, điểm 410): app bắt lỗi để người dùng không thấy traceback, phép kiểm vẫn coi là KHÔNG ĐẠT."""
        return [str(e.value)[:200] for e in at.exception] + [str(e.value)[:200] for e in at.error if G.LOI_APP in str(e.value)]
    for tp in G.TEN_TP:
        t0 = time.time(); at = mo()
        try:
            at.radio(key="tp_a").set_value(tp).run()
            at.text_area[0].set_value(CHU_LA[9]); [b for b in at.button if "Định giá" in b.label][0].click().run()
            loi = loi_app(at); co = any("Giá rao ước tính/m²" in m.label for m in at.metric) or any(x.value for x in at.error)
            R.append(kq(f"app {tp}", "màn Định giá một tin (bấm Định giá)", 1, float(len(loi)), "0 lỗi", not loi and co, "; ".join(loi) or f"{time.time() - t0:.0f} giây"))
        except Exception as e:
            R.append(kq(f"app {tp}", "màn Định giá một tin (bấm Định giá)", 1, 1.0, "0 lỗi", False, f"{type(e).__name__}: {str(e)[:200]}"))
        try:
            at = mo(); at.sidebar.radio[0].set_value("Độ tin cậy theo phường").run(); at.radio(key="tp_c").set_value(tp).run()
            loi = loi_app(at)
            R.append(kq(f"app {tp}", "màn Độ tin cậy theo phường", 1, float(len(loi)), "0 lỗi", not loi, "; ".join(loi)))
        except Exception as e:
            R.append(kq(f"app {tp}", "màn Độ tin cậy theo phường", 1, 1.0, "0 lỗi", False, f"{type(e).__name__}: {str(e)[:200]}"))
    for ten in ["Tra tin tập kiểm tra cuối", "Giới hạn"]:
        try:
            at = mo(); at.sidebar.radio[0].set_value(ten).run()
            if ten.startswith("Tra"): [b for b in at.button if "ngẫu nhiên" in b.label][0].click().run()
            loi = loi_app(at)
            R.append(kq("app", f"màn {ten}", 1, float(len(loi)), "0 lỗi", not loi, "; ".join(loi)))
        except Exception as e:
            R.append(kq("app", f"màn {ten}", 1, 1.0, "0 lỗi", False, f"{type(e).__name__}: {str(e)[:200]}"))
    return R
