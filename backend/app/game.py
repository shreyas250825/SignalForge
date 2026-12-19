"""SignalForge PRO 7.0 — Beat the AI game backend.
Handles game sessions, scoring, and grounded Ollama Q&A for the interactive experience.
"""
from __future__ import annotations
import asyncio
import csv
import json
import sqlite3
from pathlib import Path
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from .database import connect, ROOT
from .ollama import status as ollama_status, ask_coach

router = APIRouter(prefix='/api/game', tags=['Beat the AI — Game Engine'])

DATA = ROOT / 'backend' / 'data'
_ROSTER = json.loads((DATA / 'roster.json').read_text(encoding='utf-8'))
_EVENTS = json.loads((DATA / 'event_challenges.json').read_text(encoding='utf-8'))
_EVENT_INDEX = {e['id']: e for e in _EVENTS['events']}

# ── Load assignment financials (from full Excel dataset) ─────────────────────
def _load_assignment_financials():
    """Load the comprehensive financial lookup built from the assignment Excel."""
    json_path = DATA / 'assignment_financials.json'
    if not json_path.exists():
        return {}
    try:
        return json.loads(json_path.read_text(encoding='utf-8'))
    except Exception:
        return {}

_ASSIGN_FINS = _load_assignment_financials()
def _load_prior_financials():
    """
    For each game event, find the PRIOR quarter's financials from historical_fundamentals
    and compute YoY growth (same quarter prior year).
    Falls back to ML CSV for companies not in the DB.
    """
    result = {}

    # 1. Compute from historical_fundamentals DB table
    try:
        from .database import connect
        with connect() as db:
            rows = db.execute(
                'SELECT symbol, quarter, revenue, operating_profit, pat, eps '
                'FROM historical_fundamentals ORDER BY symbol, quarter'
            ).fetchall()
        # Build per-symbol timeline
        from collections import defaultdict
        timeline = defaultdict(list)
        for r in rows:
            timeline[r['symbol']].append(dict(r))

        for ev in _EVENTS['events']:
            sym = ev['symbol']
            eq  = ev['quarter']           # e.g. "2026-06-30"
            if sym not in timeline:
                continue
            quarters = timeline[sym]
            # Find the quarter immediately BEFORE the event quarter
            before = [q for q in quarters if q['quarter'] < eq]
            if not before:
                continue
            prev_q = before[-1]           # most recent quarter before event
            # Find same quarter one year earlier for YoY
            prev_q_date = prev_q['quarter']  # e.g. "2026-03-31"
            yoy_q_date  = str(int(prev_q_date[:4]) - 1) + prev_q_date[4:]  # one year back
            yoy_q_list  = [q for q in quarters if q['quarter'] == yoy_q_date]

            fins = {
                'prev_revenue':          prev_q.get('revenue'),
                'prev_pat':              prev_q.get('pat'),
                'prev_eps':              prev_q.get('eps'),
                'prev_opm':              round(prev_q['operating_profit'] / prev_q['revenue'] * 100, 1)
                                         if prev_q.get('revenue') and prev_q.get('operating_profit') else None,
                'prev_quarter':          prev_q_date,
                'lag_sales_yoy':         None,
                'lag_ebitda_yoy':        None,
                'lag_pat_yoy':           None,
                'swing_pre':             None,
            }
            if yoy_q_list:
                yq = yoy_q_list[0]
                def pct_chg(new, old):
                    if new is None or old is None or old == 0:
                        return None
                    return round((new - old) / abs(old) * 100, 1)
                fins['lag_sales_yoy']  = pct_chg(prev_q.get('revenue'),           yq.get('revenue'))
                fins['lag_ebitda_yoy'] = pct_chg(prev_q.get('operating_profit'),  yq.get('operating_profit'))
                fins['lag_pat_yoy']    = pct_chg(prev_q.get('pat'),               yq.get('pat'))
            result[ev['id']] = fins
    except Exception:
        pass

    # 2. Fill gaps from ML CSV for companies not in DB
    csv_path = ROOT / 'backend' / 'data' / 'kaashvi_event_ml_ready.csv'
    if csv_path.exists():
        import csv as _csv
        try:
            with csv_path.open('r', encoding='utf-8-sig') as f:
                for row in _csv.DictReader(f):
                    rid = row.get('Record_ID', '').strip()
                    if not rid or rid in result:
                        continue
                    def _safe(k):
                        try:
                            v = row.get(k, '')
                            return round(float(v) * 100, 1) if v and v.strip() else None
                        except Exception:
                            return None
                    sales = _safe('Lag_Sales_YoY')
                    ebitda = _safe('Lag_EBITDA_YoY')
                    pat = _safe('Lag_PAT_YoY')
                    if any(x is not None for x in [sales, ebitda, pat]):
                        result[rid] = {
                            'lag_sales_yoy': sales,
                            'lag_ebitda_yoy': ebitda,
                            'lag_pat_yoy': pat,
                            'swing_pre': None,
                            'prev_revenue': None, 'prev_pat': None,
                            'prev_eps': None, 'prev_opm': None, 'prev_quarter': None,
                        }
        except Exception:
            pass

    return result

_PRIOR_FINS = _load_prior_financials()

# ── DB bootstrap ────────────────────────────────────────────────────────────

def _init_game_db():
    with connect() as db:
        db.executescript('''
        CREATE TABLE IF NOT EXISTS game_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            visitor_name TEXT DEFAULT 'Anonymous',
            mode TEXT DEFAULT 'student'
        );
        CREATE TABLE IF NOT EXISTS game_rounds (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER REFERENCES game_sessions(id),
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            event_id TEXT NOT NULL,
            symbol TEXT NOT NULL,
            human_direction TEXT,
            human_pct REAL,
            ai_direction TEXT,
            ai_pct REAL,
            actual_pct REAL NOT NULL,
            winner TEXT NOT NULL,
            human_err REAL,
            ai_err REAL,
            streak INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS daily_scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            visitor_tag TEXT DEFAULT 'Anonymous',
            total_rounds INTEGER DEFAULT 0,
            human_wins INTEGER DEFAULT 0,
            ai_wins INTEGER DEFAULT 0,
            ties INTEGER DEFAULT 0,
            best_streak INTEGER DEFAULT 0,
            score INTEGER DEFAULT 0
        );
        ''')

# ── Helpers ─────────────────────────────────────────────────────────────────

def _direction(pct: float) -> str:
    if pct > 1.5:
        return 'up'
    if pct < -1.5:
        return 'down'
    return 'flat'

def _winner(h_err: float, ai_err: float) -> str:
    diff = abs(h_err - ai_err)
    if diff < 0.5:
        return 'tie'
    return 'human' if h_err < ai_err else 'ai'

def _scoreboard():
    _init_game_db()
    with connect() as db:
        rows = db.execute(
            "SELECT winner, COUNT(*) n FROM game_rounds GROUP BY winner"
        ).fetchall()
        streak = db.execute(
            "SELECT MAX(streak) FROM game_rounds"
        ).fetchone()[0] or 0
        total = db.execute("SELECT COUNT(*) FROM game_rounds").fetchone()[0]
        top = db.execute(
            "SELECT visitor_tag, score FROM daily_scores ORDER BY score DESC, created_at DESC LIMIT 5"
        ).fetchall()
    tally = {'human': 0, 'ai': 0, 'tie': 0}
    for r in rows:
        if r['winner'] in tally:
            tally[r['winner']] = r['n']
    return {**tally, 'total': total, 'best_streak': streak,
            'leaderboard': [dict(r) for r in top]}

# ── Models ───────────────────────────────────────────────────────────────────

class RoundRequest(BaseModel):
    event_id: str
    human_direction: str = Field(pattern='^(up|down|flat)$')
    human_pct: float = Field(ge=-50, le=50, default=0.0)
    session_id: int | None = None

class SaveScoreRequest(BaseModel):
    visitor_tag: str = Field(default='Anonymous', max_length=30)
    total_rounds: int = Field(ge=0)
    human_wins: int = Field(ge=0)
    ai_wins: int = Field(ge=0)
    ties: int = Field(ge=0)
    best_streak: int = Field(ge=0)
    score: int = Field(ge=0)

class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=800)
    mode: str = Field(default='student', pattern='^(student|judge)$')
    context: dict = Field(default_factory=dict)

# ── Routes ───────────────────────────────────────────────────────────────────

@router.get('/events')
def events():
    """Return safe challenge metadata for all events (no targets), enriched with prior financials."""
    _init_game_db()
    out = []
    for ev in _EVENTS['events']:
        d = {k: ev.get(k) for k in (
            'id', 'company', 'symbol', 'cap', 'sector', 'quarter',
            'reaction_date', 'pre_return_pct', 'relative_volume',
            'silent_days', 'reported_prior_growth', 'predictions',
            'classification_predictions', 'status'
        )}
        # Inject prior quarter financials — assignment dataset first (covers all companies), DB as enrichment
        # Build the Record_ID key for the assignment dataset:
        # event_id format: SYMBOL_YYYYMMDD  → assignment key: SYMBOL_YYYYMMDD
        assign = _ASSIGN_FINS.get(ev['id'], {})
        db_fins = _PRIOR_FINS.get(ev['id'], {})

        # Prefer assignment dataset (more companies), fall back to DB
        d['lag_sales']      = assign.get('lag_sales')      or db_fins.get('prev_revenue')
        d['lag_ebitda']     = assign.get('lag_ebitda')     or db_fins.get('prev_opm')   # use opm as proxy if no ebitda
        d['lag_pat']        = assign.get('lag_pat')        or db_fins.get('prev_pat')
        d['lag_eps']        = assign.get('lag_eps')        or db_fins.get('prev_eps')
        d['lag_opm']        = assign.get('lag_opm')        or db_fins.get('prev_opm')
        d['lag_sales_yoy']  = assign.get('lag_sales_yoy')  or db_fins.get('lag_sales_yoy')
        d['lag_ebitda_yoy'] = assign.get('lag_ebitda_yoy') or db_fins.get('lag_ebitda_yoy')
        d['lag_pat_yoy']    = assign.get('lag_pat_yoy')    or db_fins.get('lag_pat_yoy')
        d['lag_quarter']    = assign.get('lag_quarter')    or db_fins.get('prev_quarter')
        d['fund_label']     = assign.get('lag_fund_label')  # prior quarter fundamental label
        # Current quarter OPM (useful context even without YoY)
        d['cur_opm']        = assign.get('opm')
        # Pre-compute Ridge prediction direction for frontend
        preds = ev.get('predictions', {})
        ridge = preds.get('Ridge', preds.get(list(preds.keys())[0], 0)) if preds else 0
        d['ridge_pct'] = round(float(ridge), 4)
        d['rf_pct']    = round(float(preds.get('Random Forest', 0)), 4) if preds else 0
        d['class_rf']  = ev.get('classification_predictions', {}).get('Random Forest Classifier')
        out.append(d)
    return {'events': out, 'meta': _EVENTS['meta']}

@router.get('/events/{event_id}')
def event_detail(event_id: str):
    ev = _EVENT_INDEX.get(event_id)
    if not ev:
        raise HTTPException(404, 'Event not found')
    return {k: ev.get(k) for k in (
        'id', 'company', 'symbol', 'cap', 'sector', 'quarter',
        'reaction_date', 'pre_return_pct', 'relative_volume',
        'silent_days', 'reported_prior_growth', 'predictions',
        'classification_predictions', 'status'
    )}

@router.post('/rounds')
def submit_round(payload: RoundRequest):
    _init_game_db()
    ev = _EVENT_INDEX.get(payload.event_id)
    if not ev:
        raise HTTPException(404, 'Unknown event id')

    actual = float(ev['actual_return_pct'])
    # Use Ridge for comparison — it has real directional predictions (not always ~0.12%)
    preds = ev.get('predictions', {})
    ai_pct = float(preds.get('Ridge', preds.get('Random Forest', preds.get(
        list(preds.keys())[0], 0)))) if preds else 0.0
    ai_dir = _direction(ai_pct)

    h_err = abs(payload.human_pct - actual)
    ai_err = abs(ai_pct - actual)
    winner = _winner(h_err, ai_err)

    with connect() as db:
        # compute current streak
        last = db.execute(
            "SELECT winner, streak FROM game_rounds ORDER BY id DESC LIMIT 1"
        ).fetchone()
        streak = 0
        if winner == 'human':
            streak = (last['streak'] + 1) if last and last['winner'] == 'human' else 1
        db.execute(
            '''INSERT INTO game_rounds
               (session_id, event_id, symbol, human_direction, human_pct,
                ai_direction, ai_pct, actual_pct, winner, human_err, ai_err, streak)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?)''',
            (payload.session_id, payload.event_id, ev['symbol'],
             payload.human_direction, payload.human_pct,
             ai_dir, ai_pct, actual, winner, h_err, ai_err, streak)
        )

    return {
        'actual_pct': actual,
        'ai_pct': ai_pct,
        'ai_direction': ai_dir,
        'human_err': round(h_err, 2),
        'ai_err': round(ai_err, 2),
        'winner': winner,
        'streak': streak,
        'scoreboard': _scoreboard(),
    }

@router.get('/scoreboard')
def scoreboard():
    return _scoreboard()

@router.post('/save-score')
def save_score(payload: SaveScoreRequest):
    _init_game_db()
    with connect() as db:
        db.execute(
            '''INSERT INTO daily_scores
               (visitor_tag, total_rounds, human_wins, ai_wins, ties, best_streak, score)
               VALUES (?,?,?,?,?,?,?)''',
            (payload.visitor_tag, payload.total_rounds, payload.human_wins,
             payload.ai_wins, payload.ties, payload.best_streak, payload.score)
        )
    return {'saved': True, 'scoreboard': _scoreboard()}

@router.post('/reset')
def reset_session():
    """Clear in-session game rounds (not leaderboard). Called between visitors."""
    _init_game_db()
    with connect() as db:
        db.execute('DELETE FROM game_rounds')
    return {'reset': True, 'scoreboard': _scoreboard()}

@router.post('/ask')
async def ask(payload: AskRequest):
    """Grounded Ollama Q&A for the interactive experience."""
    mode_prefix = {
        'student': (
            'You are SignalForge Analyst, a friendly teacher for Indian Class 11-12 students. '
            'Answer in 2-4 sentences using a fun analogy. No jargon. No invented numbers.'
        ),
        'judge': (
            'You are SignalForge Analyst, a technical ML research assistant. '
            'Answer precisely, covering methodology, limitations, and statistical interpretation. '
            'Reference chronological splits, feature engineering, and model selection where relevant.'
        ),
    }[payload.mode]

    # Enrich with context if provided
    ctx_note = ''
    if payload.context.get('symbol'):
        ctx_note = f" The question is about {payload.context.get('company', payload.context['symbol'])} ({payload.context['symbol']})."
    if payload.context.get('event_id'):
        ev = _EVENT_INDEX.get(payload.context['event_id'], {})
        if ev:
            ctx_note += (
                f" Historical event: {ev.get('quarter','?')} earnings, "
                f"actual return {ev.get('actual_return_pct','?')}%, "
                f"ML prediction {ev.get('predictions',{}).get('Mean baseline','?')}%."
            )

    full_question = payload.question + ctx_note

    try:
        info = await asyncio.to_thread(ollama_status)
        if info.get('connected') and info.get('models'):
            result = await asyncio.wait_for(
                asyncio.to_thread(ask_coach, full_question, ''),
                timeout=55
            )
            if isinstance(result, dict) and result.get('answer'):
                return {'answer': result['answer'], 'source': 'ollama', 'model': result.get('model')}
    except Exception:
        pass

    # Offline fallback — deterministic answers for common questions
    q = payload.question.lower()
    fallbacks = {
        'stock': "A stock is a small ownership share in a company. When you buy one share, you own a tiny piece of that business — including a share of its profits and risks.",
        'revenue': "Revenue is all the money a company earns from selling its products or services, before paying any bills. Think of it as your lemonade stall's total sales for the day.",
        'profit': "Profit is what's left after the company pays all its costs. High revenue doesn't guarantee high profit — costs matter just as much.",
        'eps': "EPS means Earnings Per Share — how much profit the company made for each share. If a company earned ₹100 crore and has 10 crore shares, EPS = ₹10.",
        'market cap': "Market cap = share price × total shares. It's roughly what it would cost to buy the whole company at today's price.",
        'random forest': "Random Forest is an ML algorithm that builds many decision trees and combines their answers. Like asking 500 analysts and going with the majority — reduces the chance one wrong analysis ruins everything.",
        'transformer': "A Transformer is a neural network that learns relationships between inputs using attention mechanisms. Here it was an experimental benchmark — it did not consistently outperform simpler models.",
        'yoy': "Year-over-year (YoY) compares a quarter to the same quarter one year earlier. It removes seasonal effects — March sales are compared to last March, not last December.",
        'overfit': "Overfitting is when a model memorizes the training data instead of learning patterns. It scores perfectly on what it has seen, but fails on new data — like memorizing answers without understanding the topic.",
        'candlestick': "A candlestick shows one day's price story: the body is the open-to-close range, the wick shows the high and low. Green means the close was higher than the open; red means lower.",
        'predict': "No, ML cannot predict stock prices perfectly. Markets are driven by millions of unpredictable factors — news, human emotion, global events. Models learn patterns from the past, but the future always has surprises.",
        'perfect': "No model, human or machine, can predict the stock market perfectly. ML models are useful for finding patterns in historical data, but uncertainty is always part of the equation.",
        'fail': "ML models fail when patterns in new data differ from training data, when the dataset is too small, or when the model overfits (memorizes instead of generalizing). It's like a student who aced practice tests but panics on the actual exam.",
    }
    for key, answer in fallbacks.items():
        if key in q:
            return {'answer': answer, 'source': 'offline', 'model': None}
    return {
        'answer': (
            "Great question! In brief: ML models learn patterns from historical financial data — "
            "earnings reports, revenue growth, margins — and try to predict how the stock reacted. "
            "They're trained on past events and tested on events they've never seen. "
            "They're not always right, and that's part of the science."
        ),
        'source': 'offline',
        'model': None,
    }
