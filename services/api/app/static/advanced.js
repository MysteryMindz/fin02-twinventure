'use strict';
const API='/api/v1';
const $=id=>document.getElementById(id);
const today=new Date().toLocaleDateString('en-CA');
$('ev-date').value=today;$('cp-date').value=today;
let c={};let evidence=[],competitors=[];
const DEFAULT={name:'Coffee Kiosk (Synthetic Demo)',archetype:'order_based',location:'Chennai, India (hypothetical)',capital:400000,setup_cost:250000,daily_orders:60,operating_days:26,price:120,reference_price:120,variable_cost:50,fixed_cost:80000,marketing:15000,reference_marketing:15000,months:12,source_type:'synthetic'};
try{c={...DEFAULT,...JSON.parse(sessionStorage.getItem('vt-case')||'{}')};}catch{c={...DEFAULT};}
try{const saved=JSON.parse(sessionStorage.getItem('vt-ledger')||'{}');evidence=saved.evidence||[];competitors=saved.competitors||[];}catch{}
const money=n=>new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0}).format(n||0);
const number=n=>new Intl.NumberFormat('en-IN',{maximumFractionDigits:2}).format(n||0);
const el=(tag,content,cls)=>{let x=document.createElement(tag);if(content!==undefined)x.textContent=String(content);if(cls)x.className=cls;return x};
const status=(msg)=>{let t=$('toast');t.textContent=msg;t.style.display='block';setTimeout(()=>{t.style.display='none'},5000)};
async function post(path,obj){const r=await fetch(API+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(obj)});if(!r.ok){let msg;try{msg=JSON.stringify((await r.json()).detail)}catch{msg=await r.text()}throw Error(`${r.status}: ${msg}`)}return r.json()}
function withAction(fn){return async()=>{try{await fn()}catch(e){status(e.message||String(e))}}}
function metric(label,val,cls=''){const d=el('div',undefined,'metric');d.append(el('small',label),el('b',val,cls));return d}
function table(rows,columns){const wrap=el('div',undefined,'tablewrap'),t=el('table'),head=el('thead'),tr=el('tr');columns.forEach(x=>tr.append(el('th',x[0])));head.append(tr);t.append(head);let body=el('tbody');rows.forEach(r=>{let line=el('tr');columns.forEach(([_,key])=>line.append(el('td',typeof key==='function'?key(r):r[key]??'—')));body.append(line)});t.append(body);wrap.append(t);return wrap}
function saveLedger(){sessionStorage.setItem('vt-ledger',JSON.stringify({evidence,competitors}));$('evidence-count').textContent=`${evidence.length} evidence records`; $('competitor-count').textContent=`${competitors.length} competitor records`}
saveLedger();
document.querySelectorAll('[data-pane]').forEach(btn=>btn.addEventListener('click',()=>{document.querySelectorAll('[data-pane]').forEach(x=>x.classList.toggle('active',x===btn));document.querySelectorAll('.pane').forEach(x=>x.classList.toggle('active',x.id===btn.dataset.pane))}));
// Saved settings use decimal interest; the editable form displays percent.
const operationKeys=['initial_inventory_units','reorder_quantity_units','reorder_point_units','maximum_storage_units','supplier_lead_months','supplier_credit_months','customer_collection_delay_months','loan_drawdown','monthly_loan_interest_rate','monthly_principal_payment'];
function operationSettings(){const settings={};for(const key of operationKeys)settings[key]=$(key).value.trim()===''?null:Number($(key).value);settings.monthly_loan_interest_rate=settings.monthly_loan_interest_rate===null?null:settings.monthly_loan_interest_rate/100;settings.inventory_already_in_setup_cost=$('inventory_already_in_setup_cost').checked;return settings}
function saveOperationSettings(){sessionStorage.setItem('vt-operations-plan',JSON.stringify(operationSettings()))}
try{const saved=JSON.parse(sessionStorage.getItem('vt-operations-plan')||'null');if(saved){for(const key of operationKeys)if(typeof saved[key]==='number'&&Number.isFinite(saved[key]))$(key).value=key==='monthly_loan_interest_rate'?saved[key]*100:saved[key];if(typeof saved.inventory_already_in_setup_cost==='boolean')$('inventory_already_in_setup_cost').checked=saved.inventory_already_in_setup_cost;}}catch{}
for(const key of [...operationKeys,'inventory_already_in_setup_cost'])$(key).addEventListener('input',saveOperationSettings);
saveOperationSettings();
$('run-ops').addEventListener('click',withAction(async()=>{
  saveOperationSettings();
  const result=await post('/finance/working-capital',{...operationSettings(),case:c});
  const o=$('ops-output');o.textContent='';o.classList.remove('muted');const m=el('div',undefined,'metrics');
  m.append(metric('Closing cash',money(result.summary.closing_cash)),metric('Minimum cash',money(result.summary.minimum_cash),result.summary.minimum_cash<0?'bad':'good'),metric('Unmet orders',number(result.summary.total_lost_orders),'warn'),metric('Uncollected sales',money(result.summary.uncollected_revenue)));o.append(m);
  o.append(table(result.monthly,[['Month','month'],['Demand','demand'],['Sold','orders'],['Inventory end','inventory_end'],['Purchased','inventory_ordered'],['Revenue booked',r=>money(r.revenue_booked)],['Cash collected',r=>money(r.customer_cash_collected)],['Operating profit',r=>money(r.operating_profit)],['Closing cash',r=>money(r.closing_cash)]]));
  o.append(el('p',result.scope+' • '+result.caveats.join(' '),'mini'));status('Operational cash model recalculated.');
}));
$('add-evidence').addEventListener('click',withAction(async()=>{
  const entry={assumption:$('ev-assumption').value,value:Number($('ev-value').value),unit:$('ev-unit').value,kind:$('ev-kind').value,source_title:$('ev-title').value,source_url:$('ev-url').value||null,observed_on:$('ev-date').value||null,geography:$('ev-geo').value};
  await post('/market/evidence-review',{case:c,evidence:[entry]});evidence.push(entry);saveLedger();status('Evidence record added with validated provenance.');
}));
$('add-competitor').addEventListener('click',withAction(async()=>{
  const entry={name:$('cp-name').value,category:$('cp-category').value,source_title:$('cp-title').value,source_url:$('cp-url').value,observed_on:$('cp-date').value,public_price:$('cp-price').value?Number($('cp-price').value):null,latitude:$('cp-lat').value?Number($('cp-lat').value):null,longitude:$('cp-lon').value?Number($('cp-lon').value):null};
  await post('/market/evidence-review',{case:c,competitors:[entry]});competitors.push(entry);saveLedger();status('Sourced competitor record added.');
}));
$('review-market').addEventListener('click',withAction(async()=>{
  const r=await post('/market/evidence-review',{case:c,evidence,competitors});const o=$('market-output');o.textContent='';o.classList.remove('muted');
  o.append(el('p',`Review ledger SHA-256: ${r.ledger_sha256}`));
  const m=el('div',undefined,'metrics');m.append(metric('Evidence records',r.evidence_count),metric('Sourced competitors',r.competitor_count),metric('Assumptions still unverified',r.unverified_assumptions.length,'warn'),metric('Conflicting observations',r.conflicts.length,r.conflicts.length?'bad':'good'));o.append(m);
  o.append(el('h3','Evidence coverage'));o.append(table(Object.entries(r.assumption_coverage).map(([name,v])=>({name,...v})),[['Assumption','name'],['Model input',x=>number(x.model_value)],['Records','records'],['Measured source?',x=>x.has_observed_or_published?'Yes':'No']]));
  if(r.competitors.length){o.append(el('h3','Founder-sourced competitors'));o.append(table(r.competitors,[['Name','name'],['Category','category'],['Listed price',x=>x.public_price==null?'Unknown':money(x.public_price)],['Price vs us',x=>x.price_difference_pct==null?'Unknown':x.price_difference_pct+'%'],['Source','source_url']]));}
  if(r.conflicts.length)o.append(el('p',`Conflicting records: ${r.conflicts.map(x=>x.assumption).join(', ')}. Review before using.`, 'warn'));
  o.append(el('p',r.interpretation,'mini'));status('Review calculated without inventing observations.');
}));
$('clear-ledger').addEventListener('click',()=>{if(!confirm('Clear this session’s evidence and competitor records?'))return;evidence=[];competitors=[];saveLedger();$('market-output').textContent='Ledger cleared locally.'});
$('export-ledger').addEventListener('click',()=>{const blob=new Blob([JSON.stringify({case:c,evidence,competitors},null,2)],{type:'application/json'}),link=document.createElement('a');link.href=URL.createObjectURL(blob);link.download='venturetwin-evidence-ledger.json';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),500)});
$('example-question').addEventListener('click',()=>{$('question').value='What should I validate before investing money?'});
$('ask').addEventListener('click',withAction(async()=>{const r=await post('/copilot/ask',{case:c,question:$('question').value});const o=$('answer');o.textContent='';o.classList.remove('muted');o.append(el('p',r.answer),el('p',`Tools invoked: ${r.tools_called.join(', ')}; mode: ${r.mode}`,'mini'),el('p',r.limitations,'warn'))}));
$('bench').addEventListener('click',withAction(async()=>{const r=await fetch(API+'/evaluation/benchmarks');if(!r.ok)throw Error('Benchmark endpoint unavailable');const data=await r.json();const o=$('bench-output');o.textContent='';o.classList.remove('muted');o.append(table(data.evaluations,[['Fixture','name'],['Expected','expected'],['Observed','observed'],['Pass',x=>x.pass?'PASS':'FAIL']]));o.append(el('p',data.note,'mini'))}));

$('run-ops-mc').addEventListener('click',withAction(async()=>{
 const p={case:c,runs:10000,seed:42};
 for(const key of ['initial_inventory_units','reorder_quantity_units','reorder_point_units','maximum_storage_units','supplier_lead_months','supplier_credit_months','customer_collection_delay_months','loan_drawdown','monthly_loan_interest_rate','monthly_principal_payment'])p[key]=Number($(key).value);
 p.monthly_loan_interest_rate/=100;p.inventory_already_in_setup_cost=$('inventory_already_in_setup_cost').checked;
 const r=await post('/simulation/operations',p);const o=$('ops-output');o.textContent='';o.classList.remove('muted');
 const m=el('div',undefined,'metrics');m.append(metric('Cash shortfall frequency',(100*r.summary.cash_shortfall_frequency).toFixed(1)+'%'),metric('Stock bottleneck frequency',(100*r.summary.inventory_bottleneck_frequency).toFixed(1)+'%'),metric('Median closing cash',money(r.summary.closing_cash.p50)));o.append(m,table(r.monthly,[['Month','month'],['Cash P10',x=>money(x.cash.p10)],['Cash P50',x=>money(x.cash.p50)],['Cash P90',x=>money(x.cash.p90)],['Median stock',x=>number(x.inventory.p50)]]),el('p',r.disclaimer,'mini'));
}));
function operationalInput(){
 const p={case:c,runs:1000,seed:42};
 for(const key of ['initial_inventory_units','reorder_quantity_units','reorder_point_units','maximum_storage_units','supplier_lead_months','supplier_credit_months','customer_collection_delay_months','loan_drawdown','monthly_loan_interest_rate','monthly_principal_payment'])p[key]=Number($(key).value);
 p.monthly_loan_interest_rate/=100;p.inventory_already_in_setup_cost=$('inventory_already_in_setup_cost').checked;return p;
}
$('ops-attack').addEventListener('click',withAction(async()=>{
 const r=await post('/operations/attack',{plan:operationalInput()});const o=$('ops-output');o.replaceChildren(el('h3','Worst bounded operational shock'),el('p',`${r.evaluated} scenarios evaluated; ${100*r.worst.summary.cash_shortfall_frequency}% shortfall frequency`),el('pre',JSON.stringify(r.worst.shock,null,2)),el('p',r.limitations,'mini'));
}));
$('ops-rescue').addEventListener('click',withAction(async()=>{
 const r=await post('/operations/rescue',{plan:operationalInput()});const o=$('ops-output');o.replaceChildren(el('h3',r.recommended?'Recommended: '+r.recommended.action:'No feasible rescue within constraints'),table(r.candidates,[['Action','action'],['Upfront cost',x=>money(x.assumed_upfront_cost)],['Shortfall',x=>(100*x.summary.cash_shortfall_frequency).toFixed(1)+'%'],['Median cash',x=>money(x.summary.closing_cash.p50)],['Feasible',x=>x.feasible?'Yes':'No']]),el('p',r.limitations,'mini'));
}));
$('ops-rescue-timed').addEventListener('click',withAction(async()=>{
 const horizon=Number(c.months);const input=$('rescue-activation-month');input.max=String(horizon);
 const raw=input.value.trim(),activationMonth=Number(raw);
 if(!Number.isInteger(activationMonth)||activationMonth<1||activationMonth>horizon){status(`Enter a whole activation month from 1 to ${horizon}.`);input.focus();return}
 const leadInput=$('rescue-lead-time-months'),leadTimeMonths=Number(leadInput.value);
 if(!Number.isInteger(leadTimeMonths)||leadTimeMonths<0||leadTimeMonths>12){status('Enter a whole founder-assumed lead time from 0 to 12 months.');leadInput.focus();return}
 const r=await post('/operations/rescue/timed',{plan:operationalInput(),activation_month:activationMonth,lead_time_months:leadTimeMonths});const o=$('ops-output');
 const selected=r.recommended||r.candidates[0];
 const heading=r.recommended?'Recommended: '+r.recommended.action:'No feasible timed rescue within constraints';
 const monthly=selected?selected.monthly_cash_delta_p50.map((delta,i)=>({month:i+1,cash_delta:delta})):[];
 o.replaceChildren(el('h3',heading),el('p',`Timed operational rescue · commitment month ${r.activation_month} · founder-assumed lead ${r.lead_time_months} month(s); benefits begin in month ${r.activation_month+r.lead_time_months}.`),table(r.candidates,[['Action','action'],['Commitment month','activation_month'],['Lead (months)','lead_time_months'],['Benefit month',x=>x.effective_benefit_month>horizon?'Outside modeled horizon':x.effective_benefit_month],['Cost',x=>money(x.assumed_upfront_cost)],['Feasible',x=>x.feasible?'Yes':'No']]),el('h3',`Monthly cash effect · ${selected?.action||'no candidate'}`),table(monthly,[['Month','month'],['Cash change',x=>money(x.cash_delta)]]),el('p',r.limitations,'mini'));
}));
$('ops-proof').addEventListener('click',withAction(async()=>{
 const r=await post('/operations/proofs',operationalInput());const v=await post('/operations/proofs/verify',{certificate:r.certificate});const o=$('ops-output');o.replaceChildren(el('h3',v.valid?'Operational receipt verified':'Verification failed'),el('p','Saved run: '+r.run_id),el('p',r.certificate.digest_sha256));const b=el('button','Export JSON receipt');b.onclick=()=>{const url=URL.createObjectURL(new Blob([JSON.stringify(r.certificate,null,2)],{type:'application/json'}));const a=el('a');a.href=url;a.download='operational-proof.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),500)};o.append(b);
}));
