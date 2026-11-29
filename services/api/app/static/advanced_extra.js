'use strict';
/* Explicit, source-specific model revisions; not automatic promotion of listings. */
const originalSaveLedger = saveLedger;
saveLedger = function(){
  originalSaveLedger();
  const select=document.getElementById('record-choice');
  select.textContent='';
  evidence.forEach((item,i)=>{
    if(!['observed','published_statistic'].includes(item.kind))return;
    const option=document.createElement('option');
    option.value=String(i);
    option.textContent=`${item.assumption} · ${item.value} ${item.unit} (${item.kind})`;
    select.append(option);
  });
};
saveLedger();
$('apply-record').addEventListener('click',withAction(async()=>{
  const index=Number($('record-choice').value),item=evidence[index];
  if(!item)throw Error('Choose an observed or published record first.');
  if(!confirm(`Apply ${item.value} ${item.unit} to ${item.assumption}? Other assumptions stay unchanged.`))return;
  const result=await post('/evidence/apply-record',{case:c,item,confirm_update:true});
  c=result.new_case;
  sessionStorage.setItem('vt-case',JSON.stringify(c));
  const revisions=JSON.parse(sessionStorage.getItem('vt-applied-evidence')||'[]');
  revisions.push({revision_id:result.revision_id,assumption:result.assumption,source_digest_sha256:result.source_digest_sha256,source:result.source});
  sessionStorage.setItem('vt-applied-evidence',JSON.stringify(revisions));
  status(`Applied ${result.assumption}: closing cash ${money(result.old_closing_cash)} to ${money(result.new_closing_cash)}. Prior runs preserved.`);
}));
