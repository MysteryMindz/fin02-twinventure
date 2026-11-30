"""Chromium smoke test using in-process API transport, not live networking."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'services/api'))
from playwright.sync_api import sync_playwright
from fastapi.testclient import TestClient
from app.main import app
api=TestClient(app)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=sys.argv[1] if len(sys.argv)>1 else None,args=['--no-sandbox'])
    page=browser.new_page()
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    def backend(url,body):
        r=api.post(url,content=body,headers={'content-type':'application/json'}) if body else api.get(url)
        return {'status':r.status_code,'body':r.text}
    page.expose_function('__backend',backend)
    static=Path(__file__).resolve().parents[1]/'services/api/app/static'
    html=(static/'advanced.html').read_text()
    html=html.replace('<link rel="stylesheet" href="/static/advanced.css"/>','<style>'+(static/'advanced.css').read_text()+'</style>')
    import re
    shim="<script>Object.defineProperty(window,'sessionStorage',{value:{getItem:()=>null,setItem:()=>{}}});window.fetch=async(u,i)=>{const r=await window.__backend(u,i?.body||null);return new Response(r.body,{status:r.status})};</script>"
    html=re.sub(r'<script[^>]*src="/static/advanced.js"[^>]*></script>',lambda _:shim+'<script>'+(static/'advanced.js').read_text()+'</script>',html)
    page.set_content(html)
    for button,expected in [('run-ops','Closing cash'),('run-ops-mc','Cash shortfall frequency'),('ops-attack','Worst bounded operational shock'),('ops-rescue','Upfront cost'),('ops-proof','Operational receipt verified')]:
        page.locator('#'+button).click()
        page.wait_for_function('(s)=>document.querySelector("#ops-output").innerText.includes(s)',arg=expected,timeout=60000)
    page.locator('#rescue-activation-month').fill('2')
    timed_payloads=[]
    page.on('request',lambda request:timed_payloads.append(request.post_data_json) if request.url.endswith('/api/v1/operations/rescue/timed') else None)
    page.locator('#ops-rescue-timed').click()
    page.wait_for_function('document.querySelector("#ops-output").innerText.includes("candidate activation month 2") && document.querySelector("#ops-output").innerText.includes("reduce_fixed_10pct")',timeout=60000)
    assert timed_payloads and timed_payloads[-1]['activation_month']==2 and 'plan' in timed_payloads[-1]
    assert page.locator('#rescue-activation-month').input_value()=='2'
    assert 'Month\n1\nCash change\n₹0' in page.locator('#ops-output').inner_text()
    page.locator('#rescue-activation-month').fill('13')
    before=len(timed_payloads);page.locator('#ops-rescue-timed').click()
    page.wait_for_function('document.querySelector("#toast").innerText.includes("from 1 to 12")')
    assert len(timed_payloads)==before
    assert not errors,errors
    print('PASS: advanced operations forecast, Monte Carlo, attack, legacy and timed rescue, proof; month-2 fixed-cost action has zero month-1 cash delta; no JS errors')
    browser.close()
