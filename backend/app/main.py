"""SignalForge FastAPI application: DB-backed data, server-side ML and optional Ollama."""
from __future__ import annotations
import asyncio
import json
from pathlib import Path
from typing import Any
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .database import (init_db, DB_PATH, ROOT, get_bootstrap, company_rows, get_company, get_segment,
                       get_holdout, get_future, save_experiment, recent_experiments)
from .inference import infer
from .ollama import status as ollama_status, ask as ollama_ask

@asynccontextmanager
async def lifespan(app):
    init_db()
    from .terminal import init_terminal_db
    init_terminal_db()
    yield

app=FastAPI(title='SignalForge PRO — Financial Intelligence Terminal', version='6.0.0', lifespan=lifespan,
            description='SQLite-backed financial ML experimentation, historical challenges and optional local Ollama copilot.')

class PredictRequest(BaseModel):
    symbol:str = Field(min_length=1,max_length=32)
    features:list[float]|None = Field(default=None,min_length=8,max_length=8)
    persist:bool=False

class ChatRequest(BaseModel):
    question:str=Field(min_length=1,max_length=1800)
    model:str=''
    context:dict[str,Any]=Field(default_factory=dict)
    history:list[dict[str,str]]=Field(default_factory=list,max_length=8)

@app.get('/api/health')
def health():
    return {'status':'ok','database':'sqlite','database_file':DB_PATH.name,'companies':len(company_rows()),'frontend':'React','inference':'Python exported model parameters'}

@app.get('/api/bootstrap')
def bootstrap():
    return get_bootstrap()

@app.get('/api/companies')
def companies(cap:str|None=None):
    return company_rows(cap)

@app.get('/api/companies/{symbol}')
def company(symbol:str):
    val=get_company(symbol.upper())
    if not val:raise HTTPException(404,'Company not found')
    return {**val,'future':get_future(val['symbol'])}

@app.get('/api/models/metrics')
def metrics():
    return {cap:{'metrics':get_segment(cap)['metrics'],'trainRange':get_segment(cap)['trainRange']} for cap in ['Large Cap','Mid Cap','Small Cap','Micro Cap']}

@app.get('/api/challenges/{symbol}')
def challenge(symbol:str):
    co=get_company(symbol.upper());case=get_holdout(symbol.upper())
    if not co or not case:raise HTTPException(404,'Challenge not found')
    # Do not send the target to the UI until the judge chooses to reveal it.
    return {'symbol':symbol.upper(),'company':co['name'],'cap':co['cap'],'sourceQuarter':case['sourceQuarter'],
       'targetQuarter':case['targetQuarter'],'currentGrowth':case['currentGrowth'],'predictions':case['pred'],
       'label':'Historical holdout (not future-forecast performance)'}

@app.post('/api/challenges/{symbol}/reveal')
def reveal(symbol:str):
    co=get_company(symbol.upper());case=get_holdout(symbol.upper())
    if not co or not case:raise HTTPException(404,'Challenge not found')
    return {'symbol':symbol.upper(),'actualGrowth':case['actualGrowth'],'actualAcceleration':case['actualAcceleration'],
       'targetQuarter':case['targetQuarter'],'financialSource':co['history'][-1].get('financialSource')}

@app.post('/api/predict')
def predict(payload:PredictRequest):
    try:
        result=infer(payload.symbol.upper(),payload.features)
    except KeyError as exc:
        raise HTTPException(404,str(exc))
    except (ValueError,TypeError,OverflowError) as exc:
        raise HTTPException(422,str(exc))
    if payload.persist:
        result['experiment_id']=save_experiment(result['symbol'],result['cap'],result['features'],result['predictions'],result['reliability'])
    return result

@app.get('/api/experiments')
def experiments(limit:int=Query(default=20,ge=1,le=100)):
    return recent_experiments(limit)

@app.get('/api/dataset.csv')
def dataset():
    return FileResponse(ROOT/'database'/'source_quarterly_financials.csv',filename='quarterly_financials.csv',media_type='text/csv')

@app.get('/api/research/training-script')
def training_script():
    return FileResponse(ROOT/'ml'/'export_models.py', filename='export_models.py',media_type='text/x-python')

@app.get('/api/ai/status')
async def ai_status():
    return await asyncio.to_thread(ollama_status)

@app.post('/api/ai/chat')
async def ai_chat(payload:ChatRequest):
    try:
        return await asyncio.to_thread(ollama_ask,payload.question,payload.model,payload.context,payload.history)
    except ValueError as exc:
        raise HTTPException(503,{'error':str(exc)})
    except Exception:
        raise HTTPException(503,{'error':'Local Ollama inference unavailable. Check Ollama status and installed model.'})

from .showcase import router as play_router
from .terminal import router as terminal_router
from .game import router as game_router
app.include_router(play_router)
app.include_router(terminal_router)
app.include_router(game_router)

# Frontend served by the same local address: no CORS or build step needed.
app.mount('/',StaticFiles(directory=str(ROOT/'frontend'),html=True),name='frontend')
