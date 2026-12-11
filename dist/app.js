const $ = id => document.getElementById(id);
const fmt = (n, d = 1) => n == null || !Number.isFinite(Number(n)) ? '—' : Number(n).toLocaleString('en-US', { maximumFractionDigits: d, minimumFractionDigits: d });
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;' }[c]));
const pct = n => n == null ? 'Not reported' : fmt(n) + '%';
const short = (s, n) => s.length > n ? s.slice(0, n - 1) + '…' : s;
const GROUPS = ['animal','cereals','roots','pulses','vegetables','fruit'];
const PRIMARY = '#b95035', SECONDARY = '#365d9a';
let data;
try {
  const response = await fetch('./evidence.json');
  if (!response.ok) throw Error('HTTP ' + response.status);
  data = await response.json();
  if (!Array.isArray(data.profiles) || !data.profiles.length) throw Error('No profiles found');
} catch (e) {
  $('status').textContent = 'Unable to load the data. Please reload the page.';
  $('comparison').innerHTML = '<p class="error-text" role="alert">Data could not be loaded. Check your connection and reload the page.</p>';
  for (const id of ['year','country','compare','swap','color','commodity','remove']) $(id).disabled = true;
  throw e;
}
let year = 2023, m49 = 724, compareId = 203, compareAuto = false, commodity = 'wheat';
let active, comparison, serial = 0, worker = null, trade = [], compareTrade = [], shared = [], tradeKey = '';
const years = [...new Set(data.profiles.map(p => p.year))].sort((a,b) => b-a);
const byYear = new Map(years.map(y => [y, data.profiles.filter(p => p.year === y).sort((a,b) => a.country.localeCompare(b.country))]));
$('year').innerHTML = years.map(y => '<option>' + y + '</option>').join('');
year = years.includes(year) ? year : years[0]; $('year').value = year;
$('countryCount').textContent = data.stats.coverage.countries;
$('yearCount').textContent = years.length;
$('edgeCount').textContent = data.counts.relationships.toLocaleString();
const median = a => { a = [...a].sort((x,y) => x-y); return (a[Math.floor((a.length-1)/2)] + a[Math.ceil((a.length-1)/2)]) / 2; };
const option = p => '<option value="' + p.m49 + '">' + esc(p.country) + '</option>';
function options() {
  const arr = byYear.get(year);
  if (!arr.some(p => p.m49 === m49)) m49 = arr[0].m49;
  active = arr.find(p => p.m49 === m49);
  const others = arr.filter(p => p.m49 !== m49);
  if (compareAuto || !others.some(p => p.m49 === compareId)) {
    compareId = active.peers.find(p => others.some(o => o.m49 === p.m49))?.m49 ?? others[0]?.m49 ?? null;
  }
  comparison = others.find(p => p.m49 === compareId);
  $('country').innerHTML = arr.map(option).join(''); $('country').value = m49;
  $('compare').innerHTML = others.map(option).join(''); $('compare').value = compareId ?? '';
  $('swap').disabled = !comparison; $('compare').disabled = !comparison;
  return arr;
}
function legend() {
  return '<div class="comparison-legend"><span><i class="primary-dot"></i>' + esc(active.country) + '</span>' +
    (comparison ? '<span><i class="compare-dot"></i>' + esc(comparison.country) + '</span>' : '') + '</div>';
}
function scatter(arr) {
  let min = Math.min(1400, Math.floor(Math.min(...arr.map(p => p.kcal))/500)*500);
  let max = Math.max(min+500, Math.ceil(Math.max(...arr.map(p => p.kcal))/500)*500);
  const ymax = Math.max(70, Math.ceil(Math.max(...arr.map(p => p.anemia))/10)*10);
  const X = v => 65 + (v-min)/(max-min)*695, Y = v => 390-v/ymax*330;
  const k = median(arr.map(p => p.kcal)), a = median(arr.map(p => p.anemia));
  let s = '<svg viewBox="0 0 800 445" role="group" aria-label="Interactive country scatterplot">';
  for (let y=0;y<=ymax;y+=10) s += '<line x1="65" x2="760" y1="'+Y(y)+'" y2="'+Y(y)+'" stroke="#e1e5db"/><text x="54" y="'+(Y(y)+4)+'" text-anchor="end" font-size="12" fill="#52645a">'+y+'%</text>';
  for (let x=min;x<=max;x+=500) s += '<text x="'+X(x)+'" y="410" text-anchor="middle" font-size="12" fill="#52645a">'+x+'</text>';
  s += '<text x="65" y="35" font-size="13" fill="#52645a">Anaemia prevalence in women 15–49 (%)</text><text x="410" y="435" text-anchor="middle" font-size="13" fill="#52645a">Food energy available (kcal/person/day)</text><path d="M '+X(k)+' 60 V 390 M 65 '+Y(a)+' H 760" fill="none" stroke="#718776" stroke-dasharray="5 6"/>';
  const key = $('color').value;
  const sorted = [...arr].sort((p,q) => Number(p.m49===m49 || p.m49===compareId)-Number(q.m49===m49 || q.m49===compareId));
  for (const p of sorted) {
    const v = p[key] ?? 0;
    const color = p[key] == null ? '#a8aba7' : key==='animal' ? 'hsl(150,'+(20+Math.min(v*2,65))+'%,'+(75-Math.min(v*1.4,44))+'%)' : key==='cereals' ? 'hsl(25,65%,'+(85-Math.min(v*.7,45))+'%)' : 'hsl(8,65%,'+(85-Math.min(v*.7,50))+'%)';
    const selected = p.m49===m49, secondary = p.m49===compareId, picked=selected||secondary;
    s += '<circle class="point '+(selected?'primary':secondary?'secondary':'')+'" tabindex="0" role="button" aria-label="'+esc(p.country)+'" data-country="'+p.m49+'" cx="'+X(p.kcal)+'" cy="'+Y(p.anemia)+'" r="'+(picked?8:4.7)+'" fill="'+(selected?PRIMARY:secondary?SECONDARY:color)+'" stroke="'+(picked?'#172620':'#fff')+'" stroke-width="'+(picked?2:1)+'"><title>'+esc(p.country)+' · '+fmt(p.anemia)+'% · '+fmt(p.kcal,0)+' kcal</title></circle>';
  }
  $('scatterchart').innerHTML = s + '</svg>' + legend();
  $('scattercaption').textContent = arr.length+' countries · '+year+' · sample median '+fmt(k,0)+' kcal/person/day and '+fmt(a)+'% anaemia. Darker background points = higher selected measure; grey = missing.';
  for (const el of $('scatterchart').querySelectorAll('[data-country]')) bindAction(el, () => setCountry(+el.dataset.country,true));
}
function bindAction(el, action) {
  el.onclick = action;
  el.onkeydown = e => { if (e.key==='Enter' || e.key===' ') {e.preventDefault();action();} };
}
function metrics() {
  $('selectedStats').innerHTML = [
    ['Country to explore',active.country],['Anaemia',fmt(active.anemia)+'%'],
    ['WHO uncertainty interval',fmt(active.low)+'–'+fmt(active.high)+'%'],
    ['Food energy',fmt(active.kcal,0)+' kcal']
  ].map(([k,v]) => '<div><span>'+esc(k)+'</span><b>'+esc(v)+'</b></div>').join('');
}
function table(rows) {
  return '<div class="table-scroll"><table class="compare-table"><thead><tr><th scope="col">Measure</th><th scope="col">'+esc(active.country)+'</th><th scope="col">'+esc(comparison?.country??'—')+'</th></tr></thead><tbody>'+
    rows.map(([name,a,b]) => '<tr><th scope="row">'+esc(name)+'</th><td>'+esc(a)+'</td><td>'+esc(b)+'</td></tr>').join('')+'</tbody></table></div>';
}
function compareMetrics() {
  if (!comparison) { $('comparison').innerHTML = '<h3>Compare countries</h3><p>No second country is available for this year.</p>'; return; }
  const gap = Math.abs(active.anemia-comparison.anemia), energyGap=Math.abs(active.kcal-comparison.kcal);
  const higher=active.anemia>=comparison.anemia?active:comparison;
  const gapText=gap<.05?'The estimated anaemia prevalence is the same.':esc(higher.country)+' has an estimated prevalence '+fmt(gap)+' percentage points higher.';
  $('comparison').innerHTML = '<h3>Two-country comparison · '+year+'</h3>'+legend()+table([
    ['Anaemia prevalence',pct(active.anemia),pct(comparison.anemia)],
    ['WHO uncertainty interval',fmt(active.low)+'–'+fmt(active.high)+'%',fmt(comparison.low)+'–'+fmt(comparison.high)+'%'],
    ['Food energy (kcal/person/day)',fmt(active.kcal,0),fmt(comparison.kcal,0)],
    ['Animal-product calorie share',pct(active.animal),pct(comparison.animal)],
    ['Cereal calorie share',pct(active.cereals),pct(comparison.cereals)]
  ])+'<p class="comparison-note"><strong>Difference:</strong> '+gapText+' Food energy differs by '+fmt(energyGap,0)+' kcal/person/day. Descriptive estimates, not a causal comparison or a significance test.</p>';
}
function bars(rows, max=100) {
  return rows.map(([name,value,label,color]) => '<div class="bar-row"><div class="bar-label"><span>'+esc(name)+'</span><strong>'+esc(label??pct(value))+'</strong></div><div class="bar-track"><div class="bar" style="width:'+Math.max(0,Math.min(100,100*(value??0)/max))+'%;background:'+(color||'#245d4c')+'"></div></div></div>').join('');
}
function renderConnections(foods, peers, second) {
  const group = foods.filter(f => GROUPS.includes(f.code)).sort((a,b) => (b.share??-1)-(a.share??-1));
  $('foods').innerHTML = bars(group.map(f=>[f.food,f.share,pct(f.share)])) || '<p>No food group data.</p>';
  $('peers').innerHTML = peers.map(p => '<div class="peer-row"><button class="peerbtn" data-peer="'+p.m49+'" title="Explore '+esc(p.country)+'"><strong>'+esc(p.country)+'</strong>'+fmt(p.kcal,0)+' kcal · '+fmt(p.anemia)+'% anaemia · distance '+fmt(p.distance,2)+'</button><button class="control-button peer-compare" data-compare="'+p.m49+'" aria-label="Compare with '+esc(p.country)+'">Compare</button></div>').join('') || '<p>No peers available.</p>';
  for (const el of $('peers').querySelectorAll('[data-peer]')) el.onclick=()=>setCountry(+el.dataset.peer,true);
  for (const el of $('peers').querySelectorAll('[data-compare]')) el.onclick=()=>setCompare(+el.dataset.compare);
  let s='<svg viewBox="0 0 900 400" role="group" aria-label="Graph of selected profile, food groups and peers">';
  const left=group.map((f,i)=>({name:f.food,x:238,y:40+i*59,extra:pct(f.share),type:'food'}));
  const right=peers.map((p,i)=>({name:p.country,x:655,y:75+i*115,extra:fmt(p.anemia)+'% anaemia',type:'peer',m49:p.m49}));
  for(const n of [...left,...right]) s+='<line x1="450" y1="188" x2="'+n.x+'" y2="'+n.y+'" stroke="'+(n.type==='food'?'#9cb787':'#d79a87')+'" stroke-width="2"/>';
  for(const n of [...left,...right]){
    const isPeer=n.type==='peer', isCompare=n.m49===compareId;
    s+='<g '+(isPeer?'class="peer-node" role="button" tabindex="0" aria-label="Explore '+esc(n.name)+'" data-peer-node="'+n.m49+'"':'')+'><title>'+esc(n.name)+' · '+esc(n.extra)+'</title><circle cx="'+n.x+'" cy="'+n.y+'" r="9" fill="'+(isPeer?(isCompare?SECONDARY:PRIMARY):'#b9d19b')+'"/><text x="'+(n.x+(isPeer?16:-16))+'" y="'+(n.y-4)+'" text-anchor="'+(isPeer?'start':'end')+'" font-size="12" font-weight="bold">'+esc(short(n.name,29))+'</text><text x="'+(n.x+(isPeer?16:-16))+'" y="'+(n.y+12)+'" text-anchor="'+(isPeer?'start':'end')+'" font-size="11" fill="#52645a">'+esc(n.extra)+'</text></g>';
  }
  s+='<circle cx="450" cy="188" r="58" fill="#245d4c" stroke="#fff" stroke-width="3"/><text x="450" y="183" text-anchor="middle" fill="#fff" font-size="13" font-weight="bold">'+esc(short(active.country,17))+'</text><text x="450" y="203" text-anchor="middle" fill="#fff" font-size="12">'+year+'</text></svg>';
  $('network').innerHTML=s;
  for(const el of $('network').querySelectorAll('[data-peer-node]')) bindAction(el,()=>setCountry(+el.dataset.peerNode,true));
  $('query').textContent = data.queries.peers.trim();
  renderFoodComparison(foods,second?.foods??[]);
  renderPeerComparison(peers,second?.peers??[]);
}
function renderFoodComparison(first, second) {
  if (!comparison) { $('foodComparison').hidden=true; return; }
  $('foodComparison').hidden=false;
  const a=new Map(first.map(x=>[x.code,x])), b=new Map(second.map(x=>[x.code,x]));
  $('foodComparison').innerHTML='<h3>Compare food composition · '+year+'</h3>'+legend()+
    '<p class="small">Selected non-overlapping food groups, as shares of available calories. Not individual intake.</p>'+
    GROUPS.map(code=>{
      const x=a.get(code), y=b.get(code), label=x?.food??y?.food??code;
      return '<div class="paired-group"><strong>'+esc(label)+'</strong>'+
        [x,y].map((v,i)=>'<div class="paired-row '+(i?'secondary':'primary')+'"><span>'+(i?'B':'A')+'</span><div class="bar-track"><div class="bar" style="width:'+Math.max(0,Math.min(100,v?.share??0))+'%"></div></div><strong>'+esc(pct(v?.share))+'</strong></div>').join('')+'</div>';
    }).join('');
}
function renderPeerComparison(first, second) {
  if(!comparison){$('peerComparison').hidden=true;return;}
  $('peerComparison').hidden=false;
  const common=first.filter(p=>second.some(q=>q.m49===p.m49));
  const direct=first.some(p=>p.m49===compareId);
  $('peerComparison').innerHTML='<h3>Connected food-profile peers</h3><p class="small">Nearest neighbours use food energy and six food-group shares, not anaemia.</p>'+
    '<p>'+esc(comparison.country)+(direct?' is among ':' is not among ')+esc(active.country)+"’s three nearest food profiles.</p>"+
    '<p><strong>Shared nearest peers:</strong> '+(common.length?common.map(p=>esc(p.country)).join(', '):'None among these three-neighbour lists.')+'</p>'+
    '<h3 class="compare-text">'+esc(comparison.country)+' · nearest peers</h3>'+
    (second.length?second.map(p=>'<div class="comparison-peer"><span><strong>'+esc(p.country)+'</strong> · '+fmt(p.anemia)+'% anaemia · '+fmt(p.kcal,0)+' kcal</span><button class="control-button" data-second-peer="'+p.m49+'">Explore</button></div>').join(''):'<p>No peers available.</p>');
  for(const el of $('peerComparison').querySelectorAll('[data-second-peer]')) el.onclick=()=>setCountry(+el.dataset.secondPeer,true);
}
function sortedTrade(list){return [...list].sort((a,b)=>b.tonnes-a.tonnes);}
function tradeRender(list, others, second, preserve) {
  const old=preserve ? $('remove').value : '';
  trade=sortedTrade(list); compareTrade=sortedTrade(second?.trade??[]); shared=others||[];
  const select=$('remove'); select.innerHTML='<option value="">No removal</option>'+trade.map(x=>'<option value="'+x.m49+'">'+esc(x.supplier)+'</option>').join('');
  select.value=trade.some(x=>String(x.m49)===old)?old:'';
  select.disabled=year!==2023||!trade.length;
  $('commodity').disabled=year!==2023; exposure();
}
const totalTrade=list=>list.reduce((v,x)=>v+x.tonnes,0);
function exposure() {
  const total=totalTrade(trade), removed=trade.find(x=>String(x.m49)===$('remove').value), share=total&&removed?100*removed.tonnes/total:0;
  $('tradechart').innerHTML=year!==2023?'<p>Trade is available only in 2023. Choose 2023 above.</p>':total?'<h3>Top recorded suppliers · '+esc(active.country)+'</h3>'+bars(trade.slice(0,10).map(t=>[t.supplier,t.tonnes/total*100,fmt(t.tonnes,0)+' t · '+fmt(100*t.tonnes/total)+'%',removed?.m49===t.m49?PRIMARY:'#245d4c'])):'<p>No positive importer-reported raw-grain flows in this snapshot. Missing does not mean zero imports.</p>';
  $('exposure').innerHTML=total?'<div class="big">'+fmt(share)+'%</div><p>'+(removed?esc(removed.supplier)+' accounts for '+fmt(removed.tonnes,0)+' of '+fmt(total,0)+' recorded tonnes.':'Select a supplier to simulate removal.')+'</p><p class="small">Supplier concentration (HHI, 0–1): '+fmt(trade.reduce((v,x)=>v+(x.tonnes/total)**2,0),3)+'</p>':'<p>No exposure estimate available.</p>';
  $('shared').innerHTML=shared.length?'<h3>Other importers sharing suppliers</h3><div class="small">'+shared.slice(0,6).map(x=>esc(x.other)+' via '+esc(x.supplier)).join('<br>')+'</div>':'';
  if(!comparison||year!==2023){$('tradeComparison').hidden=true;return;}
  $('tradeComparison').hidden=false;
  const totalB=totalTrade(compareTrade), bRemoved=removed&&compareTrade.find(x=>x.m49===removed.m49);
  const top=(list,t)=>t?list[0].supplier+' · '+fmt(100*list[0].tonnes/t)+'%':'Not available';
  const rows=[['Recorded bilateral imports (tonnes)',total?fmt(total,0):'Not available',totalB?fmt(totalB,0):'Not available'],['Largest recorded supplier',top(trade,total),top(compareTrade,totalB)]];
  if(removed) rows.push(['Direct exposure to '+removed.supplier,total?fmt(share)+'%':'Not available',totalB?fmt(100*(bRemoved?.tonnes??0)/totalB)+'%':'Not available']);
  $('tradeComparison').innerHTML='<h3>Compare recorded '+commodity+' dependencies · 2023</h3>'+table(rows)+'<p class="comparison-note">This compares recorded bilateral imports, not total domestic wheat or maize availability. A supplier with no recorded flow is treated as zero within the observed network, not proven absent in reality.</p>';
}
function setCountry(id, focus=false) {
  if(id===compareId){compareId=m49;compareAuto=false;}
  m49=id; refresh();
  if(focus&&document.activeElement===document.body) $('country').focus({preventScroll:true});
}
function setCompare(id){if(id===m49)return;compareId=id;compareAuto=false;refresh();}
function refresh(){
  const arr=options();scatter(arr);metrics();compareMetrics();
  const key=[year,m49,commodity].join(':');const preserve=tradeKey===key;tradeKey=key;
  const fallbackSecond=comparison?{foods:comparison.foods,peers:comparison.peers,trade:year===2023?(data.trade[compareId+':'+commodity]||[]):[]}:null;
  renderConnections(active.foods,active.peers,fallbackSecond);
  tradeRender(year===2023?(data.trade[m49+':'+commodity]||[]):[],[],fallbackSecond,preserve);
  const id=++serial;
  if(worker){$('status').textContent='Verified native Relate export · running browser traversal…';worker.postMessage({id,year,m49,compareId,food:commodity});}
  else $('status').textContent='Browser engine unavailable · displaying verified native Relate query exports.';
}
try{
  worker=new Worker('./engine.js?v=2',{type:'module'});
  worker.onmessage=({data:r})=>{
    if(r.id!==serial)return;
    if(r.error){$('status').textContent='Native Relate export shown · browser engine unavailable: '+String(r.error).slice(0,100);return;}
    $('status').textContent='● Live Relate WebAssembly queries completed · '+year+' · '+(comparison?'both selected countries':'selected country');
    renderConnections(r.foods,r.peers,r.comparison);tradeRender(r.trade,r.shared,r.comparison,true);
  };
  worker.onerror=()=>{worker?.terminate();worker=null;$('status').textContent='Browser engine unavailable · displaying verified native Relate query exports.';};
}catch(e){worker=null;}
$('year').onchange=e=>{year=+e.target.value;refresh();};
$('country').onchange=e=>setCountry(+e.target.value);
$('compare').onchange=e=>setCompare(+e.target.value);
$('swap').onclick=()=>{if(comparison){const old=m49;m49=compareId;compareId=old;compareAuto=false;refresh();}};
$('color').onchange=()=>scatter(byYear.get(year));
$('commodity').onchange=e=>{commodity=e.target.value;refresh();};
$('remove').onchange=exposure;
const stats=data.stats;
$('modelchart').innerHTML=bars(stats.models.map(x=>[x.model+' · '+(x.features.includes('composition')?'with composition':'baseline'),x.mae,fmt(x.mae,2)+' pp',x.features.includes('composition')?PRIMARY:'#245d4c']),10);
const names={total_kcal:'Food energy',cereals_share:'Cereal share',animal_share:'Animal-product share',pulses_share:'Pulse share',log_gdp:'Log GDP per capita',sanitation:'Basic sanitation'};
$('corr').innerHTML=bars(stats.correlations.map(x=>[names[x.feature]??x.feature,Math.abs(x.rho),fmt(x.rho,3)+' · n='+x.n,x.rho>0?PRIMARY:'#245d4c']),1);
$('takeaway').innerHTML='<strong>Composition helped, modestly.</strong> Ridge MAE fell from '+stats.models[0].mae+' to '+stats.models[2].mae+' percentage points after adding food-group features. Random forest improved from '+stats.models[1].mae+' to '+stats.models[3].mae+'. This is predictive evidence, not proof of causation.';
refresh();
