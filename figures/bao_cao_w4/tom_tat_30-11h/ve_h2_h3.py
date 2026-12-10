import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
from matplotlib.patches import Patch
plt.rcParams.update({"font.family":"Liberation Serif","font.size":12})
BL,OR,GR="#2a78d6","#eb6834","#a3a3a3"
vn=lambda v,k=3,d=False:(f"{v:+.{k}f}" if d else f"{v:.{k}f}").replace("-","−").replace(".",",")
# ---------- Hình 2: chín phép quyết định ----------
P=[("Tuần 3: XGBoost thay LightGBM (nền v6)",-0.00142,-0.00279,-0.00017,"kem"),
   ("Tuần 3: thêm 39 cột OSM nhiều bán kính (nền v6)",-0.00011,-0.00212,0.00178,"khong"),
   ("v7: thêm vector câu của mô tả (nền v6)",0.00590,0.00361,0.00894,"giu"),
   ("Sửa định nghĩa OSM, gộp hướng nhà (nền v7)",-0.00068,-0.00155,0.00012,"khong"),
   ("Lọc bớt đặc trưng (nền v7)",-0.00294,-0.00614,-0.00102,"kem"),
   ("Ghép LightGBM, XGBoost, Ridge (nền v7)",0.00008,-0.00070,0.00071,"khong"),
   ("Thêm giá 10 đơn vị lân cận (nền v7)",0.00076,-0.00156,0.00353,"khong"),
   ("v8: điểm Ridge trên TF-IDF (nền v7)",0.01794,0.01338,0.02331,"giu"),
   ("v9: gộp 3 ý qua vòng khai phá (nền v8)",0.00283,0.00137,0.00429,"khong")]
MAU={"giu":BL,"khong":GR,"kem":OR}
fig,ax=plt.subplots(figsize=(11,3.9),dpi=200)
y=np.arange(len(P))[::-1]
for yi,(t,d,lo,hi,k) in zip(y,P):
    ax.barh(yi,d,height=0.6,color=MAU[k],edgecolor="white")
    ax.errorbar(d,yi,xerr=[[d-lo],[hi-d]],fmt="none",ecolor="#333333",capsize=3,lw=1)
    ax.text(max(hi,0)+0.0004,yi,vn(d,4,True),va="center",fontsize=11,bbox=dict(fc="white",ec="none",pad=0.5),zorder=5)
ax.axvline(0,color="black",lw=0.8)
ax.axvline(0.005,color="#555555",lw=1,ls=(0,(5,3)))
ax.text(0.0053,len(P)-0.45,"ngưỡng giữ 0,005",ha="left",va="bottom",fontsize=10,color="#333333")
ax.axhline(len(P)-2.5,color="#cccccc",lw=0.8)
ax.set_yticks(y); ax.set_yticklabels([p[0] for p in P],fontsize=11)
ax.set_xlim(-0.008,0.030); ax.set_ylim(-0.6,len(P)-0.1)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v,_:vn(v,3)))
ax.set_xlabel("ΔR² so với nền (vạch: KTC 95%)")
ax.grid(axis="x",color="#e6e5e0"); ax.set_axisbelow(True)
for s in ["top","right"]: ax.spines[s].set_visible(False)
ax.legend(handles=[Patch(color=BL,label="Giữ"),Patch(color=GR,label="Không giữ"),Patch(color=OR,label="Làm kém đi")],
          loc="upper right",frameon=False,fontsize=11)
fig.tight_layout(); fig.savefig("/home/user/w4/figs/H2b_tong_hop_phep_quyet_dinh.png")
# ---------- Hình 3: bậc thang Đà Nẵng, CV và tập kiểm tra cuối ----------
B=["v1","v3","v6","v7","v8"]
NH={"v1":"v1\ncột gốc, mức\ngiá khu vực","v3":"v3\n+ đọc từ mô tả,\ntọa độ","v6":"v6\n+ OSM, tham\nsố chỉnh","v7":"v7\n+ vector câu","v8":"v8\n+ điểm Ridge\nTF-IDF"}
R2={"cv":[(0.7260,0.6949,0.7512),(0.8232,0.8034,0.8404),(0.8410,0.8217,0.8574),(0.8469,0.8296,0.8623),(0.8648,0.8496,0.8785)],
    "k":[(0.7563,0.7224,0.7850),(0.8564,0.8322,0.8755),(0.8725,0.8534,0.8878),(0.8799,0.8631,0.8938),(0.8984,0.8846,0.9094)]}
MD={"cv":[(20.59,19.81,21.39),(14.90,14.39,15.42),(13.38,12.89,13.90),(13.45,12.98,13.96),(12.84,12.44,13.23)],
    "k":[(19.65,18.36,20.77),(13.24,12.40,14.12),(11.89,11.15,12.61),(11.67,10.95,12.50),(11.17,10.63,11.76)]}
fig,axs=plt.subplots(1,2,figsize=(12,4.3),dpi=200)
x=np.arange(len(B)); w=0.38
for ax,D,ten,k,ym in [(axs[0],R2,"(a) R², càng cao càng tốt",3,1.0),(axs[1],MD,"(b) MdAPE (%), càng thấp càng tốt",1,25)]:
    for j,(tap,mau,nhan) in enumerate([("cv",BL,"Kiểm tra chéo (CV)"),("k",OR,"Tập kiểm tra cuối")]):
        v=np.array([a for a,_,_ in D[tap]]); lo=np.array([b for _,b,_ in D[tap]]); hi=np.array([c for _,_,c in D[tap]])
        xx=x+(j-0.5)*w
        ax.bar(xx,v,w,color=mau,edgecolor="white",label=nhan)
        ax.errorbar(xx,v,yerr=[v-lo,hi-v],fmt="none",ecolor="#333333",capsize=3,lw=1)
        for xi,vi,h in zip(xx,v,hi): ax.text(xi,h+ym*0.012,vn(vi,k),ha="center",va="bottom",fontsize=9.5)
    ax.set_xticks(x); ax.set_xticklabels([NH[b] for b in B],fontsize=10.5)
    ax.set_ylim(0,ym); ax.set_title(ten,loc="left",fontsize=12)
    ax.grid(axis="y",color="#e6e5e0"); ax.set_axisbelow(True)
    for s in ["top","right"]: ax.spines[s].set_visible(False)
axs[0].yaxis.set_major_formatter(plt.FuncFormatter(lambda v,_:vn(v,1)))
h,l=axs[0].get_legend_handles_labels()
fig.legend(h,l,loc="upper center",ncol=2,frameon=False,fontsize=11)
fig.tight_layout(rect=(0,0,1,0.93)); fig.savefig("/home/user/w4/figs/H1b_bac_thang_cot.png")
print("ok")
