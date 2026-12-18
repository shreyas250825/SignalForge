"""Educational exhibition endpoints.
All numerical ML outputs originate from fitted models or held-out results.
No invented equities, fake prices, or personal visitor information.
"""
from __future__ import annotations
from pathlib import Path
import json
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from .database import ROOT, connect
from .ollama import status as ollama_status, ask as ollama_ask, ask_coach as ollama_ask_coach
import asyncio

router=APIRouter(prefix='/api/play', tags=['Open House Playground'])
DATA=ROOT/'backend'/'data'
ROSTER=json.loads((DATA/'roster.json').read_text(encoding='utf-8'))
EVENT=json.loads((DATA/'event_challenges.json').read_text(encoding='utf-8'))
INDEX={case['id']:case for case in EVENT['events']}

class ScoreRecord(BaseModel):
    track: str = Field(pattern='^(growth|earnings|quiz)$')
    winner: str = Field(pattern='^(human|ai|tie|completed)$')
    human_error: float | None = Field(default=None,ge=0,le=500)
    ai_error: float | None = Field(default=None,ge=0,le=500)

class CoachRequest(BaseModel):
    question: str = Field(min_length=3,max_length=700)
    context: dict = Field(default_factory=dict)


def _init_exhibit_db():
    with connect() as db:
        db.execute('''CREATE TABLE IF NOT EXISTS audience_rounds (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          created_at TEXT DEFAULT CURRENT_TIMESTAMP,
          track TEXT NOT NULL, winner TEXT NOT NULL,
          human_error REAL, ai_error REAL)''')
        db.execute('''CREATE TABLE IF NOT EXISTS company_roster (
          symbol TEXT NOT NULL, dataset TEXT NOT NULL, name TEXT NOT NULL,
          cap TEXT NOT NULL, sector TEXT, track TEXT, payload_json TEXT NOT NULL,
          PRIMARY KEY(symbol,dataset))''')
        db.execute('''CREATE TABLE IF NOT EXISTS earnings_events (
          event_id TEXT PRIMARY KEY, symbol TEXT, reaction_date TEXT,
          actual_return_pct REAL, evidence_status TEXT, payload_json TEXT NOT NULL)''')
        if not db.execute('SELECT 1 FROM company_roster LIMIT 1').fetchone():
            db.executemany('''INSERT INTO company_roster VALUES (?,?,?,?,?,?,?)''',
              [(c['symbol'],c['dataset'],c['name'],c['cap'],c['sector'],c['model_track'],json.dumps(c)) for c in ROSTER])
        if not db.execute('SELECT 1 FROM earnings_events LIMIT 1').fetchone():
            db.executemany('''INSERT INTO earnings_events VALUES (?,?,?,?,?,?)''',
              [(x['id'],x['symbol'],x['reaction_date'],x['actual_return_pct'],x['status'],json.dumps(x)) for x in EVENT['events']])

@router.get('/overview')
def overview():
    """Only safe, public challenge hints; real heldout returns stay behind reveal endpoint."""
    _init_exhibit_db()
    events=[]
    for ev in EVENT['events']:
        events.append({k: ev.get(k) for k in ('id','company','symbol','cap','sector','quarter','reaction_date','pre_return_pct','relative_volume','silent_days','reported_prior_growth','predictions','classification_predictions','status')})
    return {
      'roster':ROSTER,
      'events':events,
      'event_meta':EVENT['meta'],
      'event_regression_metrics':EVENT['regression_metrics'],
      'event_classification_metrics':EVENT['classification_metrics'],
      'roster_count':len(ROSTER),
      'verified_trained_growth':24,
      'market_reaction_companies':len(set(ev['symbol'] for ev in EVENT['events'])),
      'event_holdout_count':len(events),
      'scoreboard':scoreboard(),
    }

@router.post('/events/{event_id}/reveal')
def reveal_event(event_id:str):
    row=INDEX.get(event_id)
    if not row:raise HTTPException(404,'No historical event with this ID')
    return {
      'id':row['id'],
      'actual_return_pct':row['actual_return_pct'],
      'model_selection':EVENT['meta']['model_selection'],
      'status':row['status'],
      'academic_context':'Historical return outcome; based on exchange archive metadata and secondary historical price data. Original disclosure PDF not always audited.'
    }

@router.get('/scoreboard')
def scoreboard():
    _init_exhibit_db()
    with connect() as db:
        rows=db.execute('SELECT track,winner,COUNT(*) as n FROM audience_rounds GROUP BY track,winner').fetchall()
    scores={'total':0,'human':0,'ai':0,'tie':0,'completed_quizzes':0}
    for item in rows:
        track=item['track'];key=item['winner'];count=int(item['n']);scores['total']+=count
        if track=='quiz':scores['completed_quizzes']+=count
        elif key in scores:scores[key]+=count
    return scores

@router.get('/database-stats')
def database_stats():
    _init_exhibit_db()
    with connect() as db:
        return {'roster_companies':db.execute('SELECT COUNT(*) FROM company_roster').fetchone()[0],
                'earnings_holdout_events':db.execute('SELECT COUNT(*) FROM earnings_events').fetchone()[0],
                'trained_growth_companies':db.execute('SELECT COUNT(*) FROM companies').fetchone()[0],
                'anonymous_game_rounds':db.execute('SELECT COUNT(*) FROM audience_rounds').fetchone()[0]}

@router.post('/rounds')
def save_round(payload:ScoreRecord):
    _init_exhibit_db()
    with connect() as db:
        cur=db.execute('INSERT INTO audience_rounds (track,winner,human_error,ai_error) VALUES (?,?,?,?)',(
        payload.track,payload.winner,payload.human_error,payload.ai_error))
        _id=cur.lastrowid
    return {'saved':True,'id':_id,'scoreboard':scoreboard(),'personal_data_stored':False}

# Short, deterministic backup makes all lessons work without Ollama.
BACKGROUND={
 'revenue':('Revenue is all the money a business earns from sales BEFORE paying its bills. Imagine your lemonade stand sells 100 cups at ₹20: revenue is ₹2,000.',
            'Profit is what remains after the lemons, sugar, paper cups and other costs.'),
 'profit':('Profit is what is left after the company pays its expenses. If you sell ₹2,000 of lemonade but costs are ₹1,300, profit is ₹700.',
           'That is why big sales do not always mean a successful business.'),
 'market cap':('Market capitalization is a company-size estimate: share price × number of shares. In this project the category names come from the assigned classroom lists, not a live ranking.',
               'A larger cap does not automatically mean a better investment.'),
 'model':('A machine-learning model learns patterns from examples. It is like solving practice questions before an exam and then testing yourself on questions you have never seen.',
          'The score on unseen questions matters more than your score on the practice set.'),
 'overfit':('Overfitting means a model memorizes the practice questions but performs poorly on new ones. Think of remembering a mock test answer key instead of understanding the topic.',
            'Our experiments reserve later quarters for testing to reduce this mistake.'),
 'transformer':('A Transformer is a neural-network architecture designed to learn relationships among input elements, often used with sequences such as text or time series.',
                'Our small experimental Transformer did not outperform simple baselines consistently; deep learning is not always better.'),
 'stock':('A stock is a small ownership share in a company. Its market price changes as buyers and sellers update their expectations.',
          'A company can report growth and still have a falling stock price if investors expected even more.'),
 'confidence':('An AI forecast is not a guarantee. Small datasets and surprises make the real world unpredictable. A good scientific display shows both errors and successes.',
               'We report actual historical test errors and tell you when data are incomplete.'),
}

def explain_offline(q):
    q=q.lower()
    if 'revenue' in q or 'sales' in q: return BACKGROUND['revenue']
    if 'profit' in q or 'earnings' in q: return BACKGROUND['profit']
    if 'big company' in q or 'cap' in q: return BACKGROUND['market cap']
    if 'overfit' in q or 'memor' in q: return BACKGROUND['overfit']
    if 'transformer' in q or 'attention' in q: return BACKGROUND['transformer']
    if 'stock' in q or 'share' in q or 'buy' in q: return BACKGROUND['stock']
    if 'trust' in q or 'accur' in q or 'confidence' in q: return BACKGROUND['confidence']
    return BACKGROUND['model']

@router.post('/coach')
async def coach(payload:CoachRequest):
    try:
        info=await asyncio.to_thread(ollama_status)
        if info.get('connected') and info.get('models'):
            result=await asyncio.wait_for(
                asyncio.to_thread(ollama_ask_coach, payload.question, ''),
                timeout=60)
            if isinstance(result,dict) and result.get('answer'):
                return {'answer':result['answer'],'source':'ollama','model':result.get('model','local LLM')}
    except Exception:
        pass
    response,tip=explain_offline(payload.question)
    return {'answer':response+'\n\n'+tip,'source':'offline educational explainer','model':None}
