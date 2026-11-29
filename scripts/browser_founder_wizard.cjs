const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {spawn} = require('node:child_process');
const p = require(process.env.VT_PUPPETEER_MODULE || 'puppeteer');

const root = path.resolve(__dirname, '..');
const python = process.env.VT_PYTHON || 'python';
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'vt-wizard-'));
const port = 18819;
const base = 'http://127.0.0.1:' + port;
const server = spawn(python, ['-m', 'uvicorn', 'app.main:app', '--host', '127.0.0.1', '--port', String(port)], {
  cwd: path.join(root, 'services/api'),
  env: {...process.env, VENTURETWIN_DB:path.join(tmp, 'demo.sqlite3'), VENTURETWIN_ENABLE_OVERPASS:'0'},
  stdio: 'ignore', windowsHide:true
});
const sleep = ms => new Promise(resolve=>setTimeout(resolve,ms));
async function fill(page, key, value) {
  await page.$eval('[data-wizard="' + key + '"]', (node, v) => {
    node.value = String(v);
    node.dispatchEvent(new Event('change',{bubbles:true}));
  }, value);
}
(async () => {
 let browser;
 try {
   let ready = false;
   for (let n=0; n<80; n++) {
     try {const res = await fetch(base + '/health'); if(res.ok){ready=true;break;}} catch(e) {}
     await sleep(250);
   }
   assert(ready, 'Server readiness failed');
   browser=await p.launch({headless:true, executablePath:process.env.VT_CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--no-sandbox']});
   const page=await browser.newPage();
   const errors=[];
   page.on('pageerror', e=>errors.push(String(e)));
   await page.setViewport({width:1280,height:800});
   await page.goto(base+'/',{waitUntil:'networkidle2'});
   await page.waitForSelector('[data-wizard-step="0"]',{timeout:5000});
   await fill(page,'capital',500000);
   await fill(page,'setup_cost',200000);
   await fill(page,'fixed_cost',90000);
   await page.click('[data-action="wizardNext"]');
   await page.waitForSelector('[data-wizard-step="1"]',{timeout:3000});
   await fill(page,'daily_orders',75);
   await fill(page,'operating_days',25);
   await fill(page,'price',0);
   await fill(page,'variable_cost',60);
   await page.click('[data-action="wizardNext"]');
   assert.equal(await page.$('[data-wizard-step="1"]') !== null,true,'zero price must not advance');
   assert.equal(await page.evaluate(()=>S.case.price),120,'invalid inputs may not alter existing model');
   await fill(page,'price',150);
   await page.click('[data-action="wizardNext"]');
   await page.waitForSelector('[data-wizard-step="2"]',{timeout:3000});
   await fill(page,'marketing',22000);
   await fill(page,'capacity_per_day',110);
   await fill(page,'staff_capacity_per_day',85);
   await fill(page,'stock_limit_per_month',1800);
   await page.click('[data-action="wizardFinish"]');
   await page.waitForFunction(()=>S.tab==='finance' && !!S.finance,{timeout:45000});
   const out=await page.evaluate(()=>({
     source:S.case.source_type,price:S.case.price,orders:S.case.daily_orders,
     days:S.case.operating_days,marketing:S.case.marketing,
     staff:S.case.staff_capacity_per_day,stock:S.case.stock_limit_per_month,
     revenue:S.finance.monthly[0].revenue,
     case:S.case
   }));
   assert.equal(out.source,'founder_estimate');
   assert.equal(out.price,150);
   assert.equal(out.orders,75);
   assert.equal(out.days,25);
   assert.equal(out.marketing,22000);
   assert.equal(out.staff,85);
   assert.equal(out.stock,1800);
   assert(out.revenue>0);
   const res=await fetch(base+'/api/v1/finance/forecast',{
     method:'POST',headers:{'Content-Type':'application/json'},
     body:JSON.stringify({case:out.case})
   });
   assert.equal(res.status,200);
   assert.equal((await res.json()).monthly[0].revenue,out.revenue);
   await page.setViewport({width:390,height:800});
   const mobile=await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth);
   assert(mobile,'Final Financial Twin should not horizontally overflow mobile viewport');
   assert.deepEqual(errors,[]);
   console.log('PASS founder wizard: bounded numeric input; invalid price rejection; source provenance; live forecast; mobile');
 } finally {
   if(browser) await browser.close();
   server.kill();
   await sleep(300);
   try {fs.rmSync(tmp,{recursive:true,force:true});}catch(_){}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
