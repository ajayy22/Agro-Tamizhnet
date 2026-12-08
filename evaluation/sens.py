import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root, for common.py
os.makedirs('evaluation/results', exist_ok=True)
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, json
import common as C
yld,area=C.load_history_data()
y=yld[(yld.Area>0)].dropna(subset=['Production']).copy(); y['r']=y.Production/y.Area
def est(r): return r.median() if len(r)>=3 else r.mean()
g=y.groupby(['District_Name','Crop'])
base=g['r'].apply(est).rename('est').reset_index()
base['n']=g['r'].size().values
print('pairs',len(base))
variants={'A (0.05,200) [used]':(0.05,200),'B (0.1,100)':(0.1,100),'C (0.5,50)':(0.5,50),'D none':(0,1e12)}
res={}
A=base.est.between(0.05,200,inclusive='neither')
for k,(lo,hi) in variants.items():
    ok=(base.est>lo)&(base.est<hi); res[k]={'kept':int(ok.sum()),'rejected':int((~ok).sum())}
print(res)
# row-level trimming then median
y2=y[(y.r>0.05)&(y.r<200)]
g2=y2.groupby(['District_Name','Crop'])['r'].apply(est).rename('est_trim').reset_index()
m=base.merge(g2,on=['District_Name','Crop'],how='left')
both=m[A & m.est_trim.notna()]
d=(both.est-both.est_trim).abs()/both.est
print('trim vs estimate-level: pairs',len(both),'identical',int((d<1e-9).sum()),'median rel diff',d.median(),'max',d.max())
# rejected by A: which crops
rej=base[~A]; print('rejected by A:',len(rej)); print(rej.groupby('Crop').size().sort_values(ascending=False).head(12))
# estimate distribution for kept
print(base[A].est.describe())
# headline stability
heads=[('THANJAVUR','Rice'),('MADURAI','Rice'),('TIRUNELVELI','Rice'),('COIMBATORE','Maize'),('COIMBATORE','Cotton(lint)'),('MADURAI','Banana'),('THE NILGIRIS','Potato')]
rows=[]
for dn,cr in heads:
    r=y[(y.District_Name==dn)&(y.Crop==cr)].r
    rt=r[(r>0.05)&(r<200)]
    rows.append((dn,cr,len(r),round(est(r),2),round(est(rt),2),round(r.mean(),2),round(r.min(),2),round(r.max(),2)))
print(rows)
json.dump({'variants':res,'pairs':len(base),'rej_A':len(rej),'trim_pairs':len(both),'trim_identical':int((d<1e-9).sum()),'trim_median_rel':float(d.median()),'trim_max_rel':float(d.max()),'heads':rows},open('evaluation/results/sens.json','w'),indent=1,default=float)
