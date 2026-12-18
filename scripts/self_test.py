"""No-network integrity checks for the packaged trading-terminal project."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from backend.app.database import init_db,connect
from backend.app.terminal import init_terminal_db,prices,financials,model_evidence
from backend.app.inference import infer

def main():
    init_db(); init_terminal_db()
    with connect() as con:
        tests={
            'equity_price_series':con.execute('SELECT count(DISTINCT symbol) FROM historical_ohlcv').fetchone()[0],
            'daily_ohlcv_records':con.execute('SELECT count(*) FROM historical_ohlcv').fetchone()[0],
            'sourced_financial_quarters':con.execute('SELECT count(*) FROM historical_fundamentals').fetchone()[0],
        }
    assert tests['equity_price_series']==19,tests
    assert tests['daily_ohlcv_records']>=16000,tests
    assert tests['sourced_financial_quarters']==48,tests
    p=prices('INDIGO')
    assert len(p['ohlcv'])>700
    assert p['ohlcv'][-1]['rsi14'] is not None
    assert financials('INDIGO')['yoy_observations']>=8
    evidence=model_evidence()
    assert len(evidence['cases'])==38
    inf=infer('INFY')
    assert {'ridge','rfReg','logistic','rfClass'}.issubset(inf['predictions'])
    assert (ROOT/'frontend/public/vendor/react.production.min.js').is_file()
    assert (ROOT/'frontend/src/app.js').is_file()
    print('PASS — Financial Intelligence Terminal self-test')
    for k,v in tests.items():print(f'{k}: {v}')
    print('Earnings-event holdout cases: 38; YoY history present; real fitted-model inference OK')

if __name__=='__main__':main()
