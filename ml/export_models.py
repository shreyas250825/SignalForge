#!/usr/bin/env python3
"""Reproducibly train and export SignalForge category-specific models for offline React inference.

Source is supplied quarterly_financials.csv; forecasts concern fundamental revenue growth,
not share prices. Category labels are the supplied user's classes; not independently audited.
"""
from __future__ import annotations
import csv,json,math,collections,pathlib
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.metrics import mean_absolute_error,accuracy_score

BASE=pathlib.Path(__file__).resolve().parent.parent
DATA=BASE/'public'/'data'/'quarterly_financials.csv'
EXPORT=BASE/'public'/'data'/'signalforge_models.json'
EVAL=BASE/'public'/'data'/'study_evaluation.json'
CAPS=['Large Cap','Mid Cap','Small Cap','Micro Cap']
NAMES={
'BAJFINANCE':'Bajaj Finance','LT':'Larsen & Toubro','HINDUNILVR':'Hindustan Unilever','KOTAKBANK':'Kotak Mahindra Bank',
'INFY':'Infosys','SUNPHARMA':'Sun Pharmaceutical Industries','MANKIND':'Mankind Pharma','ABCAPITAL':'Aditya Birla Capital',
'GVT&D':'GE Vernova T&D India','PAYTM':'One 97 Communications (Paytm)','HEROMOTOCO':'Hero MotoCorp','AUROPHARMA':'Aurobindo Pharma',
'GLAND':'Gland Pharma','CPPLUS':'Aditya Infotech','AEGISLOG':'Aegis Logistics','POONAWALLA':'Poonawalla Fincorp',
'SAILIFE':'Sai Life Sciences','EMCURE':'Emcure Pharmaceuticals','ERIS':'Eris Lifesciences','SHILPAMED':'Shilpa Medicare',
'PFIZER':'Pfizer India','ASTRAMICRO':'Astra Microwave Products','JUBLPHARMA':'Jubilant Pharmova','GRWRHITECH':'Garware Hi-Tech Films',
}
FEATURES=['Current revenue growth','Profit margin','Change in profit margin','Signed-log EPS change','Other income / revenue','Interest increase flag','Log revenue','Financing-profit indicator']

def fl(row,key):
    try:
        v=float(row[key]);return v if math.isfinite(v) else 0.
    except (KeyError,TypeError,ValueError):return 0.

def feature(row):
    e=fl(row,'EPS_Change_INR')
    return [fl(row,'Revenue_Growth_QoQ'),fl(row,'Profit_Margin'),fl(row,'Profit_Margin')-fl(row,'Prior_Profit_Margin'),
        math.copysign(math.log1p(abs(e)),e),fl(row,'Other_Income_to_Revenue'),fl(row,'Interest_Increase_Flag'),
        math.log1p(max(fl(row,'Revenue_INR_Cr'),0.)),float(row['Profit_Metric_Type']=='Financing Profit')]

def num(x):return float(x)

def ser_linear(model):
    sc,est=model.steps[0][1],model.steps[1][1]
    return {'kind':'linear','mean':[num(a) for a in sc.mean_], 'scale':[num(a) for a in sc.scale_],
            'coef':[num(a) for a in est.coef_.reshape(-1)],'intercept':num(est.intercept_.reshape(-1)[0]) if np.ndim(est.intercept_) else num(est.intercept_),
            'link':'sigmoid' if isinstance(est,LogisticRegression) else 'identity'}

def ser_forest(model):
    trees=[]
    for est in model.estimators_:
        t=est.tree_
        def walk(i):
            if int(t.children_left[i])<0:
                if isinstance(model,RandomForestClassifier):
                    values=np.array(t.value[i][0],dtype=float)
                    return {'v':num(values[1]/sum(values)) if sum(values) else 0.5}
                return {'v':num(t.value[i][0][0])}
            return {'f':int(t.feature[i]),'t':num(t.threshold[i]),'l':walk(int(t.children_left[i])),'r':walk(int(t.children_right[i]))}
        trees.append(walk(0))
    return {'kind':'forest','link':'probability' if isinstance(model,RandomForestClassifier) else 'identity','trees':trees,
            'n_estimators':len(trees),'max_depth':2,'min_samples_leaf':2}

def predict_js(model,x):
    x=np.asarray(x,dtype=float)
    if model['kind']=='linear':
        z=model['intercept']+sum((v-m)/s*c for v,m,s,c in zip(x,model['mean'],model['scale'],model['coef']))
        return 1/(1+math.exp(-z)) if model['link']=='sigmoid' else z
    def trav(node):
        while 'v' not in node:
            node=node['l'] if x[node['f']]<=node['t'] else node['r']
        return node['v']
    return sum(trav(tree) for tree in model['trees'])/len(model['trees'])

def train_models(tr):
    x=np.asarray([s['x'] for s in tr]); y=np.asarray([s['y'] for s in tr]);a=np.asarray([s['accel'] for s in tr]);
    return {
      'ridge':make_pipeline(StandardScaler(),Ridge(alpha=20)).fit(x,y),
      'rfReg':RandomForestRegressor(n_estimators=120,max_depth=2,min_samples_leaf=2,random_state=42,n_jobs=1).fit(x,y),
      'logistic':make_pipeline(StandardScaler(),LogisticRegression(C=.5,max_iter=1000,random_state=42)).fit(x,a),
      'rfClass':RandomForestClassifier(n_estimators=120,max_depth=2,min_samples_leaf=2,random_state=42,n_jobs=1).fit(x,a)}

def main():
    with open(DATA,encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    assert len(rows)==96
    grouped=collections.defaultdict(list)
    for row in rows:grouped[row['Symbol']].append(row)
    assert len(grouped)==24
    samples=[]; comp=[]
    for symbol,rs in grouped.items():
        rs.sort(key=lambda r:r['Quarter_End']);assert len(rs)==4
        cap=rs[0]['Market_Cap_Assigned']
        hist=[]
        for r in rs:
            hist.append({'quarter':r['Quarter_End'],'revenue':fl(r,'Revenue_INR_Cr'),'growth':fl(r,'Revenue_Growth_QoQ'),
                'margin':fl(r,'Profit_Margin'),'priorMargin':fl(r,'Prior_Profit_Margin'),'eps':fl(r,'EPS_INR'),
                'epsChange':fl(r,'EPS_Change_INR'),'interestFlag':int(fl(r,'Interest_Increase_Flag')),
                'otherIncomeRatio':fl(r,'Other_Income_to_Revenue'),'profitType':r['Profit_Metric_Type'],
                'financialScope':r['Financial_Scope'],'announcementDate':r['Announcement_Date'],'announcementTime':r['Announcement_Time_IST'],
                'financialSource':r['Financial_Source'],'announcementSource':r['Announcement_Source'],
                'timestampStatus':r['Timestamp_Status'],'features':feature(r)})
        comp.append({'symbol':symbol,'name':NAMES.get(symbol,symbol),'cap':cap,'history':hist})
        for i in range(3):
            curr,nxt=rs[i],rs[i+1]; y=fl(nxt,'Revenue_Growth_QoQ')
            samples.append({'symbol':symbol,'cap':cap,'x':feature(curr),'y':y,
                            'accel':int(y>fl(curr,'Revenue_Growth_QoQ')),
                            'sourceQuarter':curr['Quarter_End'],'targetQuarter':nxt['Quarter_End'],
                            'currentGrowth':fl(curr,'Revenue_Growth_QoQ')})
    assert len(samples)==72
    evaluation=json.loads(EVAL.read_text())
    out={'meta':{'app':'SignalForge AI / Financial Future Lab','version':'3.1','caps':CAPS,'featureNames':FEATURES,
                 'companies':24,'quarters':4,'financialRows':96,'labeledTransitions':72,'trainRowsPerCap':12,'testRowsPerCap':6,
                 'holdoutTargetQuarter':'2026-09-30','forecastTargetQuarter':'2026-12-31',
                 'caution':'Input financial figures originate from the user-collected dataset and are not individually audited against exchange filings.',
                 'sources':['https://www.screener.in/','https://www.nseindia.com/'],
                 'targetRegression':'next-quarter quarter-on-quarter revenue growth, fraction (displayed in %)',
                 'targetClassification':'accelerating (next growth > current growth), else nonaccelerating',
                 'financeWarning':'Bank/finance metrics are not directly comparable with industrial OPM; source mixed standalone/consolidated.'},
         'companies':comp,'categories':{},'transformer':evaluation.get('pooled_transformer_comparison')}
    audit=[]
    for cap in CAPS:
        ss=[s for s in samples if s['cap']==cap];train=[s for s in ss if s['targetQuarter']<'2026-09-30'];test=[s for s in ss if s['targetQuarter']=='2026-09-30']
        assert len(train)==12 and len(test)==6
        fit_hold=train_models(train);fit_all=train_models(ss)
        ser_hold={k:ser_linear(v) if k in ['ridge','logistic'] else ser_forest(v) for k,v in fit_hold.items()}
        ser_all={k:ser_linear(v) if k in ['ridge','logistic'] else ser_forest(v) for k,v in fit_all.items()}
        historical=[]
        for s in test:
            x=s['x']; ys={k:predict_js(v,x) for k,v in ser_hold.items()};
            historical.append({'symbol':s['symbol'],'sourceQuarter':s['sourceQuarter'],'targetQuarter':s['targetQuarter'],
                'currentGrowth':s['currentGrowth'],'actualGrowth':s['y'],'actualAcceleration':s['accel'],
                'inputs':x,'pred':ys,'persistence':s['currentGrowth']})
            assert abs(ys['ridge']-float(fit_hold['ridge'].predict([x])[0]))<1e-9
            assert abs(ys['rfReg']-float(fit_hold['rfReg'].predict([x])[0]))<1e-9
            assert abs(ys['logistic']-float(fit_hold['logistic'].predict_proba([x])[0,1]))<1e-9
            assert abs(ys['rfClass']-float(fit_hold['rfClass'].predict_proba([x])[0,1]))<1e-9
        for s in historical:
            original=next(r for r in evaluation['category_models'][cap]['holdout'] if r['symbol']==s['symbol'])
            assert abs(s['pred']['ridge']*100-original['ridge_prediction_pct'])<0.0006,(cap,s['symbol'],'ridge')
            assert abs(s['pred']['rfReg']*100-original['rf_prediction_pct'])<0.0006,(cap,s['symbol'],'forest')
            assert int(s['pred']['logistic']>=.5)==original['logit_prediction']
            assert int(s['pred']['rfClass']>=.5)==original['rf_acceleration_prediction']
        forecasts=[]
        for c in comp:
            if c['cap']!=cap:continue
            x=c['history'][-1]['features'];ys={k:predict_js(v,x) for k,v in ser_all.items()}
            forecasts.append({'symbol':c['symbol'],'sourceQuarter':'2026-09-30','targetQuarter':'2026-12-31','pred':ys})
            original=next(r for r in evaluation['future_forecasts'] if r['symbol']==c['symbol'])
            assert abs(ys['ridge']*100-original['forecast_growth_pct'])<0.0006,(cap,c['symbol'],'future')
            assert abs(ys['logistic']-original['acceleration_probability'])<0.00006
        vals=np.array([s['pred']['ridge']-s['actualGrowth'] for s in historical])
        out['categories'][cap]={'metrics':evaluation['category_models'][cap],
            'holdoutModels':ser_hold,'refitModels':ser_all,'historical':historical,'future':forecasts,
            'ridgeErrorsPP':[round(float(a)*100,4) for a in vals],
            'holdoutAbsoluteErrorsPP':[round(float(abs(a))*100,4) for a in vals],
            'trainRange':['2025-12-31','2026-03-31'],'holdoutSource':'2026-06-30','holdoutTarget':'2026-09-30'}
        audit.append((cap,[abs(s['pred']['ridge']-s['actualGrowth'])*100 for s in historical]))
    EXPORT.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    print(f'Wrote {EXPORT} ({EXPORT.stat().st_size:,} bytes)')
    for cap,err in audit:print(cap,'holdout MAE',round(float(np.mean(err)),4),'pp; samples',len(err))
    print('JS portable-export predictions match all archived rounded predictions and python models.')

if __name__=='__main__':main()
