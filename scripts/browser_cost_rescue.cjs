const assert=require('node:assert/strict');
const fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {spawn}=require('node:child_process');
const puppeteer=require(process.env.VT_PUPPETEER_MODULE||'puppeteer');
const ROOT=path.resolve(__dirname,'..'),PYTHON=process.env.VT_PYTHON||'python';
const TMP=fs.mkdtempSync(path.join(os.tmpdir(),'vt-cost-'));
const PORT=18829,BASE='http://127.0.0.1:'+PORT;
const svc=spawn(PYTHON,['-m','uvicorn','app.main:app','--host','127.0.0.1','--port',String(PORT)],{cwd:path.join(ROOT,'services/api'),env:{...process.env,VENTURETWIN_DB:path.join(TMP,'db.sqlite3'),VENTURETWIN_PUBLIC_DEMO:'0',VENTURETWIN_ENABLE_OVERPASS:'0'},stdio:'ignore',windowsHide:true});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 let browser;
 try{
  let ready=false;
  for(let n=0;n<70;n++){try{if((await fetch(BASE+'/health')).ok){ready=true;break}}catch{}await sleep(230)}
  assert(ready,'Startup failed');
  browser=await puppeteer.launch({headless:true,executablePath:process.env.VT_CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--no-sandbox']});
  const page=await browser.newPage();const errors=[];
  page.on('pageerror',err=>errors.push(String(err)));
  await page.goto(BASE+'/',{waitUntil:'networkidle2'});
  await page.click('[data-tab="finance"]');
  await page.click('[data-action="forecast"]');
  await page.waitForFunction(()=>S.finance!==null,{timeout:45000});
  await page.waitForSelector('.cost-breakdown',{timeout:3000});
  const cost=await page.evaluate(()=>({text:document.querySelector('.cost-breakdown').textContent,values:S.finance.cost_breakdown}));
  assert(cost.text.includes('Month-one'), 'Month-one label missing');
  assert(cost.text.includes('80,000'), 'Fixed expense not shown');
  assert(cost.text.includes('15,000'), 'Marketing not shown');
  assert.equal(cost.values.baseline_monthly_operating_profit,14200);
  await page.click('[data-tab="warroom"]');
  await page.click('[data-action="attack"]');
  await page.waitForFunction(()=>S.attack!==null&&busy===false,{timeout:45000});
  await page.click('[data-action="rescue"]');
  await page.waitForFunction(()=>S.rescue!==null,{timeout:45000});
  const frontier=await page.evaluate(()=>({backend:S.rescue.pareto_frontier.length,view:document.querySelectorAll('.frontier-item').length,scope:document.querySelector('.frontier-panel')?.textContent}));
  assert(frontier.backend>=1);
  assert.equal(frontier.view,frontier.backend);
  assert(frontier.scope?.toLowerCase().includes('limited'), 'Limited model scope not disclosed');
  assert.deepEqual(errors,[]);
  console.log('PASS: displayed expense breakdown matches finance engine; non-dominated rescue subset displayed without global optimality claim.');
 }finally{if(browser)await browser.close();svc.kill();await sleep(250);try{fs.rmSync(TMP,{recursive:true,force:true})}catch{}}
})().catch(e=>{console.error(e);process.exitCode=1});
