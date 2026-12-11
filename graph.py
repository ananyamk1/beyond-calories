"""Build and query an actual persistent Relate database, then export UI evidence."""
from pathlib import Path
import pandas as pd,json,math,relate,pycountry
P=Path('data/processed'); STORE=Path('data/nutrition.rl')
def clean(v):
 if pd.isna(v): return None
 if hasattr(v,'item'): return v.item()
 return v
def records(df): return [{k:clean(v) for k,v in r.items()} for r in df.to_dict('records')]
def run(db,q,rows):
 for i in range(0,len(rows),500):
  db.execute(q,{'rows':rows[i:i+500]})
def query(db,q,params=None):return list(db.execute(q,params or {}))
PROFILE="""MATCH (c:Country)-[:HAS_YEAR]->(p:Profile)-[:HAS_FOOD]->(f:Food)
WHERE p.year = $year AND c.m49 = $m49
RETURN p.id AS id, f.name AS food, p.anemia AS anemia, p.kcal AS kcal, f.code AS code, p.country AS country, p.low AS low, p.high AS high, p.gdp AS gdp, p.sanitation AS sanitation, p.animal AS animal, p.cereals AS cereals"""
PEERS="""MATCH (c:Country)-[:HAS_YEAR]->(p:Profile)-[r:SIMILAR_DIET]->(q:Profile)<-[:HAS_YEAR]-(other:Country)
WHERE p.year=$year AND c.m49=$m49
RETURN other.name AS country, other.m49 AS m49, q.anemia AS anemia, q.kcal AS kcal, r.distance AS distance, q.animal AS animal, q.cereals AS cereals ORDER BY distance LIMIT 3"""
FOODS="""MATCH (p:Profile)-[r:HAS_FOOD]->(f:Food) WHERE p.id=$id
RETURN f.code AS code,f.name AS food,r.kcal AS kcal,r.share AS share,r.imports AS imports,r.production AS production,r.domestic AS domestic ORDER BY share DESC"""
TRADE="""MATCH (c:Country)-[r:IMPORTS_FROM]->(s:Country) WHERE c.m49=$m49 AND r.food=$food
RETURN s.name AS supplier,s.m49 AS m49,r.tonnes AS tonnes ORDER BY tonnes DESC LIMIT 1000"""
def build():
 if STORE.exists(): raise SystemExit('Store already exists; move it before rebuilding.')
 d=pd.read_csv(P/'country_year.csv'); db=relate.connect(str(STORE))
 countries={int(k):v for k,v in d[['m49','country']].drop_duplicates('m49').itertuples(index=False,name=None)}
 tpath=P/'trade_2023.csv'; t=pd.read_csv(tpath) if tpath.exists() else pd.DataFrame(columns=['importer','supplier','food','tonnes'])
 for m in set(t.importer)|set(t.supplier):
  m=int(m); c=pycountry.countries.get(numeric=f'{m:03d}');countries.setdefault(m,c.name if c else str(m))
 run(db,'UNWIND $rows AS r CREATE (:Country {m49:r.m49,name:r.name})',[dict(m49=k,name=v) for k,v in countries.items()])
 foods={'cereals':'Cereals (excluding beer)','roots':'Starchy roots','pulses':'Pulses','vegetables':'Vegetables','fruit':'Fruit','animal':'Animal products','meat':'Meat (subset)','wheat':'Wheat and products','rice':'Rice and products','maize':'Maize and products'}
 run(db,'UNWIND $rows AS r CREATE (:Food {code:r.code,name:r.name})',[dict(code=k,name=v) for k,v in foods.items()])
 rows=[];edges=[]
 for a in records(d):
  i=f"{a['m49']}:{a['year']}"
  rows.append(dict(id=i,m49=a['m49'],year=a['year'],country=a['country'],anemia=a['anemia'],low=a['low'],high=a['high'],kcal=a['total_kcal'],gdp=a['gdp'],sanitation=a['sanitation'],animal=a['animal_share'],cereals=a['cereals_share']))
  for f in foods:
   kcal=a.get(f+'_kcal'); edges.append(dict(id=i,food=f,kcal=kcal,share=100*kcal/a['total_kcal'] if kcal is not None else None,imports=a.get(f+'_imports'),production=a.get(f+'_production'),domestic=a.get(f+'_domestic')))
 run(db,'UNWIND $rows AS r MATCH (c:Country {m49:r.m49}) CREATE (c)-[:HAS_YEAR]->(:Profile {id:r.id,year:r.year,country:r.country,anemia:r.anemia,kcal:r.kcal,low:r.low,high:r.high,gdp:r.gdp,sanitation:r.sanitation,animal:r.animal,cereals:r.cereals})',rows)
 run(db,'UNWIND $rows AS r MATCH (p:Profile {id:r.id}),(f:Food {code:r.food}) CREATE (p)-[:HAS_FOOD {kcal:r.kcal,share:r.share,imports:r.imports,production:r.production,domestic:r.domestic}]->(f)',edges)
 run(db,'UNWIND $rows AS r MATCH (p:Profile {id:r.src}),(q:Profile {id:r.dst}) CREATE (p)-[:SIMILAR_DIET {distance:r.distance}]->(q)',records(pd.read_csv(P/'peers.csv')))
 if len(t): run(db,'UNWIND $rows AS r MATCH (a:Country {m49:r.importer}),(b:Country {m49:r.supplier}) CREATE (a)-[:IMPORTS_FROM {food:r.food,year:2023,tonnes:r.tonnes}]->(b)',records(t))
 db.commit();db.close()
def export():
 db=relate.connect(str(STORE),read_only=True)
 profiles=query(db,'MATCH (c:Country)-[:HAS_YEAR]->(p:Profile) RETURN c.m49 AS m49,p.id AS id,p.country AS country,p.year AS year,p.anemia AS anemia,p.low AS low,p.high AS high,p.kcal AS kcal,p.animal AS animal,p.cereals AS cereals,p.gdp AS gdp,p.sanitation AS sanitation')
 foods=query(db,'MATCH (p:Profile)-[r:HAS_FOOD]->(f:Food) RETURN p.id AS id,f.code AS code,f.name AS food,r.kcal AS kcal,r.share AS share,r.imports AS imports,r.production AS production,r.domestic AS domestic')
 peers=query(db,'MATCH (p:Profile)-[r:SIMILAR_DIET]->(q:Profile)<-[:HAS_YEAR]-(c:Country) RETURN p.id AS id,c.name AS country,c.m49 AS m49,q.anemia AS anemia,q.kcal AS kcal,r.distance AS distance,q.animal AS animal,q.cereals AS cereals')
 trade=query(db,'MATCH (c:Country)-[r:IMPORTS_FROM]->(s:Country) RETURN c.m49 AS importer,s.m49 AS m49,s.name AS supplier,r.food AS food,r.tonnes AS tonnes')
 counts={'nodes':query(db,'MATCH (n) RETURN count(n) AS n')[0]['n'],'relationships':query(db,'MATCH ()-[r]->() RETURN count(r) AS n')[0]['n']}
 import collections
 foodmap=collections.defaultdict(list);peermap=collections.defaultdict(list);trademap=collections.defaultdict(list)
 for a in foods:foodmap[a.pop('id')].append(a)
 for a in peers:peermap[a.pop('id')].append(a)
 for a in trade:trademap[f"{a.pop('importer')}:{a.pop('food')}"].append(a)
 for a in profiles:a['foods']=foodmap[a['id']];a['peers']=sorted(peermap[a['id']],key=lambda x:x['distance'])
 result={'profiles':profiles,'trade':trademap,'counts':counts,'stats':json.loads((P/'statistics.json').read_text()),'engine':relate.__version__,'queries':{'peers':PEERS,'foods':FOODS,'trade':TRADE}}
 Path('dist').mkdir(exist_ok=True);Path('dist/evidence.json').write_text(json.dumps(result,allow_nan=False,separators=(',',':')))
 print(counts, 'profiles',len(profiles),'trade',len(trade))
 print('Example live traversal:',query(db,PEERS,{'m49':50,'year':2023}))
 db.close()
if __name__=='__main__':
 build();export()
