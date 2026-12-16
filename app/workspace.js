// Files are decoded by the loopback importer. The live model receives only the reviewed text.
let localMap=null, packets, allowLive=false;
function originLabel(span,location){
  if(!location)return;
  const label=document.createElement('small');
  label.className='origin';
  label.textContent=location.file+' · '+location.at;
  span.prepend(label);
}
function reviewReferences(entry){
  if(!entry.locations||!entry.raw.sources)return '';
  const {need,available,cash_limit,quotes}=entry.raw.sources;
  const fields=[['Buyer units',need],['Free stock',available],['Cash cap',cash_limit],...Object.entries(quotes||{})];
  const refs=fields.flatMap(([label,n])=>[n].flat().map(i=>[label,i])).filter(([,n])=>n&&entry.locations[n-1]).map(([label,n])=>{
    const ref=entry.locations[n-1];
    return label+' · '+ref.file+' · '+ref.at;
  });
  return refs.length?'Original draft sources (before edits)\n'+refs.join('\n'):'';
}
function busy(value){
  for(const id of ['manual','send','pick','text','names','importOpen','trialOpen','files','demo','useSample'])$(id).disabled=value;
}
function preview(packet){
  localMap=packet.locations;
  $('text').value=packet.text;
  $('activity').textContent=[...new Set(localMap.map(x=>x.file))].join('  ·  ')+'  /  '+localMap.length+' lines';
  $('message').textContent='';
  $('useSample').hidden=packet.text!==packets.demo.text;
  $('names').value=$('useSample').hidden?'':Object.keys(packets.demo.raw.quotes).join(', ');
}
async function importFiles(){
  const files=Array.from($('files').files);
  if(!files.length)return;
  busy(true);
  $('message').textContent='';
  $('useSample').hidden=true;
  $('text').value='';localMap=null;$('names').value='';
  $('activity').textContent='Reading files on this computer…';
  try{
    if(files.length>8||files.some(f=>f.size>128*1024))throw new Error('Choose up to 8 files of 128 KiB or less each.');
    files.sort((a,b)=>a.name<b.name?-1:a.name>b.name?1:0);
    const encoded=await Promise.all(files.map(async file=>{
      const array=new Uint8Array(await file.arrayBuffer());
      let binary='';
      for(let i=0;i<array.length;i+=8192)binary+=String.fromCharCode(...array.subarray(i,i+8192));
      return {name:file.name,bytes:btoa(binary)};
    }));
    preview(await post('/import',{files:encoded}));
  }catch(err){
    $('activity').textContent='';$('message').textContent=err.message;
  }finally{busy(false);$('files').value=''}
}

const sequences={
  A:['Q','R','S','T'], B:['R','Q','T','S'],
  C:['Q','R','S','T'], D:['R','Q','T','S']
};
let active=null,log=null,ticker;
const ms=()=>Math.round(performance.now());

function setupWorkspace(data){
  packets=data.packets;
  allowLive=data.live;
  busy(false);
  $('assist').options[1].disabled=!allowLive;
  $('importOpen').onclick=()=>{
    $('pick').value=allowLive?'live':'manual';
    $('pick').onchange();
  };
  $('files').onchange=importFiles;
  $('demo').onclick=()=>preview(packets.demo);
  $('useSample').onclick=()=>showNew({...packets.demo,locations:localMap});
  $('text').oninput=()=>{
    if(localMap)$('activity').textContent='Edited text · file references removed';
    localMap=null;$('useSample').hidden=true;
  };
  $('trialOpen').onclick=openStudy;
  $('exitStudy').onclick=exitStudy;
  $('startTrial').onclick=begin;
  $('skipTrial').onclick=()=>finish(null,'skipped');
  $('paperForm').onsubmit=submitPaper;
  $('trialSubmit').onclick=submitAssisted;
  $('exportTrial').onclick=exportLog;
  document.addEventListener('visibilitychange',()=>{
    if(active&&document.hidden)active.hidden_count++;
  });
  document.addEventListener('change',e=>{
    if(active&&e.target.matches('#fields input, #paperForm input'))active.changes++;
  });
  $('fields').addEventListener('click',e=>{if(active&&e.target.matches('.ref'))active.source_clicks++});
  window.addEventListener('beforeunload',e=>{
    if(active){e.preventDefault();e.returnValue=''}
  });
}
function openStudy(){
  revision++;
  $('nav').hidden=$('review').hidden=$('new').hidden=true;
  $('study').hidden=false;
  $('trialOpen').blur();
  if(!log||log.tasks.length===0)$('setup').hidden=false;
  updateStudy();
}
function updateStudy(){
  const count=log?.tasks.length||0;
  $('trialTitle').textContent=count===4?'Session complete':'Timed review';
  $('trialResult').textContent=log?log.tasks.map((t,i)=>
    (i+1)+' · '+t.method+' · '+(t.elapsed_ms/1000).toFixed(1)+' s · '+t.status).join('\n'):'';
  $('trialMessage').textContent=count===4?'Download the local record before closing. Accuracy requires separate scoring.':'';
  $('startTrial').textContent='Start task '+(count+1)+' of 4';
  $('startTrial').hidden=count===4;
  $('exportTrial').hidden=!count;
  $('timer').textContent='';
  $('skipTrial').hidden=true;
  $('exitStudy').hidden=false;
}
function exitStudy(){
  if(active)return;
  $('study').hidden=true;
  $('nav').hidden=false;
  $('pick').value=String(Math.max(0,samples.findIndex(item=>item.title==='Withdrawn quote')));
  $('pick').onchange();
}
function paintPaper(packet){
  $('paperForm').reset();
  $('paperText').replaceChildren();
  packet.text.split('\n').forEach((line,i)=>{
    const item=document.createElement('p');
    item.style.marginBottom='12px';
    item.textContent=line;
    originLabel(item,packet.locations[i]);
    $('paperText').append(item);
  });
  $('userSplit').replaceChildren();
  for(const name of Object.keys(packet.raw.quotes).sort()){
    const label=document.createElement('label'),input=document.createElement('input');
    label.textContent=name;input.type='number';input.min=0;input.required=true;
    input.dataset.vendor=name;label.append(input);$('userSplit').append(label);
  }
  $('paper').hidden=false;
}
async function begin(){
  if(active)return;
  if(!log)log={version:24,sequence:$('sequence').value,mode:$('assist').value,
    familiar:$('familiar').checked,automated:navigator.webdriver===true,tasks:[]};
  const i=log.tasks.length;
  if(i>=4)return;
  const id=sequences[log.sequence][i], packet=packets[id];
  const aided=['R','S'].includes(id)===['A','B'].includes(log.sequence);
  $('setup').hidden=$('startTrial').hidden=$('exitStudy').hidden=$('exportTrial').hidden=true;
  $('trialMessage').textContent=$('trialResult').textContent='';
  $('skipTrial').hidden=false;
  $('trialTitle').textContent='Task '+(i+1)+' of 4 · '+(aided?'Assisted review':'Manual calculation');
  window.scrollTo(0,0);
  active={id,method:aided?log.mode:'manual',start:ms(),hidden_count:0,source_clicks:0,changes:0,wait_ms:0};
  const render=()=>{$('timer').textContent=((ms()-active.start)/1000).toFixed(1)+' s'};
  render();ticker=setInterval(render,200);
  if(!aided){paintPaper(packet);return}
  const entry={...packet};
  if(log.mode==='live'){
    $('trialMessage').textContent='Reading with Qwen…';
    const currentTask=active;
    try{
      const result=await post('/extract',{text:packet.text,locations:packet.locations});
      if(active!==currentTask)return;
      active.wait_ms=ms()-active.start;
      active.tokens=result.tokens;
      Object.assign(entry,result,{live:true});
    }catch(err){
      if(active!==currentTask)return;
      active.wait_ms=ms()-active.start;
      finish(null,'request failed');$('trialMessage').textContent=err.message;return;
    }
    $('trialMessage').textContent='';
  }
  $('save').hidden=$('why').hidden=$('reset').hidden=true;
  $('trialSubmit').hidden=false;
  load(entry);
}
function submitPaper(event){
  event.preventDefault();
  if(active?.method!=='manual')return;
  const packs=Object.fromEntries([...$('userSplit').querySelectorAll('input')].map(i=>[i.dataset.vendor,+i.value]));
  finish({gap:+$('userGap').value,cash:cents(+$('userCash').value),packs,decision:$('userChoice').value},'submitted');
}
function submitAssisted(){
  if(!active||active.method==='manual'||$('trialSubmit').disabled||!totals)return;
  const packs=Object.fromEntries(rows.map((r,i)=>[r.name,totals.packs[i]]));
  finish({gap:totals.gap,cash:totals.cash,packs,decision:$('choice').selectedIndex===1?'hold':'review'},'submitted');
}
function finish(answer,status){
  if(!active)return;
  clearInterval(ticker);
  const {start,...task}=active;
  log.tasks.push({...task,elapsed_ms:ms()-start,status,answer});
  active=null;revision++;
  $('paper').hidden=$('review').hidden=$('trialSubmit').hidden=true;
  $('save').hidden=$('why').hidden=$('reset').hidden=false;
  updateStudy();window.scrollTo(0,0);
}
function exportLog(){
  const file=new Blob([JSON.stringify(log,null,2)+'\n'],{type:'application/json'});
  const a=document.createElement('a');a.href=URL.createObjectURL(file);a.download='offerdesk-'+log.sequence+'-'+Date.now()+'.json';
  a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
}

// The research trial uses the original cash-only task. Margin inputs are local.
function loadPricing(entry){
  const seed=entry.scenario;
  $('termsOrigin').textContent=seed?
    'Illustrative founder inputs · '+usd(seed.price)+' sale, '+usd(seed.unit_cost)+' stock cost, '+seed.target/100+'% target. These values are editable.':
    'Enter your own assumptions. These values stay on this computer.';
  $('pricing').hidden=!!active;
  $('enableMargin').checked=!!seed&&!active;
  $('salePrice').value=seed?(seed.price/100).toFixed(2):'';
  $('stockCost').value=seed?(seed.unit_cost/100).toFixed(2):'';
  $('targetPct').value=seed?seed.target/100:'';
  $('priority').value='target';
  $('reuse').checked=false;
}
function clearPricing(){
  const enabled=$('enableMargin').checked;
  $('assumptions').hidden=!enabled;
  $('marginPrompt').hidden=enabled;
  $('compareWrap').hidden=$('counter').hidden=$('ledger').hidden=true;
  $('cashTitle').textContent=enabled?'New spend · selected plan':'Minimum new spend · estimate';
  $('policy').textContent=$('reuse').checked?
    'Surplus is valued at the average new unit cost. All freight stays on this order. Cash paid is unchanged for the same split.':
    'This order absorbs the full purchase, including extra units. Check the box only if you expect to use the extras.';
}
function pricingInputs(facts){
  for(const [id,message] of [['salePrice','a positive selling price'],['stockCost','the cost of each unit already in stock'],['targetPct','a target from 0 to 99.99%']]){
    const el=$(id);
    if(id==='stockCost'&&!facts.available)continue;
    if(!el.disabled&&!el.validity.valid)throw new Error('Enter '+message+' to check margin, or return to cash only.');
  }
  return {price:cents(+$('salePrice').value),unit_cost:facts.available?cents(+$('stockCost').value):0,
          target:cents(+$('targetPct').value),priority:$('priority').value,reuse:$('reuse').checked};
}
function marginText(row,e){
  const rate=100*row.profit/e.revenue;
  const rounded=rate.toFixed(2);
  return (!row.meets&&+rounded>=e.target/100?'below ':'')+rounded+'%';
}
function renderPricing(result){
  const e=result.economics,plans=e.plans,chosen=plans[e.selected];
  const delta=cents(+$('cap').value)-chosen.cash;
  $('status').textContent=!chosen.affordable?'Hold · '+usd(-delta)+' over cap':
    !chosen.meets?'Hold · below '+e.target/100+'% target':'Target met · '+usd(delta)+' under cap';
  if(chosen.affordable&&chosen.meets&&delta===0)$('status').textContent='Target met · at cash cap';
  const ledger=$('ledger');
  ledger.replaceChildren();
  ledger.hidden=false;
  function line(label,value,style=''){
    const div=document.createElement('div'),v=document.createElement('strong');
    div.className='spread '+style;v.textContent=value;div.append(label,v);ledger.append(div);
  }
  line('Sales revenue',usd(e.revenue));
  line('Stock used · '+e.stock+' units',usd(e.stock_cost));
  line('New goods',usd(chosen.goods));
  line('Freight & fees',usd(chosen.fees));
  if(chosen.extra)line('Surplus value carried forward',usd(e.reuse?chosen.residual:0));
  line('Estimated order cost',usd(chosen.cost));
  line('Order profit',usd(chosen.profit)+' · '+marginText(chosen,e),'total'+(!chosen.meets?' negative':''));
  line('Unit price for '+e.target/100+'% margin',usd(chosen.floor));
  if(e.reuse&&chosen.extra)line('Profit if extras go unused',usd(chosen.profit-chosen.residual));
  $('variants').replaceChildren();
  if(chosen.extra&&e.minimum_reuse!==null){
    line('Units to reuse for target',e.minimum_reuse+' of '+chosen.extra);
  }
  const groups=new Map();
  for(const [id,title] of [['cash','Least cash'],['target','Meets target'],['cost','Top profit'],['extras','Fewest extras']]){
    const plan=plans[id];if(!plan)continue;
    const key=plan.packs.join(',');
    if(!groups.has(key))groups.set(key,{plan,titles:[]});
    groups.get(key).titles.push(title);
  }
  for(const plan of e.single){
    const key=plan.packs.join(',');
    if(!groups.has(key))groups.set(key,{plan,titles:['Single vendor']});
  }
  for(const [key,{plan,titles}] of groups){
    const row=document.createElement('tr'),name=document.createElement('td'),hint=document.createElement('small');
    const split=plan.packs.map((count,i)=>count?rows[i].name+' × '+count:'').filter(Boolean);
    if(key===chosen.packs.join(','))row.className='pick';
    hint.textContent=titles.join(' · ')+(plan.affordable?'':' · over cap');
    name.append(split.join(', ')||'Stock only',hint);row.append(name);
    for(const value of [usd(plan.cash),plan.extra,usd(plan.profit),marginText(plan,e)]){
      const td=document.createElement('td');td.textContent=value;row.append(td);
    }
    $('variants').append(row);
  }
  $('compareWrap').hidden=false;
  let text;
  if(!chosen.affordable){
    text='Even the lowest cash plan needs '+usd(-delta)+' more funding. A higher selling price alone does not cover this gap.';
  }else if(!chosen.meets){
    text='For this split, quote at least '+usd(chosen.floor)+' per unit ('+usd(chosen.floor-e.price)+' more) to reach '+e.target/100+'%.';
    if(plans.target?.affordable)text+=' Another split meets both limits. Select the target priority.';
    else if(plans.target)text+=' Keeping the current price would require a cash cap of at least '+usd(plans.target.cash)+'.';
  }else{
    text=chosen.extra&&e.reuse&&e.minimum_reuse?'To keep this margin target, verify a use for at least '+e.minimum_reuse+' of the '+chosen.extra+' extra units. ':'';
    const labels={supply:'supply falls short',cash:'spend exceeds the cap',margin:'the margin target is missed'};
    text+=(result.risks||[]).map(r=>'Without '+rows[r.index].name+', '+labels[r.issue]+'.').join(' ')||'Verify costs and delivery before replying.';
  }
  const now=usd(chosen.cash)+' · '+$('status').textContent;
  if(draft===null)draft=now;
  $('summary').textContent=chosen.affordable&&!chosen.meets?
    'Within the cash cap by '+usd(delta)+'. The selling price misses the margin target.':
    'Stock first · one fee per used vendor.';
  if(draft&&draft!==now)$('summary').textContent+=' Initial estimate: '+draft+'.';
  if(current.scenario&&current.scenario.price!==e.price){
    $('summary').textContent+=' Price scenario · '+usd(current.scenario.price)+' → '+usd(e.price)+' per unit. Confirm with the buyer.';
  }
  guidance(text);
  if(chosen.affordable&&!chosen.meets){
    $('counter').hidden=false;
    $('counter').textContent='Try '+usd(chosen.floor)+' per unit';
    $('counter').onclick=()=>{
      $('salePrice').value=(chosen.floor/100).toFixed(2);
      recalculate();
    };
  }
}
function noteLines(id){
  return Array.from($(id).children,row=>Array.from(row.childNodes,node=>node.textContent).join('   ')).join('\n');
}
function pricingNote(){
  if(!$('enableMargin').checked)return 'Cash only · margin not assessed';
  const e=totals?.economics;
  if(!e)return 'Margin unresolved';
  return ['Scenario · sale '+usd(e.price)+' per unit'+(e.stock?' · stock cost '+usd(e.unit_cost)+' per unit':''),
    current.scenario?'Original illustrative price '+usd(current.scenario.price)+' per unit. Confirm any change with the buyer.':'Verify assumptions before quoting.',
    'Target '+e.target/100+'% · '+(e.reuse?'reuse surplus at average goods cost':'charge all surplus to order'),
    noteLines('ledger')].join('\n');
}

function orderFacts(){
  return {need:+$('need').value,available:+$('stock').value,cash_limit:cents(+$('cap').value),
    quotes:rows.map(({use,inputs})=>use.checked?inputs.map((el,i)=>i===1||i===2?cents(+el.value):+el.value):null)};
}
function inputIssues(skip=new Set()){
  const questions={
    need:'Confirm the buyer’s full order quantity.',
    stock:'Confirm which inventory figure is available for this order.',
    cap:'Ask finance for the approved cash limit in USD.'
  };
  const issues=[];
  for(const id of Object.keys(questions)){
    if(!skip.has(id)&&!$(id).validity.valid)issues.push(questions[id]);
  }
  for(const {name,use,inputs} of rows){
    if(!use.checked)continue;
    const bad=inputs.filter(el=>!el.validity.valid).map(el=>el.getAttribute('aria-label').slice(name.length+1));
    if(bad.length)issues.push('Confirm '+name+' '+bad.join(', ')+' or exclude the quote before calculating.');
    else if(+inputs[3].value>+inputs[4].value)issues.push('Check '+name+' minimum and maximum packs.');
  }
  if($('enableMargin').checked){
    for(const [id,field] of [['salePrice','sale price'],['stockCost','unit stock cost'],['targetPct','target margin']]){
      if(id==='stockCost'&&!skip.has('stock')&&+$('stock').value===0)continue;
      if(!$(id).disabled&&!$(id).validity.valid)issues.push('Check the '+field+' or return to cash only.');
    }
  }
  return issues;
}
