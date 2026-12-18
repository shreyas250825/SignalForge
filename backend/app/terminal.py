"""Original historical OHLCV and sourced quarterly financial series for SignalForge PRO.
Uses the uploaded executed research dataset; does not fabricate market ticks.
"""
from __future__ import annotations
from pathlib import Path
import csv, json, sqlite3, math
from datetime import datetime
from fastapi import APIRouter, HTTPException
from .database import connect, ROOT
from .showcase import ROSTER, EVENT

router=APIRouter(prefix='/api/terminal',tags=['Trading Terminal • Historical Research'])
DATA_DIR=ROOT/'database'


def init_terminal_db():
    with connect() as db:
        db.executescript('''
        CREATE TABLE IF NOT EXISTS historical_ohlcv(
            symbol TEXT NOT NULL, date TEXT NOT NULL, open REAL, high REAL, low REAL,
            close REAL, volume REAL, PRIMARY KEY (symbol,date));
        CREATE INDEX IF NOT EXISTS ix_hist_symbol_date ON historical_ohlcv(symbol,date);
        CREATE TABLE IF NOT EXISTS historical_fundamentals(
            symbol TEXT NOT NULL, quarter TEXT NOT NULL, company TEXT, cap TEXT,
            sector TEXT, revenue REAL, operating_profit REAL, pat REAL, eps REAL,
            source TEXT, financial_scope TEXT, PRIMARY KEY(symbol,quarter));
        CREATE TABLE IF NOT EXISTS paper_trades(
            id INTEGER PRIMARY KEY AUTOINCREMENT, time TEXT DEFAULT CURRENT_TIMESTAMP,
            symbol TEXT NOT NULL, buy_date TEXT NOT NULL, sell_date TEXT NOT NULL,
            price_start REAL NOT NULL, price_end REAL NOT NULL, direction TEXT NOT NULL,
            return_pct REAL NOT NULL);
        ''')
        if db.execute('SELECT count(*) FROM historical_ohlcv').fetchone()[0]==0:
            rows=[]
            for p in sorted((DATA_DIR/'ohlcv').glob('ohlcv_*.csv')):
                symbol=p.stem.replace('ohlcv_','')
                with p.open('r',encoding='utf-8-sig') as f:
                    for item in csv.DictReader(f):
                        try:
                            a=[float(item[k]) for k in ('Open','High','Low','Close','Volume')]
                            if any(not math.isfinite(v) for v in a) or min(a[:4])<=0 or a[4]<0:continue
                            rows.append((symbol,item['Date'][:10],*a))
                        except (ValueError,TypeError,KeyError):continue
            db.executemany('INSERT OR IGNORE INTO historical_ohlcv VALUES (?,?,?,?,?,?,?)',rows)
        if db.execute('SELECT count(*) FROM historical_fundamentals').fetchone()[0]==0:
            rows=[]
            f=DATA_DIR/'source_set11_financials.csv'
            with f.open('r',encoding='utf-8-sig') as fh:
                for item in csv.DictReader(fh):
                    def num(k):
                        try:return float(item[k]) if item[k] and item[k].lower()!='nan' else None
                        except: return None
                    rows.append((item['NSE_Symbol'],item['Quarter_End'][:10],item['Company'],item['Assigned_Cap'],item['Sector'],num('Sales_INR_Cr'),num('EBITDA_INR_Cr'),num('PAT_INR_Cr'),num('EPS_INR'),item.get('Fundamental_Source_URL',''),item.get('Financial_Scope','')))
            db.executemany('INSERT OR IGNORE INTO historical_fundamentals VALUES (?,?,?,?,?,?,?,?,?,?,?)',rows)


def _rows_dict(cursor):return [dict(x) for x in cursor.fetchall()]

def _last_metrics(seq):
    if not seq:return {}
    last=seq[-1];close=last['close']
    def change(n):return (close/seq[-n-1]['close']-1)*100 if len(seq)>n and seq[-n-1]['close']>0 else None
    past252=seq[max(0,len(seq)-252):];close52=[r['close'] for r in past252]
    return {'last':close,'as_of':last['date'],'prev_close':seq[-2]['close'] if len(seq)>1 else None,
            'day_change_pct':change(1),'one_month_pct':change(21),'three_month_pct':change(63),
            'one_year_pct':change(252),'high_52w':max(r['high'] for r in past252),'low_52w':min(r['low'] for r in past252),
            'last_volume':last['volume'],'sessions':len(seq)}

@router.get('/overview')
def overview():
    init_terminal_db()
    with connect() as db:
        ps=db.execute('SELECT symbol, count(*) as n FROM historical_ohlcv GROUP BY symbol').fetchall()
        quotes={}
        for x in ps:
            z=_rows_dict(db.execute('SELECT date,open,high,low,close,volume FROM historical_ohlcv WHERE symbol=? ORDER BY date',(x['symbol'],)))
            quotes[x['symbol']]=_last_metrics(z)
        fs=db.execute('SELECT symbol,count(*) as n FROM historical_fundamentals GROUP BY symbol').fetchall()
        fcounts={r['symbol']:r['n'] for r in fs}
        totals={'price_series':len(ps),'daily_candles':db.execute('SELECT count(*) FROM historical_ohlcv').fetchone()[0],
                'sourced_quarters':db.execute('SELECT count(*) FROM historical_fundamentals').fetchone()[0],
                'all_companies':len(ROSTER),'event_research_windows':233,'event_holdout_cases':len(EVENT['events']),
                'forecasting_companies':24}
    return {'companies':[{**r,'price':quotes.get(r['symbol']),'fundamental_quarters':fcounts.get(r['symbol'],0)} for r in ROSTER],
            'stats':totals,'source':'Uploaded executed Colab research data: Yahoo Finance historical OHLCV, not live exchange feed.',
            'as_of':'2026-12-16','model_selection':EVENT['meta']['model_selection']}

@router.get('/prices/{symbol}')
def prices(symbol:str):
    symbol=symbol.upper();init_terminal_db()
    with connect() as db:
        d=_rows_dict(db.execute('SELECT date,open,high,low,close,volume FROM historical_ohlcv WHERE symbol=? ORDER BY date',(symbol,)))
    if not d:raise HTTPException(404,detail=f'No historical OHLCV saved for {symbol}; chart unavailable rather than estimated.')
    # Compute indicators across the FULL history, before frontend applies a range filter.
    gains=[];losses=[];prev=None
    for i,row in enumerate(d):
        c=row['close']; prev=row['close'] if i==0 else prev
        if i:delta=c-d[i-1]['close'];gains.append(max(0,delta));losses.append(max(0,-delta))
        row['sma20']=round(sum(r['close'] for r in d[max(0,i-19):i+1])/min(i+1,20),3) if i>=19 else None
        row['sma50']=round(sum(r['close'] for r in d[i-49:i+1])/50,3) if i>=49 else None
        if i>=14:
            up=sum(gains[-14:])/14;down=sum(losses[-14:])/14
            row['rsi14']=round(100-(100/(1+up/down)),2) if down else (100 if up else 50)
        else:row['rsi14']=None
    ev=[{'id':e['id'],'date':e['reaction_date'],'quarter':e['quarter'],'actual_return_pct':e['actual_return_pct']} for e in EVENT['events'] if e['symbol']==symbol]
    return {'symbol':symbol,'ohlcv':d,'metrics':_last_metrics(d),'events':ev,
            'currency':'INR','source':'Yahoo Finance historical daily OHLCV preserved from executed Colab outputs; snapshot not a live quote.',
            'adjustment':'Uses source-download OHLC series; corporate-action conventions depend on source.'}

@router.get('/financials/{symbol}')
def financials(symbol:str):
    symbol=symbol.upper(); init_terminal_db()
    with connect() as db:
        d=_rows_dict(db.execute('SELECT * FROM historical_fundamentals WHERE symbol=? ORDER BY quarter',(symbol,)))
    for i,r in enumerate(d):
        prev=d[i-4] if i>=4 else None
        prior=d[i-1] if i>=1 else None
        r['revenue_yoy_pct']=(r['revenue']/prev['revenue']-1)*100 if prev and r['revenue'] is not None and prev['revenue'] and prev['revenue']>0 else None
        r['revenue_qoq_pct']=(r['revenue']/prior['revenue']-1)*100 if prior and r['revenue'] is not None and prior['revenue'] and prior['revenue']>0 else None
        r['pat_yoy_pct']=(r['pat']-prev['pat'])/abs(prev['pat'])*100 if prev and r['pat'] is not None and prev['pat'] and prev['pat']!=0 else None
        r['opm_pct']=(r['operating_profit']/r['revenue'])*100 if r['revenue'] and r['operating_profit'] is not None else None
    return {'symbol':symbol,'quarters':d,'reported_records':len(d),'yoy_observations':sum(r['revenue_yoy_pct'] is not None for r in d),
        'source':'Consolidated Screener financial observations in supplied Set 11 workbook; incomplete outside sourced companies.',
        'note':'Year-over-year means same quarter one year earlier (four quarters back), not quarter-over-quarter.'}

@router.get('/model-evidence')
def model_evidence():
    return {'meta':EVENT['meta'],'regression':EVENT['regression_metrics'],'classification':EVENT['classification_metrics'],
       'cases':[{'id':c['id'],'symbol':c['symbol'],'quarter':c['quarter'],'actual':c['actual_return_pct'],
                 'predictions':c['predictions'],'class_predictions':c['classification_predictions']} for c in EVENT['events']],
       'research_note':'Historical test outcomes. Filing identity based on NSE archive metadata; original PDFs not fully independently reviewed.'}

@router.get('/paper-trades')
def past_trades():
    with connect() as db:
        return _rows_dict(db.execute('SELECT * FROM paper_trades ORDER BY id DESC LIMIT 25'))

from pydantic import BaseModel,Field
class TradeRequest(BaseModel):
    symbol:str=Field(min_length=1,max_length=25)
    start_date:str
    end_date:str
    direction:str=Field(pattern='^(long|short)$')

@router.post('/paper-trades')
def save_paper_trade(req:TradeRequest):
    if req.end_date<=req.start_date:raise HTTPException(422,'Exit must be after entry')
    with connect() as db:
        a=db.execute('SELECT date,close FROM historical_ohlcv WHERE symbol=? AND date>=? ORDER BY date LIMIT 1',(req.symbol,req.start_date)).fetchone()
        b=db.execute('SELECT date,close FROM historical_ohlcv WHERE symbol=? AND date>=? ORDER BY date LIMIT 1',(req.symbol,req.end_date)).fetchone()
        if not a or not b or b['date']<=a['date']:raise HTTPException(422,'Historical sessions not available')
        gross=(b['close']/a['close']-1)*100*(1 if req.direction=='long' else -1)
        result={'symbol':req.symbol,'buy_date':a['date'],'sell_date':b['date'],'price_start':a['close'],'price_end':b['close'],
                'direction':req.direction,'return_pct':gross,'type':'Illustrative historical close-to-close paper trade; no slippage, taxes, or fees'}
        db.execute('INSERT INTO paper_trades(symbol,buy_date,sell_date,price_start,price_end,direction,return_pct) VALUES (?,?,?,?,?,?,?)',
                   (req.symbol,a['date'],b['date'],a['close'],b['close'],req.direction,gross))
    return result
