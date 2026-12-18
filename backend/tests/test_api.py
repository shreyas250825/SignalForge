import math
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.database import connect


def test_database_bootstrap_and_api():
    with TestClient(app) as client:
        info=client.get('/api/health')
        assert info.status_code==200 and info.json()['companies']==24
        boot=client.get('/api/bootstrap').json()
        assert len(boot['companies'])==24
        assert sum(len(c['history']) for c in boot['companies'])==96
        assert len(boot['categories'])==4
        co=client.get('/api/companies/INFY').json()
        assert co['symbol']=='INFY' and len(co['history'])==4
        assert len(client.get('/api/companies?cap=Small%20Cap').json())==6


def test_predictions_match_exported_reference_and_persist():
    with TestClient(app) as client:
        boot=client.get('/api/bootstrap').json()
        for co in boot['companies']:
            r=client.post('/api/predict',json={'symbol':co['symbol']})
            assert r.status_code==200, r.text
            got=r.json()
            cat=boot['categories'][co['cap']]
            expected=next(x for x in cat['future'] if x['symbol']==co['symbol'])['pred']
            for model, prediction in expected.items():
                assert math.isclose(got['predictions'][model],prediction,rel_tol=1e-9,abs_tol=1e-9),(co['symbol'],model)
        before=len(client.get('/api/experiments').json())
        s=client.post('/api/predict',json={'symbol':'INFY','persist':True}).json()
        assert isinstance(s['experiment_id'],int)
        assert len(client.get('/api/experiments').json())==before+1


def test_challenge_no_leak_and_ollama_graceful():
    with TestClient(app) as client:
        r=client.get('/api/challenges/INFY').json()
        assert 'actualGrowth' not in r and 'actualAcceleration' not in r
        revealed=client.post('/api/challenges/INFY/reveal').json()
        assert 'actualGrowth' in revealed
        assert client.post('/api/predict',json={'symbol':'ZZZZ'}).status_code==404
        assert client.post('/api/predict',json={'symbol':'INFY','features':[1,2]}).status_code==422
        assert client.get('/api/ai/status').status_code==200
        assert client.get('/').status_code==200
        assert client.get('/src/styles.css').status_code==200
