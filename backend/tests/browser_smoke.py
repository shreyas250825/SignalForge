"""Offline browser smoke test without network navigation (restricted runner friendly)."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from fastapi.testclient import TestClient
from backend.app.main import app
ROOT=Path(__file__).resolve().parents[2]
with TestClient(app) as client, sync_playwright() as p:
    data=client.get('/api/bootstrap').json()
    browser=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':900},device_scale_factor=1)
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.set_content('<!doctype html><html><head></head><body><div id="root"></div></body></html>')
    page.add_style_tag(content=(ROOT/'frontend/src/styles.css').read_text())
    page.add_script_tag(content=(ROOT/'frontend/public/vendor/react.production.min.js').read_text())
    page.add_script_tag(content=(ROOT/'frontend/public/vendor/react-dom.production.min.js').read_text())
    page.evaluate('(data)=>{window.SIGNALFORGE_MODELS=data;window.SignalForgeAPI={predict:async()=>({growth_percent:{ridge:3.5,rfReg:2.4},experiment_id:1})};}',data)
    page.add_script_tag(content=(ROOT/'frontend/src/app.js').read_text())
    page.get_by_text('Mission Control',exact=True).first.wait_for(timeout=10000)
    page.screenshot(path='/mnt/data/SignalForge_FullStack_Preview.png')
    page.get_by_role('button',name='Financial Digital Twin',exact=True).click()
    page.get_by_text('Financial Digital Twin',exact=True).first.wait_for(timeout=5000)
    page.get_by_role('button',name='Verify with Python API + save to SQLite').click()
    page.get_by_text('Backend verified:',exact=False).wait_for(timeout=10000)
    page.screenshot(path='/mnt/data/SignalForge_FullStack_Server_Verified.png')
    page.get_by_role('button',name='Financial Time Machine',exact=True).click()
    page.get_by_text('Financial Time Machine',exact=True).first.wait_for(timeout=5000)
    page.get_by_role('button',name='Model Battle Arena',exact=True).click()
    page.get_by_text('Model Battle Arena',exact=True).first.wait_for(timeout=5000)
    assert not errors,errors
    print('PASS: React UI renders, all major pages navigate, Python validation button feedback renders (mocked for browser); backend verified separately with real API tests')
    browser.close()
