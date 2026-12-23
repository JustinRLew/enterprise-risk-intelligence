'use strict';
const $=id=>document.getElementById(id);
const put=(id,value)=>{$(id).textContent=value;};
function el(tag,label='',cls=''){
  const node=document.createElement(tag);
  node.textContent=label;
  node.className=cls;
  return node;
}
const pill=label=>el('span',label,'pill '+label);
const band=n=>n<=4?'Low':n<=9?'Moderate':n<=15?'High':'Critical';
const unit=r=>r.unit==='%'?'%':'';
const val=r=>r.values.at(-1)==null?'Missing':r.values.at(-1)+unit(r);
let data,selected,rows,events=[];
const state=r=>events.filter(e=>e.risk===r.id).at(-1)?.decision||'Unreviewed';
const transitions=new Map([
  ['Unreviewed',['Challenge raised','Escalated','No challenge']],
  ['Challenge raised',['Response received','Escalated']],
  ['Response received',['Closed after review','Challenge raised','Escalated']],
  ['Escalated',['Response received']],
  ['Closed after review',['Challenge raised']],
  ['No challenge',['Challenge raised']]
]);
function totals(){
  return [['Risks in scope',rows.length],
    ['Rating challenges',rows.filter(r=>r.priority==='Challenge').length],
    ['KRI breaches',rows.filter(r=>r.status==='Breach').length],
    ['Overdue findings',rows.reduce((n,r)=>n+r.overdue.length,0)]];
}
function load(bundle,label){
  if(!Array.isArray(bundle.rows)||!bundle.rows.length||!Array.isArray(bundle.dates)||bundle.dates.length!==6||
     !bundle.rows.every(r=>Array.isArray(r.values)&&r.values.length===6&&r.values.every(x=>x===null||Number.isFinite(x))&&
       Array.isArray(r.findings)&&Array.isArray(r.overdue)&&Array.isArray(r.questions)&&
       r.questions.every(q=>Array.isArray(q.refs))&&Array.isArray(r.counts)&&typeof r.id==='string'))throw Error();
  data=bundle;events=[];
  put('mode',label);
  put('asof','Reporting date · '+data.as_of+'   /   Residual ratings supplied by management');
  $('domain').replaceChildren(new Option('All domains',''),...[...new Set(data.rows.map(r=>r.domain))].map(d=>new Option(d,d)));
  put('error','');
  render();
}
function render(){
  rows=data.rows.filter(r=>!$('domain').value||r.domain===$('domain').value);
  $('metrics').replaceChildren(...totals().map(([label,n])=>{
    const card=el('div',label);
    card.append(el('strong',n));
    return card;
  }));
  $('queue').replaceChildren();
  for(const r of rows){
    const b=el('button','','entry'),line=el('div');
    b.value=r.id;
    line.append(el('strong',r.risk),pill(r.priority));
    b.append(line,el('p',[r.id,r.domain,r.rating+' residual',state(r)].join(' · ')));
    b.onclick=()=>select(r,true);
    $('queue').append(b);
  }
  drawMatrix();
  select(rows.find(r=>r.id===selected?.id)||rows[0]);
}
function drawMatrix(){
  const matrix=$('matrix');
  matrix.replaceChildren();
  $('cell').replaceChildren();
  $('legend').replaceChildren(...['Low','Moderate','High','Critical'].map(pill));
  const title=el('strong','Likelihood ↑   /   Impact →');
  title.style.gridColumn='1 / -1';
  matrix.append(title);
  for(let l=5;l>=1;l--){
    matrix.append(el('span',l));
    for(let i=1;i<=5;i++){
      const hits=rows.filter(r=>r.likelihood===l&&r.impact===i);
      const b=el('button',hits.length||'·',band(l*i));
      b.disabled=!hits.length;
      b.setAttribute('aria-label','Likelihood '+l+', impact '+i+', '+hits.length+' risks');
      b.onclick=()=>$('cell').replaceChildren(...hits.map(r=>{
        const link=el('button',r.id+' '+r.risk);
        link.onclick=()=>{select(r);$('detail').scrollIntoView();};
        return link;
      }));
      matrix.append(b);
    }
  }
  for(const x of ['',1,2,3,4,5])matrix.append(el('span',x));
}
function drawTrend(r){
  put('indicator',r.indicator);
  put('value',val(r));
  const sign=r.adverse==='up'?1:-1;
  const plot=$('plot');
  plot.replaceChildren();
  const ceiling=Math.max(1,...r.values.filter(Number.isFinite),r.breach,r.warning);
  const labels=[];
  r.values.forEach((n,i)=>{
    const date=data.dates[i];
    const cls=n===null?'':n*sign>=r.breach*sign?'alert':n*sign>=r.warning*sign?'watch':'';
    const bar=el('div','','column '+cls);
    bar.style.height=(n===null?0:Math.max(0,n/ceiling*82))+'%';
    const month=new Date(date+'T00:00:00Z').toLocaleString('en',{month:'short',timeZone:'UTC'});
    bar.append(el('span',n??'N/A','reading'),el('span',month,'month'));
    bar.title=r.id+'/'+date.slice(0,7)+' · '+(n??'Missing');
    labels.push(bar.title);
    plot.append(bar);
  });
  plot.setAttribute('aria-label',labels.join(', '));
  const op=sign===1?'≥':'≤';
  put('threshold','Watch '+op+' '+r.warning+unit(r)+'   ·   Breach '+op+' '+r.breach+unit(r)+
    (r.trend?'   ·   Two consecutive adverse changes':''));
}
function select(r,jump=false){
  selected=r;
  document.querySelectorAll('.entry').forEach(b=>b.setAttribute('aria-pressed',b.value===r.id));
  put('riskId',r.id+' / '+r.domain.toUpperCase());
  $('signal').replaceChildren(pill(r.status));
  put('name',r.risk);
  put('owner','Accountable team · '+r.owner);
  put('rating','Management: '+r.rating+' ('+r.likelihood+' × '+r.impact+' = '+r.score+')   ·   Review priority: '+r.priority);
  drawTrend(r);
  put('backlog',r.findings.length+' open · '+r.overdue.length+' overdue');
  $('findings').replaceChildren();
  for(const f of r.findings){
    const row=el('div','','finding');
    row.append(el('code',f.id),el('span',f.title+' ('+f.severity+')'),el(r.overdue.includes(f.id)?'em':'time',f.due));
    $('findings').append(row);
  }
  if(!r.findings.length)$('findings').append(el('p','No open findings on the reporting date.'));
  put('model',r.selection);
  $('questions').replaceChildren();
  for(const q of r.questions){
    const box=el('details');
    box.open=q===r.questions[0]||q.id===r.focus;
    box.append(el('summary',q.reason+(q.id===r.focus?' · Suggested':'')),el('p',q.text),el('code',q.refs.join(' · ')));
    if(q.reason==='Growing backlog')box.append(el('p','Open findings by month: '+r.counts.join(' → ')));
    $('questions').append(box);
  }
  if(!r.questions.length)$('questions').append(el('p','No rule triggered. Verify the source records before concluding.'));
  put('state',state(r));
  $('history').replaceChildren(...events.filter(e=>e.risk===r.id).map(e=>el('p',[e.at,e.actor,e.decision,e.reason].join(' · '))));
  if(jump && innerWidth<=850)$('detail').scrollIntoView();
}
function download(name,body){
  const a=el('a');
  a.href=URL.createObjectURL(new Blob([body],{type:name.endsWith('.json')?'application/json':'text/plain'}));
  a.download=name;a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),2000);
}
function brief(){
  const highlighted=rows.filter(r=>r.priority!=='Routine');
  return ['As of '+data.as_of+' · '+($('domain').value||'All domains'),
    totals().map(([k,v])=>k+': '+v).join('   /   '),
    'Committee decision requested: confirm next actions and accountable teams for outstanding exceptions.',
    ...highlighted.map(r=>r.id+' · '+r.risk+' · '+r.owner+'\n'+r.rating+' residual. '+r.status+' ('+val(r)+'). '+
      r.overdue.length+' overdue. '+state(r)+'. '+r.questions[0].text),
    'Reviewer actions: '+events.filter(e=>rows.some(r=>r.id===e.risk)).length+
    '. Review priority does not change the residual rating.'];
}
$('domain').onchange=render;
$('review').onclick=()=>{
  const current=state(selected);
  put('reviewTitle',selected.id+' · '+selected.risk);
  put('step','Current state: '+current);
  $('decision').replaceChildren(...transitions.get(current).map(d=>new Option(d,d)));
  $('reason').value='';
  $('editor').showModal();
};
$('cancel').onclick=()=>$('editor').close();
$('save').onsubmit=e=>{
  e.preventDefault();
  const reason=$('reason').value.trim();
  if(reason.length<8){$('reason').value=reason;$('reason').reportValidity();return;}
  events.push({risk:selected.id,actor:$('actor').value,decision:$('decision').value,reason,at:new Date().toISOString()});
  $('editor').close();render();
};
$('brief').onclick=()=>{
  $('summary').replaceChildren(...brief().map((s,i)=>el(i===0?'h3':'p',s)));
  $('report').showModal();
};
$('close').onclick=()=>$('report').close();
$('download').onclick=()=>download('committee-brief.txt',brief().join('\n\n'));
$('export').onclick=()=>download('review.json',JSON.stringify({portfolio:data,events},null,2));
$('upload').onchange=async e=>{
  const file=e.target.files[0];e.target.value='';
  if(!file || (events.length&&!confirm('Opening a portfolio clears review history. Continue?')))return;
  try{
    if(file.size>5000000)throw Error();
    load(JSON.parse(await file.text()),'Local portfolio');
  }catch{put('error','Choose a portfolio.json from risk.py under 5 MB.');}
};
fetch('portfolio.json').then(r=>r.json()).then(r=>load(r,'Synthetic portfolio'))
  .catch(()=>put('error','Unable to load the sample. Open a local portfolio instead.'));
