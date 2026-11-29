const assert=require('node:assert/strict');
const p=require(process.env.VT_PUPPETEER_MODULE||'puppeteer');
const base=process.env.VT_BASE_URL||'http://127.0.0.1:8016';
(async()=>{const b=await p.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--no-sandbox']});try{
 const page=await b.newPage(),errors=[],bad=[];await page.setViewport({width:1440,height:900});page.on('pageerror',e=>errors.push(String(e)));page.on('response',r=>{if(r.status()>=400)bad.push(r.status()+' '+r.url())});
 await page.goto(base+'/advanced');await page.waitForSelector('#run-ops');
 await page.goto(base+'/');await page.waitForSelector('.hero');await page.click('[data-tab="finance"]');
 const original=await page.evaluate(()=>({case:JSON.stringify(S.case),shock:JSON.stringify(S.shock)}));
 await page.click('[data-action="runOperationsJourney"]');await page.waitForFunction(()=>!!S.operationsJourney&&!busy,{timeout:120000});
 const result=await page.evaluate(()=>({journey:S.operationsJourney,case:JSON.stringify(S.case),shock:JSON.stringify(S.shock),text:document.querySelector('main').innerText}));
 assert.equal(result.case,original.case);assert.equal(result.shock,original.shock);
 const j=result.journey;assert.equal(j.monteCarlo.runs,10000);assert.equal(j.attack.runs,1000);assert.equal(j.proof.input.runs,1000);assert.equal(j.verification.valid,true);assert.deepEqual(j.proof.input.shock,j.attack.worst.shock);
 const unchanged=j.rescue.candidates.find(x=>x.action==='unchanged');assert.deepEqual(unchanged.summary,j.proof.result.summary);assert(!result.text.includes('undefined'));assert(result.text.includes('Verification passed'));
 await page.click('[data-action="downloadOperationsReceipt"]');
 await page.setViewport({width:390,height:844});assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'mobile overflow');await page.setViewport({width:1440,height:900});
 await page.$eval('[data-case="price"]',n=>{n.value='130';n.dispatchEvent(new Event('change',{bubbles:true}))});assert(await page.evaluate(()=>!S.operationsJourney&&!document.querySelector('[data-action="downloadOperationsReceipt"]')));
 assert.deepEqual(errors,[]);assert.deepEqual(bad,[]);console.log('PASS operational MC -> stress -> rescue -> verified receipt, same shock, stale clearing, mobile');
 }finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1});
