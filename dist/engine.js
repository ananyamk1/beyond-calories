import init,{RelateDb} from './wasm/relate.js';
let db, loadedYear, data;
const exec=(q,p={})=>{const r=JSON.parse(db.execute(q,JSON.stringify(p)));if(r.error)throw Error(JSON.stringify(r.error));return r.rows||[]};
const batch=(q,rows)=>{for(let i=0;i<rows.length;i+=300)exec(q,{rows:rows.slice(i,i+300)})};
async function load(year){
 if(!data){await init(); data=await fetch('./evidence.json').then(r=>r.json());}
 if(loadedYear===year)return;
 if(db)db.free();db=new RelateDb();
 const profiles=data.profiles.filter(x=>x.year===year);
 const countries=new Map(profiles.map(x=>[x.m49,x.country]));
 if(year===2023)for(const [key,v] of Object.entries(data.trade)){const id=Number(key.split(':')[0]);if(!countries.has(id))countries.set(id,'M49 '+id);for(const a of v)if(!countries.has(a.m49))countries.set(a.m49,a.supplier);}
 batch('UNWIND $rows AS r CREATE (:Country {m49:r.m49,name:r.name})',[...countries].map(([m49,name])=>({m49,name})));
 const foods=new Map(profiles.flatMap(p=>p.foods.map(f=>[f.code,f.food])));
 batch('UNWIND $rows AS r CREATE (:Food {code:r.code,name:r.name})',[...foods].map(([code,name])=>({code,name})));
 batch('UNWIND $rows AS r MATCH (c:Country {m49:r.m49}) CREATE (c)-[:HAS_YEAR]->(:Profile {id:r.id,year:r.year,country:r.country,anemia:r.anemia,kcal:r.kcal,animal:r.animal,cereals:r.cereals})',profiles.map(({foods,peers,...p})=>p));
 batch('UNWIND $rows AS r MATCH (p:Profile {id:r.id}),(f:Food {code:r.code}) CREATE (p)-[:HAS_FOOD {kcal:r.kcal,share:r.share,imports:r.imports,production:r.production,domestic:r.domestic}]->(f)',profiles.flatMap(p=>p.foods.map(f=>({...f,id:p.id}))));
 batch('UNWIND $rows AS r MATCH (p:Profile {id:r.src}),(q:Profile {id:r.dst}) CREATE (p)-[:SIMILAR_DIET {distance:r.distance}]->(q)',profiles.flatMap(p=>p.peers.map(a=>({src:p.id,dst:a.m49+':'+year,distance:a.distance}))));
 if(year===2023)batch('UNWIND $rows AS r MATCH (a:Country {m49:r.importer}),(b:Country {m49:r.m49}) CREATE (a)-[:IMPORTS_FROM {food:r.food,year:2023,tonnes:r.tonnes}]->(b)',Object.entries(data.trade).flatMap(([k,v])=>v.map(a=>({...a,importer:Number(k.split(':')[0]),food:k.split(':')[1]}))));
 loadedYear=year;
}

// Serialize rebuilds and coalesce rapid UI changes, avoiding concurrent DB initialization.
let busy=false,pending=null;
function queryCountry(m49,year,food) {
 const p={m49,year,food,id:m49+':'+year};
 return {peers:exec(data.queries.peers,p),foods:exec(data.queries.foods,p),trade:exec(data.queries.trade,p)};
}
async function process(msg){
 try{
  await load(msg.year);
  const result=queryCountry(msg.m49,msg.year,msg.food);
  const comparison=msg.compareId==null?null:queryCountry(msg.compareId,msg.year,msg.food);
  const shared=msg.year===2023?exec('MATCH (c:Country)-[r:IMPORTS_FROM]->(s:Country)<-[t:IMPORTS_FROM]-(o:Country) WHERE c.m49=$m49 AND r.food=$food AND t.food=$food AND o.m49<>c.m49 RETURN s.name AS supplier,o.name AS other,t.tonnes AS tonnes ORDER BY tonnes DESC LIMIT 12',{m49:msg.m49,food:msg.food}):[];
  self.postMessage({id:msg.id,...result,comparison,shared,live:true});
 }catch(e){self.postMessage({id:msg.id,error:String(e)})}
}
self.onmessage=async({data:msg})=>{
 pending=msg;
 if(busy)return;
 busy=true;
 try{while(pending){const next=pending;pending=null;await process(next);}}
 finally{busy=false;}
};
