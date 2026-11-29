"""Optional real Chromium UI smoke test with FastAPI TestClient as transport.

Run after installing playwright and providing a Chromium executable:
 python scripts/browser_smoke.py [chromium_path]
No external network or live API server is needed.
"""
from __future__ import annotations
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services'/'api'))
try:from playwright.sync_api import sync_playwright
except ImportError:raise SystemExit('Install playwright locally to run browser smoke tests')
from fastapi.testclient import TestClient
from app.main import app
api=TestClient(app)
static=ROOT/'services'/'api'/'app'/'static'
html=(static/'index.html').read_text(encoding='utf-8')
html=html.replace('<link rel="stylesheet" href="/static/style.css"/>','<style>'+(static/'style.css').read_text(encoding='utf-8')+'</style>')
html=html.replace('<script src="/static/app.js" defer></script>', '''<script>
window.fetch=async function(url,init){const r=await window.__vt_backend(String(url),init&&init.body?String(init.body):null);return new Response(r.body,{status:r.status,headers:{'content-type':r.content_type}})};
</script><script>'''+(static/'app.js').read_text(encoding='utf-8')+'</script>')

def backend(url,body):
    r=api.get(url) if body is None else api.post(url,data=body,headers={'content-type':'application/json'})
    return {'status':r.status_code,'body':r.text,'content_type':r.headers.get('content-type','application/json')}

with sync_playwright() as p:
    launch={'headless':True,'args':['--no-sandbox']}
    if len(sys.argv)>1:launch['executable_path']=sys.argv[1]
    browser=p.chromium.launch(**launch)
    page=browser.new_page(viewport={'width':1440,'height':900})
    page.expose_function('__vt_backend',backend)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html,wait_until='load')
    page.locator('[data-tab="finance"]').click()
    page.locator('[data-action="forecast"]').click()
    page.wait_for_function("!!document.querySelector('#forecastChart')",timeout=60000)
    assert '₹14,200' in page.locator('.metrics').inner_text()
    page.locator('[data-tab="warroom"]').click()
    page.locator('[data-action="attack"]').click()
    page.wait_for_function("!!document.querySelector('.attack')",timeout=60000)
    page.locator('[data-action="rescue"]').click()
    page.wait_for_function("!!document.querySelector('.compare')",timeout=60000)
    assert page.locator('.compare tbody tr').count()>=2
    page.locator('[data-tab="evidence"]').click()
    page.locator('[data-action="preview"]').click()
    page.wait_for_function("!!document.querySelector('[data-action=apply]')",timeout=60000)
    page.locator('[data-action="apply"]').click()
    page.wait_for_function("!!document.querySelector('[data-action=forecast]')",timeout=60000)
    page.locator('[data-tab="proof"]').click()
    page.locator('[data-action="proof"]').click()
    page.wait_for_function('!!S.proof',timeout=60000)
    page.locator('[data-action="verify"]').click()
    page.wait_for_function('!!S.verification',timeout=60000)
    assert 'Verification passed' in page.locator('.action-card').last.inner_text()
    assert errors==[],errors
    print('PASS: browser UI, Python financial results, attack, rescue, evidence versioning, proof replay. Zero JS exceptions.')
    browser.close()
