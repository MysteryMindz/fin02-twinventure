const assert=require('node:assert/strict');
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const {spawn}=require('node:child_process');
const p=require(process.env.VT_PUPPETEER_MODULE||'puppeteer');
const root=path.resolve(__dirname,'..');
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'venturetwin-six-'));
const port=18823;
const base='http://127.0.0.1:'+port;
const python=process.env.VT_PYTHON||'python';
const server=spawn(python,['-m','uvicorn','app.main:app','--host','127.0.0.1','--port',String(port)],{
 cwd:path.join(root,'services/api'),
 env:{...process.env,VENTURETWIN_DB:path.join(tmp,'demo.sqlite3'),VENTURETWIN_ENABLE_OVERPASS:'0'},
 stdio:'ignore',windowsHide:true
});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function model(page) {
 await page.click('[data-action="forecast"]');
 await page.waitForFunction(()=>S.finance!==null&&S.sim!==null,{timeout:45000});
 return page.evaluate(()=>({profit:S.finance.monthly[0].operating_profit,cash:S.finance.summary.closing_cash,revenue:S.finance.monthly[0].revenue}));
}
(async()=>{
 let browser;
 try{
   let ready=false;
   for(let i=0;i<80;i++){try{if((await fetch(base+'/health')).ok){ready=true;break}}catch(_){ }await sleep(250)}
   assert(ready,'HTTP server did not start');
   browser=await p.launch({headless:true,executablePath:process.env.VT_CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--no-sandbox']});
   const page=await browser.newPage();
   page.on('pageerror',e=>{console.error('BROWSER ERROR',String(e));process.exitCode=1});
   await page.setViewport({width:1280,height:840});
   await page.goto(base+'/',{waitUntil:'networkidle2'});
   await page.click('[data-tab="finance"]');
   let previous=await model(page);
   const cases=[
     ['daily_orders',78,'profit'],['price',145,'revenue'],
     ['marketing',22000,'profit'],['variable_cost',72,'profit'],
     ['capital',520000,'cash']
   ];
   for(const [key,value,metric] of cases){
     await page.$eval('[data-case="'+key+'"]',(el,v)=>{el.value=String(v);el.dispatchEvent(new Event('change',{bubbles:true}))},value);
     const cleared=await page.evaluate(()=>S.finance===null&&S.sim===null);
     assert(cleared,'Stale financial model retained after '+key);
     const current=await model(page);
     assert.notEqual(current[metric],previous[metric],key+' did not update '+metric);
     console.log('PASS',key,metric,previous[metric],'→',current[metric]);
     previous=current;
   }
   await page.click('[data-tab="warroom"]');
   await page.$eval('[data-shock="competitor_pressure"]',el=>{el.value='.35';el.dispatchEvent(new Event('change',{bubbles:true}))});
   assert(await page.evaluate(()=>S.finance===null),'Old results remained after competitor shock');
   const stressed=await model(page);
   assert.notEqual(stressed.profit,previous.profit,'Competitor pressure did not affect profit');
   console.log('PASS competitor_pressure profit',previous.profit,'→',stressed.profit);
   console.log('PASS six PS-FIN-02 inputs: rerun financial outputs; stale views cleared');
 }finally{
   if(browser)await browser.close();
   server.kill();
   await sleep(250);
   try{fs.rmSync(tmp,{recursive:true,force:true})}catch(_){}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
