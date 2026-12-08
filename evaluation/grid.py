import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root, for common.py
os.makedirs('evaluation/results', exist_ok=True)
import warnings; warnings.filterwarnings('ignore')
import pandas as pd, json
from sklearn.model_selection import train_test_split, GridSearchCV, StratifiedKFold
from sklearn.preprocessing import MinMaxScaler, LabelEncoder
from sklearn.pipeline import Pipeline
from xgboost import XGBClassifier
d=pd.read_csv('data/Crop_recommendation.csv'); X=d[['N','P','K','temperature','humidity','ph','rainfall']].values
y=LabelEncoder().fit_transform(d.label)
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=0.2,random_state=42)
p=Pipeline([('sc',MinMaxScaler()),('m',XGBClassifier(random_state=42,eval_metric='mlogloss',n_jobs=4))])
g=GridSearchCV(p,{'m__n_estimators':[50,100],'m__max_depth':[3,6],'m__learning_rate':[0.1,0.3]},cv=StratifiedKFold(3,shuffle=True,random_state=42),n_jobs=1)
g.fit(Xtr,ytr)
r=g.cv_results_; out={'best':g.best_params_,'cv':g.best_score_*100,'test':g.score(Xte,yte)*100,'min':r['mean_test_score'].min()*100,'max':r['mean_test_score'].max()*100}
json.dump(out,open('evaluation/results/grid.json','w'));print(out)
