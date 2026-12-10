"""PoC định giá nhà đất Đà Nẵng, TP. HCM, Hà Nội: giao diện Streamlit (docs/app/SPEC_POC.md mục 4). Mọi lời gọi lõi đi qua giao_tiep.du_doan.
Chữ trên giao diện theo decision_log điểm 410: không tên nội bộ, số kiểu Việt Nam (G.so), lỗi bắt ở cuối file (câu G.cau_loi, traceback in ra cửa sổ lệnh).
Chạy từ thư mục gốc:
  C:\\Users\\ADMIN\\miniconda3\\python.exe -m streamlit run poc/app.py --server.address localhost --server.headless true --browser.gatherUsageStats false
"""
import sys, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import streamlit as st
import altair as alt
import giao_tiep as G

st.set_page_config(page_title="Định giá nhà đất Đà Nẵng, TP. HCM, Hà Nội (PoC)", layout="wide")
DO, XANH, XAM = "#e34948", "#2a78d6", "#898781"          # cực đỏ/xanh của bảng màu phân kỳ; xám cho ô ít dữ liệu
TUAN_TU = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]
so = G.so

def bang_gia():
    if G.NGUON == "gia":
        st.warning("**ĐANG DÙNG DỮ LIỆU GIẢ.** Tên quận, phường, đường và mọi con số trên trang là tự tạo, chỉ để thử giao diện; "
                   "không phải dự đoán của mô hình.", icon="⚠️")

def pct(phi):
    v = 100 * (np.exp(phi) - 1); return f"≈ {'+' if v >= 0 else '−'}{so(abs(v), 0)}%"

def co_dau(x, k=3):
    return f"{'+' if x >= 0 else '−'}{so(abs(x), k, gon=False)}"

def bieu_do_dong_gop(shap, k=5, sap_xep=True, chu_thich=None):
    """Thanh ngang: đóng góp SHAP theo nhóm (thang log của giá/m²); đỏ = đẩy giá lên, xanh = kéo giá xuống; nhãn % xấp xỉ.
    sap_xep=False: giữ đúng thứ tự truyền vào (khối so với khu vực: 5 nhóm lớn nhất rồi 'Các yếu tố khác')."""
    s = pd.Series(shap); s = (s.reindex(s.abs().sort_values(ascending=False).index) if sap_xep else s).head(k)
    d = pd.DataFrame({"nhom": s.index, "phi": s.values, "chieu": np.where(s.values >= 0, "Đẩy giá lên", "Kéo giá xuống"), "nhan": [pct(v) for v in s.values]})
    m = float(np.abs(d.phi).max()) or 1e-6; pad = 0.45 * m                    # chừa chỗ cho nhãn % ở hai đầu, để nhãn không đè tên nhóm (01/12)
    dom = [min(0.0, float(d.phi.min())) - pad, max(0.0, float(d.phi.max())) + pad]
    base = alt.Chart(d).encode(y=alt.Y("nhom:N", sort=list(d.nhom), title=None, axis=alt.Axis(labelLimit=320)))
    bar = base.mark_bar(cornerRadiusEnd=4, height=18).encode(
        x=alt.X("phi:Q", title="Mức ảnh hưởng", scale=alt.Scale(domain=dom), axis=alt.Axis(grid=False, labels=False, ticks=False)),
        color=alt.Color("chieu:N", scale=alt.Scale(domain=["Đẩy giá lên", "Kéo giá xuống"], range=[DO, XANH]), legend=alt.Legend(title=None, orient="top")),
        tooltip=[alt.Tooltip("nhom:N", title="Nhóm"), alt.Tooltip("nhan:N", title="Tác động xấp xỉ")])
    t_len = base.transform_filter("datum.phi >= 0").mark_text(align="left", dx=4).encode(x="phi:Q", text="nhan:N")
    t_xuong = base.transform_filter("datum.phi < 0").mark_text(align="right", dx=-4).encode(x="phi:Q", text="nhan:N")
    st.altair_chart((bar + t_len + t_xuong).properties(height=40 * len(d) + 40), width="stretch")
    st.caption(chu_thich or "Thanh dài hơn = ảnh hưởng lớn hơn. Phần trăm là mức đẩy lên/kéo xuống xấp xỉ của riêng từng nhóm, không cộng dồn được.")


def thanh_khu_vuc(sv):
    """Thanh khoảng giá phổ biến của khu vực (10%–90% giá rao), vạch trung vị, điểm giá đoán và giá rao (nếu nhập)."""
    diem = [("Ước tính", sv["gia_doan"], "#1f1f1f")] + ([("Giá rao của tin", sv["gia_rao"], "#e8833a")] if sv["gia_rao"] else [])
    lo = min([sv["p10"]] + [v for _, v, _ in diem]); hi = max([sv["p90"]] + [v for _, v, _ in diem])
    pad = 0.08 * (hi - lo); dom = [max(0.0, lo - pad), hi + pad]
    # bố cục (sửa 01/12 sau khi chụp màn thật): nhãn giá đoán / giá rao ở trên thanh, so le hai tầng; nhãn khoảng (10%, trung vị, 90%) ở dưới thanh
    truc = alt.Axis(labelExpr="replace(format(datum.value, ',.0f'), ',', '.')", grid=False, tickCount=8)
    x = alt.X("v:Q", scale=alt.Scale(domain=dom), title="Giá/m² (triệu đồng)", axis=truc)
    Y = lambda: alt.Y("y:Q", axis=None, scale=alt.Scale(domain=[-1.25, 1.6]))
    dai = alt.Chart(pd.DataFrame({"v": [sv["p10"]], "b": [sv["p90"]], "y": [0]})).mark_bar(height=12, cornerRadius=6, color="#9ec5f4").encode(x=x, x2="b:Q", y=Y())
    mid = alt.Chart(pd.DataFrame({"v": [sv["p50"]], "y": [-0.28], "y2": [0.28]})).mark_rule(strokeWidth=3, color=XANH).encode(x=x, y=Y(), y2="y2:Q")
    nhan_kv = alt.Chart(pd.DataFrame({"v": [sv["p10"], sv["p50"], sv["p90"]], "y": [-0.7] * 3,
                                      "t": [so(sv["p10"], 1, gon=False), f"trung vị {so(sv['p50'], 1, gon=False)}", so(sv["p90"], 1, gon=False)]})).mark_text(
        color="#4a4a48", fontSize=12).encode(x=x, y=Y(), text="t:N")
    dd = pd.DataFrame({"v": [v for _, v, _ in diem], "y": [0] * len(diem), "mau": [m for _, _, m in diem], "t": [f"{t}: {so(v, 1, gon=False)}" for t, v, _ in diem],
                       "yt": [0.6, 1.35][:len(diem)]})
    cham = alt.Chart(dd).mark_point(filled=True, size=170, opacity=1, shape="diamond").encode(
        x=x, y=Y(), color=alt.Color("mau:N", scale=None), tooltip=[alt.Tooltip("t:N", title="")])
    que = alt.Chart(dd.assign(y2=dd.yt - 0.15)).mark_rule(strokeDash=[2, 2]).encode(x=x, y=Y(), y2="y2:Q", color=alt.Color("mau:N", scale=None))
    chu = alt.Chart(dd.assign(y=dd.yt)).mark_text(fontSize=12, fontWeight="bold").encode(x=x, y=Y(), text="t:N", color=alt.Color("mau:N", scale=None))
    st.altair_chart((dai + mid + nhan_kv + que + cham + chu).properties(height=200), width="stretch")


def khoi_khu_vuc(sv):
    """Khối 'So với khu vực' (decision_log điểm 423): khoảng giá phổ biến, vì sao khác mức điển hình, lịch sử giá."""
    st.subheader("So với khu vực")
    if sv is None:
        st.info("Chưa có dữ liệu khu vực cho phần này."); return
    if sv["cap"] is None:
        st.info("Chưa đủ tin ở khu vực này (kể cả khi gộp theo quận/huyện) để so sánh."); return
    ty = lambda v: f"{co_dau(100 * v, 1)}%"
    st.write(f"Khoảng giá rao phổ biến của **{sv['ten_kv']}**: **{so(sv['p10'], 1, gon=False)} – {so(sv['p90'], 1, gon=False)} triệu/m²** "
             f"(trung vị {so(sv['p50'], 1, gon=False)}; 8/10 tin rao nằm trong khoảng này; {so(sv['n_cv'], 0)} tin mô hình đã học).")
    thanh_khu_vuc(sv)
    cau = f"Giá rao ước tính {so(sv['gia_doan'], 1, gon=False)} triệu/m² **{sv['vi_tri_doan']}** khoảng giá rao phổ biến."
    if sv["gia_rao"]:
        cau += f" Giá rao của tin {so(sv['gia_rao'], 1, gon=False)} triệu/m² **{sv['vi_tri_rao']}** khoảng này."
    st.write(cau)
    st.markdown("**Vì sao giá ước tính khác mức thường gặp của khu vực**")
    st.write(f"Mức giá rao ước tính điển hình cho {sv['ten_kv']}: **{so(sv['muc_dien_hinh'], 1, gon=False)} triệu/m²** "
             f"(trung bình giá ước tính của {so(sv['n_khoa'], 0)} tin cùng khu vực mà mô hình chưa học). "
             f"Giá ước tính của tin này {'cao hơn' if sv['chenh_doan'] >= 0 else 'thấp hơn'} mức đó **{ty(sv['chenh_doan'])}**, do:")
    bieu_do_dong_gop(sv["dong_gop"], k=len(sv["dong_gop"]), sap_xep=False,
                     chu_thich="Mỗi thanh: nhóm đặc điểm làm giá ước tính của tin này khác tin điển hình của khu vực bao nhiêu. Phần trăm của các thanh nhân với nhau "
                               "(không cộng thẳng) ra đúng mức chênh ở trên. Nhóm vị trí thường nhỏ vì cùng khu vực. Đây là điều mô hình dựa vào, "
                               "không phải quan hệ nhân quả.")
    if sv["gia_rao"]:
        st.write(f"Giá rao của tin {'cao hơn' if sv['chenh_rao_doan'] >= 0 else 'thấp hơn'} mức giá rao ước tính cho tin có cùng đặc điểm "
                 f"**{ty(sv['chenh_rao_doan'])}** (so với mức điển hình của khu vực: {ty(sv['chenh_rao_kv'])}), tức là "
                 f"{'cao hơn' if sv['chenh_rao_doan'] >= 0 else 'thấp hơn'} mức người bán khác thường rao cho căn tương tự. "
                 "Điều này không có nghĩa tin rao đắt hay rẻ so với giá trị thật: mô hình chỉ học giá rao, không có giá giao dịch; "
                 "phần chênh có thể do đặc điểm mô hình không thấy (nội thất, vị trí trong khu, pháp lý chi tiết…).")
    if sv["lich_su"] is not None:
        ls = sv["lich_su"].assign(t=[so(v, 1, gon=False) for v in sv["lich_su"].trung_vi], n_t=[so(v, 0) for v in sv["lich_su"].n])
        base = alt.Chart(ls).encode(x=alt.X("thang:O", sort=list(ls.thang), title=None, axis=alt.Axis(labelAngle=0)),   # trục thứ tự: mỗi tháng một nhãn (01/12)
                                    y=alt.Y("trung_vi:Q", title="Triệu đồng/m²", scale=alt.Scale(zero=False),
                                            axis=alt.Axis(labelExpr="replace(format(datum.value, ',.0f'), ',', '.')")))
        st.markdown(f"**Lịch sử giá: trung vị giá rao theo tháng, {sv['ten_kv_lich_su']}**")
        st.altair_chart((base.mark_line(color="#e8833a", strokeWidth=2) + base.mark_point(filled=True, color="#e8833a", size=50).encode(
            tooltip=[alt.Tooltip("thang:N", title="Tháng"), alt.Tooltip("t:N", title="Trung vị (triệu/m²)"), alt.Tooltip("n_t:N", title="Số tin")]))
            .properties(height=220), width="stretch")
        st.caption(f"Chỉ vẽ tháng có từ {G.N_MIN_THANG} tin trở lên (rê chuột vào điểm để xem số tin); tháng ít tin thì trung vị dao động mạnh, "
                   "không nên đọc thành xu hướng. Dữ liệu tin đăng 06/2025–03/2026. Giá rao, không phải giá giao dịch.")
    else:
        st.caption("Chưa đủ tin theo tháng ở khu vực này để vẽ lịch sử giá.")


def chon_tp(khoa):
    return st.radio("Thành phố", list(G.TEN_TP) if G.NGUON == "that" else ["dn"], format_func=lambda t: G.TEN_TP[t], horizontal=True, key=khoa)


# ======================================================================= trang (a)
def trang_nhap():
    st.header("Định giá một tin")
    tp = chon_tp("tp_a")
    ds = G.doc_danh_sach(tp)
    c1, c2, c3 = st.columns(3)
    quan = c1.selectbox("Quận/huyện", sorted(ds.quan.unique()))
    phuong = c2.selectbox("Phường/xã", sorted(ds[ds.quan == quan].phuong.unique()))
    dd = ds[(ds.quan == quan) & (ds.phuong == phuong)].sort_values("ten")
    phuong_khoa = dd.phuong_khoa.iloc[0]
    nhan = {r.ten: r.ten + (" (chỉ biết phường)" if r.muc_vi_tri == "phuong" else "") + (" (chưa có tin học)" if r.n_unit_train == 0 else "") for r in dd.itertuples()}
    duong = c3.selectbox("Đường", list(nhan) + [G.DUONG_KHAC], format_func=lambda x: nhan.get(x, x))
    with st.form("nhap"):
        c1, c2, c3, c4 = st.columns(4)
        loai = c1.selectbox("Loại hình", G.LOAI)
        dien_tich = c2.number_input("Diện tích (m²)", min_value=1.0, value=100.0, step=5.0)
        mat_tien = c3.number_input("Mặt tiền (m), không bắt buộc", min_value=0.0, value=None, step=0.5)
        so_tang = c4.number_input("Số tầng, không bắt buộc", min_value=0.0, value=None, step=1.0)
        thang = st.select_slider("Tháng đăng", options=G.THANG, value=G.THANG[-1])
        with st.expander("Thông tin thêm (không bắt buộc; để trống thì mô hình đọc từ mô tả, như dữ liệu học)"):
            e1, e2, e3, e4 = st.columns(4)
            road = e1.number_input("Độ rộng đường trước nhà (m)", min_value=0.0, value=None, step=0.5)
            pn = e2.number_input("Số phòng ngủ", min_value=0.0, value=None, step=1.0)
            pt = e3.number_input("Số phòng tắm", min_value=0.0, value=None, step=1.0)
            huong = e4.selectbox("Hướng nhà", ["(không rõ)"] + G.HUONG)
        tieu_de = st.text_input("Tiêu đề tin (không bắt buộc)")
        mo_ta = st.text_area("Mô tả", height=150, placeholder="Dán mô tả tin đăng…")
        gia_rao_ty = st.number_input("Giá rao của tin (tỷ đồng), không bắt buộc: để so với các tin rao khác, mô hình không dùng", min_value=0.0, value=None, step=0.1)
        ok = st.form_submit_button("Định giá", type="primary")
    if not ok:
        return
    nhap = dict(quan=quan, phuong=phuong, phuong_khoa=phuong_khoa, duong=duong, loai=loai, dien_tich=dien_tich, mat_tien=mat_tien, do_rong_duong=road, so_tang=so_tang,
                phong_ngu=pn, phong_tam=pt, huong=None if huong == "(không rõ)" else huong, thang=thang, tieu_de=tieu_de, mo_ta=mo_ta)
    cho = "Đang tính… Lần đầu mất khoảng 20–30 giây để nạp mô hình đọc mô tả." if G.lan_dau_cham(tp) else "Đang tính…"
    with st.spinner(cho):
        kq = G.du_doan(nhap, tp)
    for muc, txt in kq["canh_bao"]:
        {"tu_choi": st.error, "vang": st.warning, "thong_tin": st.info}[muc](txt)
    if kq.get("tu_choi"):
        return
    m1, m2, m3 = st.columns(3)
    m1.metric("Giá rao ước tính/m²", f"{so(kq['gia_m2'], 1, gon=False)} triệu đồng/m²")
    m2.metric("Tổng giá rao ước tính", f"{so(kq['tong_ty'], 2, gon=False)} tỷ đồng")
    if kq["khoang_90"] is None:
        m3.metric("Khoảng 90%", "chưa có")
    else:
        lo, hi = kq["khoang_90"]; m3.metric("Khoảng 90% (giá/m²)", f"{so(lo, 1, gon=False)} – {so(hi, 1, gon=False)} triệu")
    if kq["khoang_90"] is not None: st.caption(f"Tổng giá trong khoảng 90%: {so(lo * dien_tich / 1000, 2, gon=False)} – {so(hi * dien_tich / 1000, 2, gon=False)} tỷ đồng. "
                                              "Mô hình chỉ học từ giá rao (không có giá giao dịch), nên đây là mức giá rao thường gặp của tin có đặc điểm như vậy, "
                                              "không phải giá giao dịch hay giá trị thật. " + G.mo_ta_khoang(tp))
    gia_rao_m2 = float(gia_rao_ty) * 1000 / float(dien_tich) if gia_rao_ty else None          # chỉ dùng cho khối so với khu vực, không vào lõi
    khoi_khu_vuc(G.so_voi_khu_vuc(nhap, kq, tp, gia_rao_m2=gia_rao_m2))
    c1, c2 = st.columns([3, 2])
    with c1:
        st.subheader("Lý do chính (so với mặt bằng cả thành phố)")
        bieu_do_dong_gop(kq["shap"])
    with c2:
        st.subheader("Cụm từ trong mô tả ảnh hưởng nhiều nhất")
        if kq["cum_tu_len"] or kq["cum_tu_xuong"]:
            a, b = st.columns(2)
            a.markdown("**Làm giá ước tính tăng**"); a.dataframe(pd.DataFrame([(c, co_dau(v)) for c, v in kq["cum_tu_len"]], columns=["Cụm từ", "Mức ảnh hưởng"]), hide_index=True)
            b.markdown("**Làm giá ước tính giảm**"); b.dataframe(pd.DataFrame([(c, co_dau(v)) for c, v in kq["cum_tu_xuong"]], columns=["Cụm từ", "Mức ảnh hưởng"]), hide_index=True)
            st.caption("Các cụm từ trong mô tả làm giá ước tính tăng/giảm nhiều nhất. Mọi con số trong mô tả được che (hiện là <số>, đơn vị là <đv>) trước khi mô hình đọc, "
                       "nên mô hình không lấy giá hay diện tích từ mô tả.")
        else:
            st.write("Mô tả không có cụm từ nào mô hình đã học.")
        st.subheader("Độ tin cậy của phường")
        tpp = G.doc_theo_phuong(tp); r = tpp[tpp.khoa == G.khoa_phuong(tp, quan, phuong_khoa)]
        if r.empty or int(r.n.iloc[0]) < 30:
            st.write(f"**Ít dữ liệu:** chưa đủ tin kiểm tra ở phường này ({so(0 if r.empty else int(r.n.iloc[0]), 0)} tin).")
        else:
            st.write(f"Sai số trung vị của phường: **{so(r.MdAPE.iloc[0])}%** ({so(int(r.n.iloc[0]), 0)} tin kiểm tra). "
                     "Một nửa số tin kiểm tra ở phường này có giá ước tính lệch ít hơn mức này so với giá rao của chính tin đó.")
    with st.expander("Giá trị mô hình đã dùng và nguồn"):
        NG = {"goc": "giá trị nhập", "regex": "đọc từ mô tả", "thieu": "trống"}
        TEN = {"frontage_width": "Mặt tiền (m)", "road_width": "Độ rộng đường (m)", "floor_count": "Số tầng", "bedroom_count": "Số phòng ngủ", "bathroom_count": "Số phòng tắm"}
        st.dataframe(pd.DataFrame([{"Đặc trưng": TEN[c], "Giá trị dùng": ("" if kq["dung"].get(c) is None or pd.isna(kq["dung"].get(c)) else so(float(kq["dung"][c]), 2)),
                                    "Nguồn": NG.get(kq["nguon"].get(c), "?")} for c in TEN]), hide_index=True)


# ======================================================================= trang (b)
def trang_tap_khoa():
    st.header("Tra một tin của tập kiểm tra cuối (Đà Nẵng)")
    st.caption("Minh chứng PoC chạy đúng: giá rao của tin so với giá rao ước tính của mô hình đã chấm. Không hiện tiêu đề hay mô tả của tin.")
    tt = G.tom_tat_tap_khoa()
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Số tin", so(tt["n"], 0)); m2.metric("R²", so(tt["R2"], 4, gon=False)); m3.metric("Sai số trung vị", f"{so(tt['MdAPE'], 2, gon=False)}%")
    m4.metric("Tỉ lệ tin nằm trong khoảng 90%", f"{so(100 * tt['phu_u0'])}%")
    st.caption(f"Kiểm khớp: {tt['kiem_khop']}")
    T = G.doc_tap_khoa()
    c1, c2, c3 = st.columns(3)
    q = c1.selectbox("Quận/huyện", ["(tất cả)"] + sorted(T.quan.unique()))
    T1 = T if q == "(tất cả)" else T[T.quan == q]
    p = c2.selectbox("Phường/xã", ["(tất cả)"] + sorted(T1.phuong.unique()))
    T1 = T1 if p == "(tất cả)" else T1[T1.phuong == p]
    l = c3.selectbox("Loại hình", ["(tất cả)"] + sorted(T1.loai.unique()))
    T1 = T1 if l == "(tất cả)" else T1[T1.loai == l]
    if T1.empty:
        st.info("Không có tin nào theo bộ lọc."); return
    ids = list(T1.id)
    if st.button("Lấy ngẫu nhiên một tin"):
        st.session_state["id_khoa"] = ids[np.random.default_rng().integers(len(ids))]
    cur = st.session_state.get("id_khoa"); idx = ids.index(cur) if cur in ids else 0
    tin = st.selectbox("Mã tin (nội bộ)", ids, index=idx)
    r = T1[T1.id == tin].iloc[0]
    gd = float(np.exp(r.du_doan_v8)); lo, hi = float(np.exp(r.u0_90_duoi)), float(np.exp(r.u0_90_tren))
    vi_tri = {"tới đoạn đường": "biết tới đoạn đường", "chỉ biết phường": "chỉ biết phường"}.get(r.dinh_vi, r.dinh_vi)
    st.write(f"**{r.loai}**, {r.duong}, {r.phuong}, {r.quan}; diện tích {so(r.dien_tich)} m²; mặt tiền "
             f"{'không rõ' if pd.isna(r.mat_tien) else f'{so(r.mat_tien)} m'}; đăng {r.thang}; vị trí: {vi_tri}.")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Giá rao", f"{so(r.gia_rao_m2, 1, gon=False)} triệu/m²", f"{so(r.gia_rao_m2 * r.dien_tich / 1000, 2, gon=False)} tỷ", delta_color="off")
    m2.metric("Giá rao ước tính", f"{so(gd, 1, gon=False)} triệu/m²", f"{so(gd * r.dien_tich / 1000, 2, gon=False)} tỷ", delta_color="off")
    m3.metric("Lệch (ước tính so với rao)", f"{co_dau(100 * (gd / r.gia_rao_m2 - 1), 1)}%")
    m4.metric("Khoảng 90%", f"{so(lo, 1, gon=False)} – {so(hi, 1, gon=False)}", "trong khoảng" if lo <= r.gia_rao_m2 <= hi else "ngoài khoảng", delta_color="off")
    st.subheader("Đóng góp theo nhóm đặc trưng")
    bieu_do_dong_gop({c[5:]: float(r[c]) for c in T.columns if c.startswith("shap|")}, k=8)


# ======================================================================= trang (c)
def trang_phuong():
    st.header("Độ tin cậy theo phường")
    tpc = chon_tp("tp_c")
    tp = G.doc_theo_phuong(tpc).copy()
    ds = G.doc_danh_sach(tpc)[["quan", "phuong_khoa"]].drop_duplicates("phuong_khoa")
    tp["phuong_khoa"] = tp.khoa.str.split(" | ", regex=False).str[-1] if tpc != "dn" else tp.khoa
    tp = tp.merge(ds, on="phuong_khoa", how="left")
    tp["Ghi chú"] = np.where(tp.n < 30, "ít dữ liệu", "")
    cs = G.doc_chi_so(tpc); g = {r.nhom: r for r in cs.itertuples() if isinstance(r.nhom, str) and r.nhom.startswith("định vị")}
    if g:
        TEN_DV = {"chỉ biết phường": "tin chỉ biết phường", "tới đoạn đường": "tin biết tới đoạn đường"}
        st.caption("Sai số trung vị trên tập kiểm tra cuối: " + "; ".join(
            f"{TEN_DV.get(k.replace('định vị: ', ''), k.replace('định vị: ', ''))} {so(v.MdAPE)}% ({so(int(v.n), 0)} tin)" for k, v in g.items()) + ".")
    gj = G.doc_ranh_phuong(tpc)
    if gj is None:
        st.info("Chưa có bản đồ phường của thành phố này; hiện bảng xếp hạng.")
    else:
        import plotly.graph_objects as go
        du = tp[tp.n >= 30]; it = tp[tp.n < 30]
        fig = go.Figure()
        fig.add_trace(go.Choropleth(geojson=gj, featureidkey="properties.phuong", locations=du.khoa, z=du.MdAPE, customdata=[so(v) for v in du.MdAPE],
                                    colorscale=[[i / (len(TUAN_TU) - 1), c] for i, c in enumerate(TUAN_TU)], marker_line_color="#fcfcfb", marker_line_width=1,
                                    colorbar=dict(title="Sai số trung vị (%)"), hovertemplate="%{location}<br>Sai số trung vị %{customdata}%<extra></extra>"))
        if len(it):
            fig.add_trace(go.Choropleth(geojson=gj, featureidkey="properties.phuong", locations=it.khoa, z=[0] * len(it), showscale=False,
                                        colorscale=[[0, XAM], [1, XAM]], marker_line_color="#fcfcfb", marker_line_width=1,
                                        hovertemplate="%{location}<br>ít dữ liệu (dưới 30 tin)<extra></extra>"))
        fig.update_geos(fitbounds="locations", visible=False)
        fig.update_layout(height=520, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="rgba(0,0,0,0)", geo_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, width="stretch")
        st.caption("Màu đậm hơn = sai số trung vị lớn hơn. Ô xám: dưới 30 tin trên tập kiểm tra cuối. Bản đồ không có nền (chạy không cần mạng).")
    tp = tp.sort_values("MdAPE", na_position="last")
    hien = pd.DataFrame({"Quận": tp.quan.values, "Phường": tp.phuong.values, "Số tin kiểm tra": [so(v, 0) for v in tp.n],
                         "Sai số trung vị (%)": ["" if pd.isna(v) else so(v) for v in tp.MdAPE],
                         "Lệch trung vị (%)": ["" if pd.isna(v) else co_dau(v, 1) for v in tp.MdPE],
                         "Số tin học": ["" if pd.isna(v) else so(v, 0) for v in tp.n_cv], "Ghi chú": tp["Ghi chú"].values})
    st.dataframe(hien, hide_index=True, width="stretch")
    st.caption("Sai số trung vị: một nửa số tin kiểm tra của phường có giá ước tính lệch ít hơn mức này. Lệch trung vị: dương là mô hình thường ước tính cao hơn giá rao. "
               "Bảng xếp sẵn theo sai số trung vị, từ nhỏ đến lớn.")


# ======================================================================= trang (d)
def trang_gioi_han():
    st.header("Giới hạn")
    md = {t: G.doc_chi_so(t) for t in G.TEN_TP}
    md = {t: float(c[c.nhom.isna()].MdAPE.iloc[0]) for t, c in md.items()}
    st.markdown(f"""
- **Giá rao, không phải giá giao dịch.** Mô hình học giá người bán đăng; giá chốt thường thấp hơn, và chưa đo được thấp hơn bao nhiêu.
- **Chỉ đoạn đường có trong dữ liệu.** Đường hoặc phường chưa gặp thì không dự đoán. Ở Đà Nẵng, tin chỉ biết tới phường dùng tọa độ, tiện ích và mức giá của cả phường, nên sai số lớn hơn.
- **Thời gian.** Mô hình học tin đăng 06/2025–03/2026 và không biết giá sau 03/2026. Ở phép thử "tin tương lai" của Đà Nẵng (học đến 12/2025), mô hình đoán thấp dần: −2,8% (tháng 1), −3,4% (tháng 2), −5,2% (tháng 3/2026). Dùng cho thời điểm sau 03/2026 thì có thể đoán thấp nhiều hơn.
- **Phạm vi.** Nhà đất (nhà, đất, biệt thự/liền kề, shophouse) ở Đà Nẵng, TP. HCM và Hà Nội. Không áp dụng cho chung cư hay tin cho thuê. Ở Đà Nẵng, không áp dụng cho Quảng Nam cũ hay tên phường trước NQ 1251.
- **Không phải sản phẩm, không phải thẩm định giá.** Không dùng cho vay, thuế hay giao dịch.
- **Độ chính xác.** Sai số trung vị trên tập kiểm tra cuối: Đà Nẵng {so(md['dn'])}%, TP. HCM {so(md['hcm'])}%, Hà Nội {so(md['hn'])}%. Ở Đà Nẵng, tập này thiếu nhóm đoạn đường lớn và shophouse nên số hơi lạc quan; kiểm chéo cho R² 0,8648 và sai số trung vị 12,84%, là ước lượng thận trọng hơn.

**Muốn thành sản phẩm (MVP) cần:**
1. Dữ liệu giá giao dịch, hoặc ít nhất ước lượng chênh lệch giữa giá rao và giá chốt.
2. Nguồn tin cập nhật hằng tháng, học lại định kỳ, theo dõi trôi giá theo tháng, điều chỉnh theo thời gian.
3. Định vị bằng tọa độ hoặc địa chỉ để đoán được đường mới.
4. Khoảng dự đoán hiệu chỉnh riêng cho đoạn đường đã thấy và chưa thấy.
5. Kiểm tra điều khoản dữ liệu nguồn và giấy phép mô hình nhúng.
6. Kiểm thử tự động cho đường tính một tin (mở rộng phép kiểm khớp thành bộ kiểm hồi quy), đóng gói môi trường, API tách khỏi giao diện.
7. Nhật ký sử dụng, bảo mật, chính sách dữ liệu người dùng.
8. Đánh giá với người dùng thật (môi giới, người mua).
9. Mô hình chung cư riêng và mở rộng sang Quảng Nam.
""")


bang_gia()
TRANG = {"Định giá một tin": trang_nhap, "Tra tin tập kiểm tra cuối": trang_tap_khoa, "Độ tin cậy theo phường": trang_phuong, "Giới hạn": trang_gioi_han}
chon = st.sidebar.radio("Trang", list(TRANG))
st.sidebar.caption("PoC chạy cục bộ, không cần mạng. Dùng mô hình Đà Nẵng, TP. HCM và Hà Nội đã chấm trên tập kiểm tra cuối, không học lại trong app.")
try:
    TRANG[chon]()
except Exception as e:                                                     # điểm 410: câu tiếng Việt cho người dùng; traceback in ra cửa sổ lệnh
    traceback.print_exc()
    st.error(G.cau_loi(e))
