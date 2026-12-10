import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
plt.rcParams.update({"font.family":"Liberation Serif","font.size":12})
# % phương sai ln(giá/m²), phần CV Đà Nẵng, kịch bản chính (G*: results/w6/do_abc/a_phan_ra_mo_hinh.csv, results/w3/t11b_phan_ra.csv, results/w4/w4_2b_phan_ra.csv, results/w6/7e_phan_ra.csv)
M=[("Tọa độ, OSM\ncấp phường","A_P",6.643,13.464),("Tọa độ, OSM\ncấp đơn vị","v4",3.734,12.700),
   ("+ tinh chỉnh\ntham số","v6",3.603,12.300),("+ vector câu\ncủa mô tả","v7",3.284,12.028),("+ toàn bộ từ vựng\ncủa mô tả","v8",2.095,11.424)]
BL,OR="#2a78d6","#e8663a"
fig,ax=plt.subplots(figsize=(9,4.6),dpi=200)
x=range(len(M)); w=0.58
for i,(lab,ten,g,t) in enumerate(M):
    ax.bar(i,g,w,color=BL,edgecolor="white",linewidth=1.5)
    ax.bar(i,t,w,bottom=g,color=OR,edgecolor="white",linewidth=1.5)
    ax.text(i,g/2,f"{g:.1f}".replace(".",","),ha="center",va="center",color="white",fontsize=11.5,fontweight="bold")
    ax.text(i,g+t/2,f"{t:.1f}".replace(".",","),ha="center",va="center",color="white",fontsize=11.5,fontweight="bold")
    ax.text(i,g+t+0.35,f"{g+t:.1f}%".replace(".",","),ha="center",va="bottom",fontsize=11.5)
ax.set_xticks(list(x)); ax.set_xticklabels([f"{m[1]}\n{m[0]}" for m in M],fontsize=11)
ax.set_ylabel("Sai số còn lại\n(% phương sai ln giá/m²)"); ax.set_ylim(0,23)
for s in ["top","right"]: ax.spines[s].set_visible(False)
ax.yaxis.grid(True,color="#e5e5e5"); ax.set_axisbelow(True)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=OR,label="Phần trong đơn vị (chênh lệch giữa các tin cùng đơn vị)"),Patch(color=BL,label="Phần giữa các đơn vị (mức giá của cả đơn vị bị đoán lệch)")],
          loc="upper right",frameon=False,fontsize=10.5)
fig.tight_layout(); fig.savefig("/home/user/w4/figs/H8_sai_so_giua_trong.png")
# H5: bỏ dòng chú thích dưới cùng (có chữ "tài sản"; nội dung đã nằm trong chú thích hình của báo cáo)
im=Image.open("/home/user/w4/figs/H5_tin_tuong_lai.png"); W,H=im.size
im.crop((0,0,W,int(H*0.915))).save("/home/user/w4/figs/H5b_tin_tuong_lai.png")
print(W,H)
