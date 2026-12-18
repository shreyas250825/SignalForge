"""Pure-Python inference from verified, exported sklearn model parameters.
This reproduces the original React model evaluation without requiring sklearn at runtime.
"""
from __future__ import annotations
import math
from .database import get_segment, get_company


def predict(model, features):
    if model.get('kind')=='linear':
        val=float(model['intercept'])
        for value,coef,mean,scale in zip(features,model['coef'],model['mean'],model['scale']):
            val+=(value-mean)/(scale or 1)*coef
        if model.get('link')=='sigmoid':
            return 1/(1+math.exp(-max(-50,min(50,val))))
        return val
    outcomes=[]
    for tree in model['trees']:
        node=tree
        for _ in range(100):
            if 'v' in node:
                outcomes.append(float(node['v']))
                break
            node=node['l'] if features[node['f']]<=node['t'] else node['r']
        else:
            raise ValueError('Malformed tree structure')
    return sum(outcomes)/len(outcomes)


def infer(symbol,features=None):
    company=get_company(symbol)
    if not company:
        raise KeyError('Unknown company symbol')
    cap=company['cap']; segment=get_segment(cap)
    last=company['history'][-1]
    vector=list(last['features']) if features is None else features
    if len(vector)!=len(last['features']) or any(not isinstance(v,(int,float)) or not math.isfinite(v) or abs(v)>1e6 for v in vector):
        raise ValueError('Supply exactly eight finite numeric features')
    models=segment['refitModels']
    preds={k:predict(model,vector) for k,model in models.items()}
    ridge=models['ridge']
    contributions=[{'name':name,'percentage_points':coef*((v-mean)/(scale or 1))*100} for name,coef,v,mean,scale in zip(
        ['Current revenue growth','Profit margin','Change in profit margin','Signed-log EPS change','Other income / revenue','Interest increase flag','Log revenue','Financing-profit indicator'],
        ridge['coef'],vector,ridge['mean'],ridge['scale'])]
    outliers=sum(1 for v,m,s in zip(vector,ridge['mean'],ridge['scale']) if abs((v-m)/(s or 1))>2.5)
    reliability={'outside_training_range_count':outliers,'label':'Elevated extrapolation' if outliers>=2 else 'Some extrapolation' if outliers else 'Within training feature ranges','holdout_ridge_mae_pp':segment['metrics']['regression']['Ridge']['mae_percentage_points'],'holdout_n':6,'warning':'Training sample is small. This is not a calibrated confidence interval.'}
    return {'symbol':symbol,'company':company['name'],'cap':cap,'features':vector,'predictions':preds,
     'growth_percent':{'ridge':preds['ridge']*100,'rfReg':preds['rfReg']*100},
     'acceleration_probability_percent':{'logistic':preds['logistic']*100,'rfClass':preds['rfClass']*100},
     'ridge_contributions':sorted(contributions,key=lambda x:-abs(x['percentage_points'])),
     'ridge_intercept_percentage_points':ridge['intercept']*100,'reliability':reliability,'forecast_target_quarter':'2026-12-31',
     'disclaimer':'Research-only next-quarter financial forecast; not a stock-price prediction or investment recommendation.'}
