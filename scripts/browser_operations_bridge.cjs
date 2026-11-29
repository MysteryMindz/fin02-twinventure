const assert=require('node:assert/strict');
const puppeteer=require(process.env.VT_PUPPETEER_MODULE||'puppeteer');
const base=process.env.VT_BASE_URL||'http://127.0.0.1:8016';
(async()=>{const browser=await puppeteer.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--no-sandbox']});try{
const page=await browser.newPage(),errors=[];page.on('pageerror',e=>errors.push(String(e)));
await page.goto(base+'/');await page.waitForSelector('.hero');await page.click('[data-tab="finance"]');assert.equal(await page.$('[data-action="compareOperations"]'),null);
await page.goto(base+'/advanced');
for(const [id,value] of [['customer_collection_delay_months','1'],['supplier_credit_months','2'],['monthly_loan_interest_rate','1']])await page.$eval('#'+id,(n,v)=>{n.value=v;n.dispatchEvent(new Event('input',{bubbles:true}))},value);
await page.reload();assert.equal(await page.$eval('#monthly_loan_interest_rate',n=>n.value),'1');
await page.goto(base+'/');await page.waitForSelector('.hero');await page.click('[data-tab="finance"]');await page.click('[data-action="compareOperations"]');await page.waitForFunction(()=>!!S.operationsComparison&&!busy);
const comparison=await page.evaluate(()=>({cash:S.operationsComparison.result.summary.closing_cash,core:S.operationsComparison.core.summary.closing_cash,rate:S.operationsComparison.plan.monthly_loan_interest_rate}));assert.equal(comparison.rate,.01);assert.notEqual(comparison.cash,comparison.core);
await page.click('[data-tab="proof"]');const reportResponse=page.waitForResponse(r=>r.url().endsWith('/api/v1/reports'));await page.click('[data-action="report"]');const response=await reportResponse;assert.equal(response.status(),200);const report=await response.text();assert(report.includes('Operational plan digest'));assert(report.includes('| customer_collection_delay_months | 1 |'));assert(report.includes('Operational monthly cash evidence'));await page.waitForFunction(()=>!busy);
await page.click('[data-tab="finance"]');await page.$eval('[data-case="price"]',n=>{n.value='130';n.dispatchEvent(new Event('change',{bubbles:true}))});assert(await page.evaluate(()=>!S.operationsComparison));
await page.click('[data-tab="proof"]');const without=page.waitForResponse(r=>r.url().endsWith('/api/v1/reports'));await page.click('[data-action="report"]');const plain=await without;assert.equal(plain.status(),200);assert(!(await plain.text()).includes('Operational plan digest'));await page.waitForFunction(()=>!busy);
await page.setViewport({width:390,height:844});await page.click('#mobile-nav-toggle');await page.click('[data-tab="finance"]');assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));assert.deepEqual(errors,[]);
console.log('PASS operations settings round trip, comparison, report evidence, stale invalidation and mobile',comparison);
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
