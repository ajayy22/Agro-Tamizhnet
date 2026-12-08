import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root, for common.py
os.makedirs('evaluation/results', exist_ok=True)
import warnings; warnings.filterwarnings('ignore')
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, pandas as pd, json
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler, LabelEncoder
from sklearn.pipeline import Pipeline
from sklearn.metrics import confusion_matrix, classification_report, accuracy_score, f1_score
from xgboost import XGBClassifier
import common as C
O='evaluation/results/'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':7})
d=pd.read_csv('data/Crop_recommendation.csv'); X=d[['N','P','K','temperature','humidity','ph','rainfall']].values
le=LabelEncoder(); y=le.fit_transform(d.label)
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=0.2,random_state=42)
p=Pipeline([('sc',MinMaxScaler()),('m',XGBClassifier(n_estimators=100,max_depth=6,learning_rate=0.1,random_state=42,eval_metric='mlogloss',n_jobs=4))]).fit(Xtr,ytr)
pr=p.predict(Xte); acc=accuracy_score(yte,pr); print('noleak acc',acc*100,'errors',int((pr!=yte).sum()), 'macroF1',f1_score(yte,pr,average='macro'))
rep=classification_report(yte,pr,target_names=le.classes_,output_dict=True)
json.dump({'acc':acc*100,'rep':rep},open('evaluation/results/noleak.json','w'),indent=1)
print({k:(round(v['precision'],2),round(v['recall'],2),round(v['f1-score'],2),int(v['support'])) for k,v in rep.items() if k in le.classes_ and v['f1-score']<1})
print({k:round(v,3) for k,v in rep['macro avg'].items()})
errs=[(le.classes_[a],le.classes_[b]) for a,b in zip(yte,pr) if a!=b]; print(errs)
cm=confusion_matrix(yte,pr)
ab=[c[:4].title() for c in le.classes_]
fig,ax=plt.subplots(figsize=(3.45,3.2)); im=ax.imshow(cm,cmap='Blues'); ax.set_xticks(range(22)); ax.set_yticks(range(22))
ax.set_xticklabels(ab,rotation=90,fontsize=5.3); ax.set_yticklabels(ab,fontsize=5.3); ax.set_xlabel('Predicted',fontsize=7); ax.set_ylabel('Actual',fontsize=7)
for i in range(22):
    for j in range(22):
        if cm[i,j]>0 and i!=j: ax.text(j,i,cm[i,j],ha='center',va='center',fontsize=5,color='#B71C1C',fontweight='bold')
plt.tight_layout(pad=0.3); plt.savefig(O+'confusion.pdf'); plt.close()
yld,area=C.load_history_data()
fig,axs=plt.subplots(1,3,figsize=(3.45,1.75),sharey=True)
for ax,dn,nm in zip(axs,['TIRUNELVELI','THANJAVUR','TIRUCHIRAPPALLI'],['Tirunelveli','Thanjavur','Tiruchirappalli']):
    s=C.compute_season_shift(area,dn); a=s.iloc[0]; b=s.iloc[-1]; x=np.arange(3); w=0.38
    ax.bar(x-w/2,[a.Autumn,a.Winter,a.Summer],w,color='#8A8A8A',label='1998'); ax.bar(x+w/2,[b.Autumn,b.Winter,b.Summer],w,color='#2E7D32',label='2017')
    ax.set_xticks(x); ax.set_xticklabels(['K','S','N'],fontsize=6.5); ax.set_title(nm,fontsize=6.5,pad=2); ax.spines[['top','right']].set_visible(False); ax.tick_params(labelsize=6,length=2)
axs[0].set_ylabel('% of rice area',fontsize=6.5); axs[0].legend(frameon=False,fontsize=6,loc='upper left',handlelength=1)
plt.tight_layout(pad=0.3,w_pad=0.4); plt.savefig(O+'season.pdf'); plt.close()
print('figs ok')
