"""SignalForge exhibition: reproducible leak-free event-forecast models.
Input is the executed Kaashvi ECE421A Track-A event matrix and includes only
fields available before the earnings-release session.
Do NOT use reaction-day or future values as features.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, RandomForestClassifier
from sklearn.dummy import DummyRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, accuracy_score, f1_score
import joblib

HERE=Path(__file__).resolve().parent
path=HERE.parent/'backend'/'data'/'kaashvi_event_ml_ready.csv'
frames=pd.read_csv(path)
NUMS=['Ret_Pre','Swing_Pre','RVOL_Pre','Silent_Days','Lag_Sales_YoY','Lag_EBITDA_YoY','Lag_PAT_YoY']
CATS=['Sector','Assigned_Cap']; FEATURES=NUMS+CATS
train=frames.query('Split=="Train"').copy(); valid=frames.query('Split=="Validation"').copy(); test=frames.query('Split=="Test"').copy()
assert (len(train),len(valid),len(test))==(107,19,38)

# Missingness of financial growth fields is substantial; median fit *training* only.
def prep():
 return ColumnTransformer([
 ('num',Pipeline([('impute',SimpleImputer(strategy='median')),('scale',StandardScaler())]),NUMS),
 ('cat',OneHotEncoder(handle_unknown='ignore'),CATS)])
Xtr,Xva,Xte=[f[FEATURES] for f in (train,valid,test)]
ytr,yva,yte=[f['Target_Return_Pct'].to_numpy() for f in (train,valid,test)]
models={
 'Mean baseline':DummyRegressor(strategy='mean'),
 'Ridge':Pipeline([('prep',prep()),('model',Ridge(alpha=10.0))]),
 'Random Forest':Pipeline([('prep',prep()),('model',RandomForestRegressor(n_estimators=200,max_depth=4,min_samples_leaf=4,random_state=42,n_jobs=1))]),
 'Gradient Boosting':Pipeline([('prep',prep()),('model',GradientBoostingRegressor(n_estimators=120,max_depth=2,learning_rate=0.05,min_samples_leaf=4,random_state=42))])
}
metrics={}; predmap={}
for name,model in models.items():
 model.fit(Xtr,ytr)
 pred=model.predict(Xte); pv=model.predict(Xva)
 metrics[name]={
  'validation_mae_pp':float(mean_absolute_error(yva,pv)),
  'test_mae_pp':float(mean_absolute_error(yte,pred)),
  'test_rmse_pp':float(np.sqrt(mean_squared_error(yte,pred))),
  'test_direction_accuracy':float(np.mean((pred>0)==(yte>0))),
  'n_train':len(train),'n_validation':len(valid),'n_test':len(test)}
 predmap[name]=pred

# 3 classes based on >+0.5%, <-0.5%, else unchanged.
lab=lambda y:np.where(y>0.5,'Up',np.where(y<-0.5,'Down','Flat'))
labeltr, labelte=lab(ytr),lab(yte)
class_models={
 'Logistic Regression': Pipeline([('prep',prep()),('model',LogisticRegression(max_iter=900,class_weight='balanced',random_state=42))]),
 'Random Forest Classifier': Pipeline([('prep',prep()),('model',RandomForestClassifier(n_estimators=180,max_depth=5,min_samples_leaf=3,class_weight='balanced',random_state=42,n_jobs=1))])
}
cls_metrics={}; cls_pred={}
for name,model in class_models.items():
 model.fit(Xtr,labeltr); pred=model.predict(Xte)
 cls_metrics[name]={'test_accuracy':float(accuracy_score(labelte,pred)),'macro_f1':float(f1_score(labelte,pred,average='macro',zero_division=0)),'n_test':len(test)}
 cls_pred[name]=pred
# Preserve model artifacts to make retraining/evaluation inspectable.
out=HERE/'event_model_artifacts';out.mkdir(exist_ok=True)
for name,model in {**models,**class_models}.items():
 joblib.dump(model,out/(name.lower().replace(' ','_')+'.joblib'))

selected=min(metrics,key=lambda k:metrics[k]['validation_mae_pp'])
items=[]
for i,(_,r) in enumerate(test.reset_index(drop=True).iterrows()):
 d={'id':r['Record_ID'],'symbol':r['NSE_Symbol'],'company':r['Company'],'cap':r['Assigned_Cap'],
    'sector':r['Sector'],'quarter':str(r['Quarter_End'])[:10], 'reaction_date':str(r['Te'])[:10],
    'pre_return_pct':float(r['Ret_Pre']*100),'relative_volume':float(r['RVOL_Pre']),
    'silent_days':int(r['Silent_Days']),'actual_return_pct':float(yte[i]),
    'reported_prior_growth':float(r['Lag_Sales_YoY']*100) if pd.notna(r['Lag_Sales_YoY']) else None,
    'predictions':{key:float(p[i]) for key,p in predmap.items()},
    'classification_predictions':{key:str(p[i]) for key,p in cls_pred.items()},
    'status':str(r.get('Event_Evidence_Level','NSE metadata + secondary price source'))}
 items.append(d)
object={'meta':{'module':'Earnings Reaction Challenge','model_selection':selected,
 'training_events':107,'validation_events':19,'test_events':38,
 'prediction_time':'Close preceding earnings-reaction session (Te-1)',
 'target':'reaction-day close-to-close return (%)','quality':'NSE archive metadata, original filing PDFs not uniformly reviewed',
 'note':'Historical research results. Not investment recommendations.'},
 'regression_metrics':metrics,'classification_metrics':cls_metrics,'events':items}
(out/'event_challenges.json').write_text(json.dumps(object,indent=2,allow_nan=False),encoding='utf-8')
(HERE.parent/'backend'/'data'/'event_challenges.json').write_text(json.dumps(object,indent=2,allow_nan=False),encoding='utf-8')
print('TRAINED',len(items),'regression/cls models',list(models),list(class_models))
print('Selection by validation MAE',selected)
print('Reg metrics:',json.dumps(metrics,indent=2))
print('Cls metrics',json.dumps(cls_metrics,indent=2))
