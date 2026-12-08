import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root, for common.py
os.makedirs('evaluation/results', exist_ok=True)
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, pickle, json
import common as C
yld,area=C.load_history_data()
m=pickle.load(open('models/xgboost_model.pkl','rb')); sc=pickle.load(open('models/scaler.pkl','rb')); le=pickle.load(open('models/label_encoder.pkl','rb'))
soil=pd.read_csv('data/tn_district_soil.csv').set_index('District')
cols=['N','P','K','temperature','humidity','ph','rainfall']
fb={'THANJAVUR':(28.5,851,82),'COIMBATORE':(32.0,650,55),'THE NILGIRIS':(15.0,1500,90)}
for dname,(t,r,h) in fb.items():
    s=soil.loc[dname]; x=pd.DataFrame([[s.N,s.P,s.K,t,h,s.pH,r]],columns=cols)
    p=m.predict_proba(sc.transform(x))[0]; top=np.argsort(p)[::-1][:3]
    print(dname,x.values.tolist(),[(le.classes_[i],round(float(p[i]),2)) for i in top])
# coverage of historical support for mappable crops
mapc={k:v for k,v in C.CROP_TO_DATASET.items() if v}
print(len(mapc),'of 22 crops map to dataset names')
yh=yld[(yld.Area>0)].dropna(subset=['Production']).copy(); yh['r']=yh.Production/yh.Area
cov=[]
for dname in sorted(yh.District_Name.unique()):
    sub=yh[yh.District_Name==dname]
    n=0
    for k,v in mapc.items():
        r=sub[sub.Crop==v].r
        if len(r)>0:
            e=r.median() if len(r)>=3 else r.mean()
            if 0.05<e<200: n+=1
    cov.append(n)
print('districts',len(cov),'mean mappable crops with valid yield evidence',np.mean(cov),'min',min(cov),'max',max(cov))
# LQ for Nilgiris potato
a=area.copy(); tot=a.Area.sum(); 
dn=a[a.District=='THE NILGIRIS'].Area.sum(); pn=a[(a.District=='THE NILGIRIS')&(a.Crop=='Potato')].Area.sum()
pt=a[a.Crop=='Potato'].Area.sum()
print('Nilgiris total',dn,'potato in Nilgiris',pn,'potato TN',pt,'TN total',tot,'LQ',(pn/dn)/(pt/tot), 'district share',pn/dn,'state share',pt/tot, 'nilgiris share of state potato',pn/pt)
print('years nilgiris potato', a[(a.District=='THE NILGIRIS')&(a.Crop=='Potato')].Year.nunique())
# LQ rank robustness: re-run specialty selection with min statewide crop share thresholds
sig_rows=[]
g=a[~a.Crop.isin(C.SIGNATURE_CROP_EXCLUDE)]
tn_c=g.groupby('Crop').Area.sum(); tn_tot=g.Area.sum()
res={}
for thr in (0,0.001,0.005,0.01):
    ch=0; spec={}
    for dname,grp in g.groupby('District'):
        dt=grp.Area.sum(); dc=grp.groupby('Crop').Area.sum()
        best=None
        for c,v in dc.items():
            if v<2000: continue
            if tn_c[c]/tn_tot<thr: continue
            lq=(v/dt)/(tn_c[c]/tn_tot)
            if lq>1 and (best is None or lq>best[1]): best=(c,lq)
        spec[dname]=best[0] if best else None
    res[thr]=spec
base=res[0]
for thr in (0.001,0.005,0.01):
    diff=sum(1 for k in base if base[k]!=res[thr][k]); print('thr',thr,'districts whose specialty changes',diff,'of',len(base), {k:(base[k],res[thr][k]) for k in base if base[k]!=res[thr][k]})
json.dump({'cov_mean':float(np.mean(cov)),'cov_min':int(min(cov)),'cov_max':int(max(cov))},open('evaluation/results/topk.json','w'))
