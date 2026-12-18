"""SignalForge AI: transparent small-sample quarterly-forecast experiments.
Runs offline. Main approach: separate conventional models per assigned cap category.
Experimental shared Transformer uses 2-step sequences and a STRICTLY held-out quarter.
No financial metrics or model outputs are fabricated; scores are generated on each run.
"""
from __future__ import annotations
import csv, json, math, warnings, pathlib, collections, random
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, accuracy_score, balanced_accuracy_score, f1_score, confusion_matrix, roc_auc_score

ROOT=pathlib.Path(__file__).resolve().parent
CSV=ROOT/'data'/'quarterly_financials.csv'
OUT=ROOT/'results'
OUT.mkdir(exist_ok=True)
CAPS=['Large Cap','Mid Cap','Small Cap','Micro Cap']
FEATURES=['Current revenue growth', 'Profit margin', 'Change in profit margin', 'Signed-log EPS change', 'Other income / revenue', 'Interest increase flag', 'Log revenue', 'Financing-profit indicator']
RNG=42

def fl(row,key):
    try:
        v=float(row[key]); return v if np.isfinite(v) else 0.0
    except (ValueError,KeyError,TypeError):return 0.0

def features(row):
    e=fl(row,'EPS_Change_INR')
    return [fl(row,'Revenue_Growth_QoQ'), fl(row,'Profit_Margin'), fl(row,'Profit_Margin')-fl(row,'Prior_Profit_Margin'),
            math.copysign(math.log1p(abs(e)),e), fl(row,'Other_Income_to_Revenue'),fl(row,'Interest_Increase_Flag'),
            math.log1p(max(fl(row,'Revenue_INR_Cr'),0)), float(row['Profit_Metric_Type']=='Financing Profit')]

def load():
    with CSV.open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
    by_symbol=collections.defaultdict(list)
    for row in rows:by_symbol[row['Symbol']].append(row)
    for v in by_symbol.values():v.sort(key=lambda q:q['Quarter_End'])
    quarters=sorted({r['Quarter_End'] for r in rows})
    samples=[];seq=[]
    for symbol,ar in by_symbol.items():
        assert len(ar)==4
        cap=ar[0]['Market_Cap_Assigned']
        for i in range(3):
            curr,nxt=ar[i:i+2]
            growth=fl(nxt,'Revenue_Growth_QoQ')
            samples.append({'symbol':symbol,'cap':cap,'source_quarter':curr['Quarter_End'],
                            'target_quarter':nxt['Quarter_End'],'x':features(curr), 'y':growth,
                            'current_growth':fl(curr,'Revenue_Growth_QoQ'),
                            'accel':int(growth>fl(curr,'Revenue_Growth_QoQ'))})
        for i in (1,2):
            curr,nxt=ar[i],ar[i+1]
            seq.append({'symbol':symbol,'cap':cap,'target_quarter':nxt['Quarter_End'],
                        'x2':[features(ar[i-1]),features(curr)],
                        'y':fl(nxt,'Revenue_Growth_QoQ'),'current_growth':fl(curr,'Revenue_Growth_QoQ'),
                        'accel':int(fl(nxt,'Revenue_Growth_QoQ')>fl(curr,'Revenue_Growth_QoQ'))})
    assert len(rows)==96 and len(by_symbol)==24 and len(samples)==72 and len(seq)==48
    return rows, by_symbol, quarters, samples,seq

def reg_metrics(y,p):
    return {'mae_percentage_points':round(float(mean_absolute_error(y,p))*100,3),
            'rmse_percentage_points':round(float(np.sqrt(mean_squared_error(y,p)))*100,3),
            'r2':round(float(r2_score(y,p)),4) if len(y)>1 else None}

def cls_metrics(y,p,proba=None):
    m={'accuracy':round(float(accuracy_score(y,p)),4),'balanced_accuracy':round(float(balanced_accuracy_score(y,p)),4),
       'f1':round(float(f1_score(y,p,zero_division=0)),4),
       'confusion_0_1':confusion_matrix(y,p,labels=[0,1]).tolist()}
    if proba is not None and len(set(y))==2:m['roc_auc']=round(float(roc_auc_score(y,proba)),4)
    return m

def train_cap(cap, samples):
    tr=[s for s in samples if s['cap']==cap and s['target_quarter']<'2026-09-30']
    te=[s for s in samples if s['cap']==cap and s['target_quarter']=='2026-09-30']
    assert len(tr)==12 and len(te)==6
    xtr=np.asarray([s['x'] for s in tr]);xte=np.asarray([s['x'] for s in te]);
    ytr=np.array([s['y'] for s in tr]);yte=np.array([s['y'] for s in te]);
    ctr=np.asarray([s['accel'] for s in tr]);cte=np.asarray([s['accel'] for s in te]);
    models_reg={
        'Persistence baseline':None,
        'Train-mean baseline':None,
        'Ridge':make_pipeline(StandardScaler(),Ridge(alpha=20.0)),
        'Random Forest':RandomForestRegressor(n_estimators=120,max_depth=2,min_samples_leaf=2,random_state=RNG,n_jobs=1)
    }
    preds_reg={};refit={}
    for n,m in models_reg.items():
        if n=='Persistence baseline':p=np.array([s['current_growth'] for s in te])
        elif n=='Train-mean baseline':p=np.full(len(te),ytr.mean())
        else:m.fit(xtr,ytr);p=m.predict(xte);refit[n]=m
        preds_reg[n]=p
    models_cls={
        'Majority baseline':None,
        'Logistic Regression':make_pipeline(StandardScaler(),LogisticRegression(C=0.5,max_iter=1000,random_state=RNG)),
        'Random Forest':RandomForestClassifier(n_estimators=120,max_depth=2,min_samples_leaf=2,random_state=RNG,n_jobs=1)
    }
    preds_cls={};probs_cls={}
    for n,m in models_cls.items():
        if m is None:
            label=int(ctr.mean()>=0.5);p=np.full(len(te),label);prob=np.full(len(te),ctr.mean())
        else:
            m.fit(xtr,ctr);p=m.predict(xte);prob=m.predict_proba(xte)[:,1]
        preds_cls[n]=p;probs_cls[n]=prob
    reg={n:reg_metrics(yte,p) for n,p in preds_reg.items()}
    cls={n:cls_metrics(cte,p,probs_cls[n]) for n,p in preds_cls.items()}
    holdout=[{'symbol':s['symbol'],'true_revenue_growth_pct':round(float(yte[i])*100,3),
              'true_acceleration':int(cte[i]),'ridge_prediction_pct':round(float(preds_reg['Ridge'][i])*100,3),
              'rf_prediction_pct':round(float(preds_reg['Random Forest'][i])*100,3),
              'logit_prediction':int(preds_cls['Logistic Regression'][i]),
              'rf_acceleration_prediction':int(preds_cls['Random Forest'][i])} for i,s in enumerate(te)]
    # after held-out assessment, refit category model on all 18 transitions for newest quarter forecasts
    allcap=[s for s in samples if s['cap']==cap]
    xa=np.array([s['x'] for s in allcap]); ya=np.array([s['y'] for s in allcap]); ca=np.array([s['accel'] for s in allcap])
    ridge_all=make_pipeline(StandardScaler(),Ridge(alpha=20.0)).fit(xa,ya)
    log_all=make_pipeline(StandardScaler(),LogisticRegression(C=0.5,max_iter=1000,random_state=RNG)).fit(xa,ca)
    return {'cap':cap, 'n_train':len(tr),'n_holdout':len(te),'n_all_labeled':len(allcap),
            'classification_train_positive':int(ctr.sum()),'classification_test_positive':int(cte.sum()),
            'regression':reg,'classification':cls,'holdout':holdout},ridge_all,log_all

def transformer_shared(seq,epochs=90):
    """Tiny *pooled* Transformer prototype; cannot justify 4 separate per-segment Transformers."""
    try:
        import torch
        from torch import nn
    except ImportError:
        return {'status':'skipped (PyTorch not installed)'}
    torch.manual_seed(42); np.random.seed(42);random.seed(42)
    torch.set_num_threads(1)
    tr=[s for s in seq if s['target_quarter']=='2026-06-30']
    te=[s for s in seq if s['target_quarter']=='2026-09-30']
    assert len(tr)==24 and len(te)==24
    atr=np.asarray([s['x2'] for s in tr],dtype=np.float32)
    ate=np.asarray([s['x2'] for s in te],dtype=np.float32)
    mu=atr.reshape(-1,atr.shape[-1]).mean(axis=0); sd=atr.reshape(-1,atr.shape[-1]).std(axis=0);sd[sd<1e-7]=1.0
    atr=np.clip((atr-mu)/sd,-8,8); ate=np.clip((ate-mu)/sd,-8,8)
    ytr=np.asarray([s['y'] for s in tr],dtype=np.float32)
    yte=np.asarray([s['y'] for s in te],dtype=np.float32)
    class TinyTransformer(nn.Module):
        def __init__(self):
            super().__init__()
            self.project=nn.Linear(8,8)
            self.pos=nn.Parameter(torch.zeros(1,2,8))
            enc=nn.TransformerEncoderLayer(d_model=8,nhead=1,dim_feedforward=16,dropout=0.1,batch_first=True,activation='gelu')
            self.enc=nn.TransformerEncoder(enc,num_layers=1,enable_nested_tensor=False)
            self.head=nn.Linear(8,1)
        def forward(self,x):
            z=self.enc(self.project(x)+self.pos)
            return self.head(z[:,-1]).squeeze(-1)
    net=TinyTransformer()
    opt=torch.optim.AdamW(net.parameters(),lr=0.002,weight_decay=0.1)
    mse=nn.MSELoss()
    xt=torch.tensor(atr); yt=torch.tensor(ytr)
    for i in range(epochs):
        net.train();opt.zero_grad();loss=mse(net(xt),yt);loss.backward();opt.step()
    net.eval()
    with torch.no_grad():p=net(torch.tensor(ate)).numpy()
    # baselines on EXACT same 24/24 two-quarter samples
    scaler=StandardScaler()
    ridge=make_pipeline(StandardScaler(),Ridge(alpha=15.0)).fit(atr[:,-1,:],ytr)
    rp=ridge.predict(ate[:,-1,:])
    return {'status':'experimental / very small training set','train_n':len(tr),'holdout_n':len(te),'epochs':epochs,
            'transformer':reg_metrics(yte,p),'matched_ridge':reg_metrics(yte,rp),
            'persistence':reg_metrics(yte,np.array([s['current_growth'] for s in te])),
            'caution':'One chronological holdout, 24 training sequences. No robust generalization claim.'}

def main():
    rows,by_symbol,quarters,samples,seq=load()
    n_missing={k:sum(not r[k].strip() for r in rows) for k in rows[0]}
    result={'dataset':{'companies':len(by_symbol),'quarters':quarters,'rows':len(rows),'transitions':len(samples),
                       'transformer_sequences':len(seq),'missing':{k:v for k,v in n_missing.items() if v},
                       'financial_scope':dict(collections.Counter(r['Financial_Scope'] for r in rows)),
                       'profit_metric_types':dict(collections.Counter(r['Profit_Metric_Type'] for r in rows))},
            'problem':{'regression':'next-quarter revenue growth (as a decimal; reported metrics in percentage points)',
                       'classification':'1 when next-quarter revenue growth > current-quarter revenue growth; else 0',
                       'leakage_rule':'features from quarter t only; target from t+1; final holdout Sep-2026'},
            'category_models':{},'future_forecasts':[]}
    for cap in CAPS:
        metrics,reg,log=train_cap(cap,samples)
        result['category_models'][cap]=metrics
        for sym,series in sorted(by_symbol.items()):
            if series[-1]['Market_Cap_Assigned']!=cap:continue
            x=np.asarray([features(series[-1])]);
            result['future_forecasts'].append({'symbol':sym,'cap':cap,'asof_quarter':'2026-09-30',
                'target_quarter':'2026-12-31','forecast_growth_pct':round(float(reg.predict(x)[0])*100,3),
                'acceleration_probability':round(float(log.predict_proba(x)[0,1]),4),
                'status':'unobserved/experimental; not trading advice'})
    result['pooled_transformer_comparison']=transformer_shared(seq)
    (OUT/'evaluation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    with (OUT/'category_holdout_predictions.csv').open('w',newline='',encoding='utf-8') as f:
        keys=['cap','symbol','true_revenue_growth_pct','true_acceleration','ridge_prediction_pct','rf_prediction_pct','logit_prediction','rf_acceleration_prediction'];w=csv.DictWriter(f,fieldnames=keys);w.writeheader()
        for cap in CAPS:
            for row in result['category_models'][cap]['holdout']:w.writerow({'cap':cap,**row})
    with (OUT/'future_forecasts.csv').open('w',newline='',encoding='utf-8') as f:
        keys=list(result['future_forecasts'][0]);w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(result['future_forecasts'])
    print('Verified:',len(rows),'rows,',len(by_symbol),'companies,',len(samples),'transitions')
    for cap in CAPS:
        z=result['category_models'][cap]
        print(cap, 'Ridge MAE pp',z['regression']['Ridge']['mae_percentage_points'],
              'RF class accuracy',z['classification']['Random Forest']['accuracy'],
              'vs baseline',z['classification']['Majority baseline']['accuracy'])
    print('Transformer:',result['pooled_transformer_comparison'])
    print('Saved:',OUT)

if __name__=='__main__':main()
