import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root, for common.py
os.makedirs('evaluation/results', exist_ok=True)
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, json, time
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler, LabelEncoder
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier, AdaBoostClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from xgboost import XGBClassifier
d=pd.read_csv('data/Crop_recommendation.csv'); X=d[['N','P','K','temperature','humidity','ph','rainfall']].values
le=LabelEncoder(); y=le.fit_transform(d.label)
def mk(name):
    m={'XGBoost':XGBClassifier(n_estimators=100,max_depth=6,learning_rate=0.1,random_state=42,eval_metric='mlogloss',n_jobs=4),
       'Decision Tree':DecisionTreeClassifier(random_state=42),'Random Forest':RandomForestClassifier(n_estimators=100,random_state=42,n_jobs=4),
       'SVM':SVC(random_state=42),'AdaBoost':AdaBoostClassifier(n_estimators=100,random_state=42)}[name]
    return Pipeline([('sc',MinMaxScaler()),('m',m)])
out={}
skf=StratifiedKFold(5,shuffle=True,random_state=42)
for n in ['XGBoost','Decision Tree','Random Forest','SVM','AdaBoost']:
    r=cross_validate(mk(n),X,y,cv=skf,scoring=['accuracy','f1_macro'])
    out[n]={'acc_mean':r['test_accuracy'].mean()*100,'acc_sd':r['test_accuracy'].std()*100,'f1_mean':r['test_f1_macro'].mean(),'f1_sd':r['test_f1_macro'].std()}
    print(n,out[n],flush=True)
# leakage-free holdout: scaler fit on train only, same split as before
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=0.2,random_state=42)
p=mk('XGBoost').fit(Xtr,ytr); pr=p.predict(Xte); out['holdout_noleak_acc']=accuracy_score(yte,pr)*100
out['holdout_noleak_f1']=f1_score(yte,pr,average='macro'); print('noleak holdout',out['holdout_noleak_acc'],out['holdout_noleak_f1'])
# tuning grid on train only
t=time.time()
grid={'m__n_estimators':[50,100,200],'m__max_depth':[3,6,9],'m__learning_rate':[0.05,0.1,0.3]}
gs=GridSearchCV(mk('XGBoost'),grid,cv=StratifiedKFold(5,shuffle=True,random_state=42),scoring='accuracy',n_jobs=1).fit(Xtr,ytr)
out['grid_best']=gs.best_params_; out['grid_cv_acc']=gs.best_score_*100; out['grid_test_acc']=accuracy_score(yte,gs.predict(Xte))*100
res=pd.DataFrame(gs.cv_results_); out['grid_range']=[res.mean_test_score.min()*100,res.mean_test_score.max()*100]
print(out['grid_best'],out['grid_cv_acc'],out['grid_test_acc'],out['grid_range'],time.time()-t)
json.dump(out,open('evaluation/results/cv.json','w'),indent=1,default=float)
