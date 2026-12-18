"""SQLite persistence for the local offline open-house application."""
from __future__ import annotations
import json
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = Path(os.getenv('SIGNALFORGE_DB_PATH', str(ROOT / 'database' / 'signalforge.sqlite3')))
EXPORT_PATH = ROOT / 'backend' / 'data' / 'models_export.json'
SCHEMA_PATH = ROOT / 'database' / 'schema.sql'

@contextmanager
def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(str(DB_PATH), timeout=20)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    try:
        yield db
        db.commit()
    finally:
        db.close()

def init_db():
    with connect() as db:
        db.executescript(SCHEMA_PATH.read_text(encoding='utf-8'))
        count = db.execute('SELECT COUNT(*) FROM companies').fetchone()[0]
        if count:
            return count
        exports = json.loads(EXPORT_PATH.read_text(encoding='utf-8'))
        for co in exports['companies']:
            db.execute('INSERT INTO companies (symbol,name,cap) VALUES (?,?,?)',(co['symbol'],co['name'],co['cap']))
            for q in co['history']:
                db.execute('''INSERT INTO financial_quarters (symbol,quarter,revenue,growth,margin,eps,financial_source,announcement_date,source_payload_json)
                  VALUES (?,?,?,?,?,?,?,?,?)''', (co['symbol'],q['quarter'],q.get('revenue'),q.get('growth'),q.get('margin'),q.get('eps'),q.get('financialSource'),q.get('announcementDate'),json.dumps(q,allow_nan=False)))
        for cap, segment in exports['categories'].items():
            db.execute('INSERT INTO segment_models VALUES (?,?)',(cap,json.dumps(segment,allow_nan=False)))
            for hold in segment['historical']:
                db.execute('INSERT INTO holdout_cases VALUES (?,?)',(hold['symbol'],json.dumps(hold,allow_nan=False)))
            for forecast in segment['future']:
                db.execute('INSERT INTO future_forecasts VALUES (?,?)',(forecast['symbol'],json.dumps(forecast,allow_nan=False)))
        return len(exports['companies'])

def company_rows(cap=None):
    with connect() as db:
        if cap:
            rows=db.execute('SELECT * FROM companies WHERE cap=? ORDER BY name',(cap,)).fetchall()
        else:
            rows=db.execute('SELECT * FROM companies ORDER BY cap,name').fetchall()
    return [dict(r) for r in rows]

def get_company(symbol):
    with connect() as db:
        co=db.execute('SELECT * FROM companies WHERE symbol=?',(symbol,)).fetchone()
        if not co:return None
        rows=db.execute('SELECT source_payload_json FROM financial_quarters WHERE symbol=? ORDER BY quarter',(symbol,)).fetchall()
        return {'symbol':co['symbol'],'name':co['name'],'cap':co['cap'],'history':[json.loads(r['source_payload_json']) for r in rows]}

def get_segment(cap):
    with connect() as db:
        r=db.execute('SELECT payload_json FROM segment_models WHERE cap=?',(cap,)).fetchone()
    return json.loads(r['payload_json']) if r else None

def get_holdout(symbol):
    with connect() as db:
        r=db.execute('SELECT payload_json FROM holdout_cases WHERE symbol=?',(symbol,)).fetchone()
    return json.loads(r['payload_json']) if r else None

def get_future(symbol):
    with connect() as db:
        r=db.execute('SELECT payload_json FROM future_forecasts WHERE symbol=?',(symbol,)).fetchone()
    return json.loads(r['payload_json']) if r else None

def get_bootstrap():
    # The DB owns the company and quarter records served to the frontend.
    meta_exports=json.loads(EXPORT_PATH.read_text(encoding='utf-8'))
    all_co=company_rows()
    companies=[get_company(row['symbol']) for row in all_co]
    cats={cap:get_segment(cap) for cap in meta_exports['meta']['caps']}
    return {'meta':meta_exports['meta'],'companies':companies,'categories':cats,'transformer':meta_exports['transformer']}

def save_experiment(symbol,cap,features,predictions,reliability):
    with connect() as db:
        cur=db.execute('''INSERT INTO experiments(symbol,cap,feature_vector_json,predictions_json,reliability_json)
          VALUES(?,?,?,?,?)''',(symbol,cap,json.dumps(features),json.dumps(predictions),json.dumps(reliability)))
        return cur.lastrowid

def recent_experiments(limit=20):
    with connect() as db:
        rows=db.execute('SELECT * FROM experiments ORDER BY id DESC LIMIT ?', (limit,)).fetchall()
    return [{**dict(r),'features':json.loads(r['feature_vector_json']),'predictions':json.loads(r['predictions_json']),'reliability':json.loads(r['reliability_json'])} for r in rows]
