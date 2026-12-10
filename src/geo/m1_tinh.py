# geo_m bước 1: một thành phố đích → mỗi (n, lần rút): A/B/C trên cùng mẫu n tin → chỉ số trên 3 tập chấm
#   (chính: bỏ tin có thể đăng lại; đủ; đơn vị chưa có trong mẫu) + bootstrap theo nhóm đơn vị (cùng trọng số W mọi lần rút) trên tập chính.
# Ra: results/geo/m_o/{tp}_n{N}_r{i}.npz (tạm rồi os.replace; có rồi bỏ qua); results/geo/m_kiem_{tp}.csv.
# Kiểm tương đương (n = 200): (1) A trên tập "đủ" từng lần rút = met_H1 của results/geo/k_o/{tp}_T1_nn_n200.npz (lệch ≤ 0,01 điểm %);
#   (2) trung bình A tập chính các lần rút có được vs results/geo/k_duong_cong_n.csv (H1, n = 200), ±0,3 điểm %.
# Mã thoát: 0 xong; 1 có ô lỗi; 3 kiểm tương đương không khớp → dừng.
# Chạy: python src/geo/m1_tinh.py --tp dn [--thu]   (--thu: n 200 và 1.000, 2 lần rút, bootstrap 50, ra results/geo/m_thu/)
import sys, os, time, json, traceback, argparse, gc
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, psutil
try:
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
except Exception:
    pass
import d_lib as DL
import k_lib as K
import m_lib as M

ap = argparse.ArgumentParser(); ap.add_argument("--tp", required=True, choices=["dn", "hcm", "hn"]); ap.add_argument("--thu", action="store_true")
A = ap.parse_args(); tp, THU = A.tp, A.thu
RA = M.OUT + ("m_thu/" if THU else ""); OD = RA + "m_o/"; os.makedirs(OD, exist_ok=True)
B = 50 if THU else 1000
NL = [200, 1000] if THU else M.N_LIST
LAP = {N: 2 for N in NL} if THU else M.LAP
log = K.Log(RA + "m_log.txt")
t00 = time.time()
log(f"\n===== m1_tinh {tp}{' THỬ' if THU else ''} {time.strftime('%Y-%m-%d %H:%M:%S')} pid {os.getpid()} (bootstrap {B}) =====")
K.cho_ram(log)
D = M.nap(tp); y, n = D["y"], D["n"]
log(f"{tp}: {n:,} tin, {len(D['F'])} cột + {len(M.TE_COLS)} cột mức giá khu vực; {len(set(D['nhom']))} nhóm đơn vị; "
    f"{D['khoa'].max() + 1:,} khóa đăng lại; RAM trống {psutil.virtual_memory().available / 1e9:.1f} GB")
cl, W = DL.trong_so(D["nhom"], B, 42)
kz = np.load(M.OUT + f"k_o/{tp}_T1_nn_n200.npz")["met_H1"]
kref = pd.read_csv(M.OUT + "k_duong_cong_n.csv")
kref = float(kref[(kref.dich == tp) & (kref.n_hc == 200) & kref.cach.str.startswith("H1")].MdAPE.iloc[0])

loi, kiem = [], []
for N in NL:
    RUT = K.rut_nn(n, N, LAP[N])
    for i, r in enumerate(RUT):
        f = OD + f"{tp}_n{N}_r{i}.npz"
        if os.path.exists(f):
            log(f"  {tp} n={N} lần {i}: đã có, bỏ qua"); continue
        K.cho_ram(log)
        t0 = time.time()
        try:
            assert len(np.unique(r)) == N
            PR, ts = M.mot_lan(D, r)
            MK, n_bo = M.mat_cham(D, r)
            luu = dict(B=np.array(B), n_bo=np.array(n_bo), r=r.astype(np.int32))
            for m in M.MAT:
                luu[f"n_cham_{m}"] = np.array(int(MK[m].sum()))
            for c in M.CACH:
                luu[f"met_{c}_chinh"], luu[f"boot_{c}"] = K.cham(D, PR[c], MK["chinh"], cl, W)
                for m in ("du", "dv_moi"):
                    cs = K.chi_so(y[MK[m]], PR[c][MK[m]]); luu[f"met_{c}_{m}"] = np.array([cs["R2"], cs["MdAPE"], cs["PPE10"]])
            for k_, v in ts.items():
                luu[f"ts_{k_}"] = np.array(v, dtype=float)
            tmp = f + ".tmp.npz"; np.savez(tmp, **luu); os.replace(tmp, f)
            log(f"  {tp} n={N} lần {i}: MdAPE (tập chính, {luu['n_cham_chinh']:,} tin, bỏ đăng lại {n_bo:,}) "
                f"A {luu['met_A_chinh'][1]:.2f} | B {luu['met_B_chinh'][1]:.2f} | C {luu['met_C_chinh'][1]:.2f}; "
                f"vòng B {ts['vong_B']} C {ts['vong_C']}; k {ts['k']:.1f} — {time.time() - t0:.0f} s; RAM trống {psutil.virtual_memory().available / 1e9:.1f} GB")
            del PR; gc.collect()
        except Exception:
            loi.append((N, i)); log(f"  {tp} n={N} lần {i}: LỖI\n{traceback.format_exc()}")
            continue
    if N == 200:     # kiểm tương đương với geo_k
        md_c = []
        for i in range(LAP[N]):
            f = OD + f"{tp}_n{N}_r{i}.npz"
            if not os.path.exists(f):
                continue
            z = np.load(f); md_c.append(float(z["met_A_chinh"][1]))
            kiem.append(dict(dich=tp, muc=f"A tập đủ lần {i} vs k_o met_H1", gia_tri_m=float(z["met_A_du"][1]), gia_tri_k=float(kz[i, 1]),
                             nguong=0.01))
        kiem.append(dict(dich=tp, muc=f"A tập chính, TB {len(md_c)} lần rút vs k_duong_cong_n H1 n=200 (20 lần)",
                         gia_tri_m=float(np.mean(md_c)) if md_c else np.nan, gia_tri_k=kref, nguong=0.3))
        kiem.append(dict(dich=tp, muc=f"(tham khảo) k_o met_H1 TB đúng {len(md_c)} lần rút đầu vs k_duong_cong_n (20 lần)",
                         gia_tri_m=float(kz[:len(md_c), 1].mean()), gia_tri_k=kref, nguong=np.inf))
        KT = pd.DataFrame(kiem); KT["lech"] = KT.gia_tri_m - KT.gia_tri_k; KT["khop"] = KT.lech.abs() <= KT.nguong
        K.ghi_csv(KT, RA + f"m_kiem_{tp}.csv")
        log(f"kiểm tương đương {tp}: {int(KT.khop.sum())}/{len(KT)} khớp; lệch tập đủ lớn nhất {KT.lech[KT.nguong == 0.01].abs().max():.2e}; "
            f"TB tập chính {KT.gia_tri_m.iloc[-2]:.2f} vs {kref:.2f} (lệch {KT.lech.iloc[-2]:+.2f}); "
            f"chính geo_k cùng {len(md_c)} lần rút: {KT.gia_tri_m.iloc[-1]:.2f}")
        # chế độ thử (2 lần rút): ngưỡng ±0,3 so với TB 20 lần chỉ ghi, không dừng — lệch do chọn lần rút (xem NHAT_KY_geo_m.md)
        dk = KT[KT.nguong == 0.01] if THU else KT
        if not dk.khop.all():
            log(f"KHÔNG KHỚP → dừng {tp}.\n{KT[~KT.khop].to_string()}"); sys.exit(3)
log(f"m1_tinh {tp} xong ({time.time() - t00:.0f} s); ô lỗi: {loi if loi else 'không có'}")
sys.exit(1 if loi else 0)
