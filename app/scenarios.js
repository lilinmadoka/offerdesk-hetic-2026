// Candidates are hints for unresolved fields only. Never write them into the order.
const dimensions=[
  {id:'need',field:'need',label:'Buyer units',owner:'the buyer',min:1,
   pattern:/(?:总共要|共需|要货|采购数量|订购|需求量|订单数量|订货量|需要|共计|\b(?:needs?|wants?|asks? for|requests?|ordered|order quantity|buyer units|please send|total quantity))\s*[:：]?\s*(\d{1,9})(?!\d|[.,:]\d)/gi},
  {id:'stock',field:'available',label:'Free stock',owner:'the warehouse',min:0,
   pattern:/(?:可用库存|可调库存|可用数量|可用|可调|\b(?:available(?: stock| units)?|free(?: [a-z-]+)?|unreserved stock))\s*[:：]?\s*(\d{1,9})(?!\d|[.,:]\d)/gi},
  {id:'cap',field:'cash_limit',label:'Cash cap ($)',owner:'finance',min:0,
   pattern:/(?:预算(?:上限)?|支出上限|\b(?:cash cap|budget|spending (?:limit|cap)|cash limit|approved cap))\s*[:：]?\s*(?:USD\s*|\$)?(\d{1,10}(?:\.\d{1,2})?)(?!\d|[.,]\d)/gi}
];
let axes=[], scenarioRevision=0, scenarioTimer, comparison='';
function candidates(entry,d){
  if(entry.raw[d.field]!=null)return [];
  const hits=new Map();
  const lines=entry.text.split(/\r?\n/).map(s=>s.trim()).filter(Boolean);
  lines.forEach((line,i)=>{
    if(d.id==='cap'&&/expired|previous|last event|过期|作废/i.test(line))return;
    for(const match of line.matchAll(d.pattern)){
      const value=+match[1];
      if(value>=d.min&&!hits.has(value))hits.set(value,{value,line:i+1});
    }
  });
  return hits.size>=2?[...hits.values()]:[];
}
function origin(n){
  const ref=current.locations?.[n-1];
  return ref?ref.file+' · '+ref.at:'L'+n;
}
function initScenarios(entry){
  $('axes').replaceChildren();
  $('scenarioPanel').hidden=!!active;
  axes=dimensions.map(d=>{
    const hints=candidates(entry,d);
    const div=document.createElement('div'),label=document.createElement('label'),box=document.createElement('input');
    div.className='axis';
    box.type='checkbox';box.checked=hints.length===2;
    label.append(box,d.label);div.append(label);
    const inputs=['A','B'].map((suffix,i)=>{
      const input=document.createElement('input');
      input.type='number';input.min=d.min;input.step=d.id==='cap'?0.01:1;input.required=true;
      input.placeholder=suffix;input.setAttribute('aria-label',d.label+' '+suffix);
      input.value=hints.length===2?hints[i].value:i===0?$(d.id).value:'';
      input.disabled=!box.checked;
      div.append(input);
      return input;
    });
    if(hints.length){
      const trace=document.createElement('div');trace.className='trace';
      trace.append('Check reported values');
      for(const h of hints){
        trace.append('  ·  '+h.value);
        linkSource(trace,h.line);
      }
      div.append(trace);
    }
    $('axes').append(div);
    return {...d,box,inputs,hints};
  });
  $('whatIf').open=axes.some(d=>d.hints.length>0)&&!active;
  $('axes').oninput=()=>{
    for(const d of axes)for(const el of d.inputs)el.disabled=!d.box.checked;
    compareScenarios();
  };
}
function scenarioNote(){
  const sources=axes.filter(d=>d.hints.length).map(d=>
    d.label+' · reported candidates to check · '+d.hints.map(h=>h.value+' ('+origin(h.line)+')').join(' / '));
  return [...sources,comparison].filter(Boolean).join('\n');
}
function compareScenarios(){
  const turn=++scenarioRevision;
  clearTimeout(scenarioTimer);
  $('outcomes').replaceChildren();
  $('outcomes').removeAttribute('aria-busy');
  $('save').disabled=$('status').textContent==='Checking inputs…';
  for(const d of axes){
    if(!d.box.checked&&!d.hints.length)d.inputs[0].value=$(d.id).value;
  }
  $('saved').textContent='';$('download').hidden=true;
  comparison='';
  const selected=axes.filter(d=>d.box.checked);
  $('stockCost').disabled=$('stock').value==='0'&&!selected.some(d=>d.id==='stock');
  $('scenarioCount').textContent=selected.length?2**selected.length+' scenarios':'What if?';
  $('advice').textContent='';
  if(active||!selected.length)return;
  const missing=selected.filter(d=>d.inputs.some(el=>!el.validity.valid)||+d.inputs[0].value===+d.inputs[1].value);
  if(missing.length){
    $('advice').textContent='Enter two different valid values for '+missing.map(d=>d.label).join(', ')+'.';return;
  }
  const issues=inputIssues(new Set(selected.map(d=>d.id)));
  if(issues.length){
    $('advice').textContent=issues.join(' ');return;
  }
  const options=selected.reduce((cases,d)=>cases.flatMap(c=>d.inputs.map(el=>({
    ...c,[d.field]:d.id==='cap'?cents(+el.value):+el.value
  }))),[{}]);
  $('advice').textContent='Comparing local purchases…';
  $('outcomes').setAttribute('aria-busy','true');
  $('save').disabled=true;
  scenarioTimer=setTimeout(async()=>{
    try{
      const base=orderFacts();
      const results=[];
      for(const option of options){
        if(turn!==scenarioRevision)return;
        const facts={...base,...option};
        if($('enableMargin').checked)facts.economics=pricingInputs(facts);
        const plan=await post('/plan',facts);
        results.push({facts,plan,option});
      }
      if(turn!==scenarioRevision)return;
      const limit=await decisionLimit(selected,results,turn).catch(()=>'');
      if(turn!==scenarioRevision)return;
      showScenarios(selected,results,limit);
    }catch(error){
      if(turn!==scenarioRevision)return;
      $('outcomes').replaceChildren();
      comparison='Comparison unavailable. '+error.message;
      $('advice').textContent=comparison;
    }
    $('outcomes').removeAttribute('aria-busy');
    controls();
  },160);
}
function showScenarios(selected,results,limit){
  const notes=['What-if scenarios · estimates only · original order unchanged'];
  const econ=results[0].facts.economics;
  if(econ)notes.push('Scenario assumptions · sale '+usd(econ.price)+' · stock cost '+usd(cents(+$('stockCost').value))+
    ' · target '+econ.target/100+'% · '+(econ.reuse?'reuse surplus':'no surplus credit')+' · '+$('priority').selectedOptions[0].textContent);
  for(const {facts,plan,option} of results){
    const card=document.createElement('div'),lines=[];
    card.className='outcome'+(plan.decision==='review'?'':' stop');
    function line(tag,text){
      const el=document.createElement(tag);el.textContent=text;card.append(el);lines.push(text);
    }
    line('b',selected.map(d=>d.label+' '+(d.id==='cap'?usd(option[d.field]):option[d.field])).join(' · '));
    if(plan.cash===null){
      line('strong',plan.shortfall+' unit'+(plan.shortfall===1?'':'s')+' short');
      line('b','Hold · insufficient supply');
      line('span','Gap '+plan.gap+' · maximum supply '+(plan.gap-plan.shortfall));
    }else{
      const remaining=facts.cash_limit-plan.cash;
      line('strong',usd(plan.cash));
      const e=plan.economics;
      const status=remaining<0?'Hold · '+usd(-remaining)+' over cap':plan.decision==='review'?
        (e?'Target met':'Within cap')+' · '+usd(remaining)+' left':'Hold · below target';
      line('b',status);
      const split=plan.packs.map((n,i)=>n?rows[i].name+' × '+n:'').filter(Boolean);
      line('span','Gap '+plan.gap+' · '+(split.length?'Packs · '+split.join(', '):'Stock only'));
      if(e){
        const row=e.plans[e.selected];
        line('span','Profit '+usd(row.profit)+' · '+marginText(row,e)+' margin');
      }
    }
    $('outcomes').append(card);
    notes.push(lines.join(' | '));
  }
  const pivotal=selected.filter(d=>results.some(a=>results.some(b=>
    a.plan.decision!==b.plan.decision&&selected.every(other=>other===d||a.option[other.field]===b.option[other.field]))));
  const owners=(pivotal.length?pivotal:selected).map(d=>d.owner).join(' and ');
  const advice=limit||(pivotal.length?'Confirm with '+owners+'. These values can change whether the order qualifies for review.':
    'All scenarios '+(results[0].plan.decision==='review'?'fit the selected checks.':'require a hold.')+' Verify assumptions with '+owners+'.');
  $('advice').textContent=advice;
  comparison=[...notes,advice].join('\n');
}

// With fixed quotes and no profit target, covering a smaller gap never costs more.
// Search only between two tested values that give opposite decisions.
async function decisionLimit(selected,results,turn){
  if(selected.length!==1||results[0].facts.economics||results[0].plan.decision===results[1].plan.decision)return '';
  const d=selected[0];
  const pass=results.find(r=>r.plan.decision==='review');
  if(d.id==='cap')return 'Ask finance to confirm a spending cap of at least '+usd(pass.plan.cash)+'.';
  let ok=pass.option[d.field],fail=results.find(r=>r!==pass).option[d.field];
  if(Math.abs(ok-fail)>10000)return '';
  while(Math.abs(ok-fail)>1){
    if(turn!==scenarioRevision)return '';
    const mid=Math.floor((ok+fail)/2);
    const plan=await post('/plan',{...pass.facts,[d.field]:mid});
    if(plan.decision==='review')ok=mid;
    else fail=mid;
  }
  const units=ok===1?' unit':' units';
  return d.id==='need'?'Confirm the quantity with the buyer. The current budget and quotes cover at most '+ok+units+'.':
    'Ask the warehouse to confirm at least '+ok+units+' of free stock to stay within budget.';
}

// A negotiation proposal has no effect on the signed order or approval.
function compareQuantity(ordered,reduced){
  const axis=axes.find(d=>d.id==='need');
  axis.box.checked=true;
  axis.inputs[0].value=ordered;
  axis.inputs[1].value=reduced;
  $('whatIf').open=true;
  axis.box.dispatchEvent(new Event('input',{bubbles:true}));
  $('scenarioPanel').scrollIntoView({block:'start'});
}
