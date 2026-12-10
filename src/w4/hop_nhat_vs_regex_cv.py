# Chuyển NGUYÊN VĂN từ scratchpad phiên phụ (cv.py, 26/11/2026) cho phân tích docs/w4/HOP_NHAT_VS_REGEX.md (decision_log điểm 394). Chỉ đọc, chỉ đếm.
import numpy as np, pandas as pd
R="C:/Users/ADMIN/Desktop/New folder/"
tf=pd.read_parquet(R+"data/interim/tab_features_p1.parquet").sort_values("scope_row").reset_index(drop=True)
fo=pd.read_parquet(R+"results/w2/folds_p1.parquet").sort_values("scope_row").reset_index(drop=True)
d=pd.read_parquet(R+"data/processed/df_scope_p1.parquet",columns=["id","property_type_name"])
assert (tf.id.values==fo.id.values).all() and (d.id.values==tf.id.values).all()
cv=(fo.tap=="cv").values; nha=(d.property_type_name!="Đất").values
COT={"frontage":("re_frontage","frontage_width_goc","frontage_width"),"road_width":("re_road_width","road_width_goc","road_width"),
     "floors":("re_floors","floor_count_goc","floor_count"),"bedrooms":("re_bedrooms","bedroom_count_goc","bedroom_count"),"bathrooms":("re_bathrooms","bathroom_count_goc","bathroom_count")}
# kiểm: hợp nhất = gốc nếu có, ngược lại regex?
rows=[]; any_mt=np.zeros(len(tf),bool); any_mt_nha=np.zeros(len(tf),bool)
for f,(re_,go,hn) in COT.items():
    m=cv if f in("frontage","road_width") else cv&nha
    g,r,h=tf[go].values.astype(float),tf[re_].values.astype(float),tf[hn].values.astype(float)
    chk=np.where(~np.isnan(g),g,r); same=np.isclose(np.nan_to_num(chk,nan=-1),np.nan_to_num(h,nan=-1))
    both=m&~np.isnan(g)&~np.isnan(r)
    lech=both&((np.abs(g-r)>0.1+1e-9) if f in("frontage","road_width") else (g!=r))
    any_mt|=lech
    rows.append(dict(truong=f,n_cv=int(m.sum()),hn_dung_quy_tac=f"{same[m].mean()*100:.2f}",co_goc=int((m&~np.isnan(g)).sum()),
        goc_khong_regex=int((m&~np.isnan(g)&np.isnan(r)).sum()),ca_hai=int(both.sum()),lech=int(lech.sum()),
        lech_tren_ca_hai_pct=round(lech.sum()/both.sum()*100,1),lech_tren_n_cv_pct=round(lech.sum()/m.sum()*100,2),
        goc_khong_regex_tren_n_pct=round((m&~np.isnan(g)&np.isnan(r)).sum()/m.sum()*100,1)))
T=pd.DataFrame(rows); print(T.to_string())
print("CV:",int(cv.sum()),"nhà CV:",int((cv&nha).sum()))
print("tin CV có >=1 trường gốc lệch regex:",int(any_mt[cv].sum()),f"{any_mt[cv].mean()*100:.2f}%")
