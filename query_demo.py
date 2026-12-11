import argparse,json,relate
from graph import PEERS,FOODS,TRADE,query
p=argparse.ArgumentParser(description='Run live read-only Cypher queries against the persistent Relate store.')
p.add_argument('--m49',type=int,default=50);p.add_argument('--year',type=int,default=2023);p.add_argument('--food',choices=['wheat','maize'],default='wheat');a=p.parse_args()
db=relate.connect('data/nutrition.rl',read_only=True)
for label,cypher,params in [('Comparable food profiles',PEERS,{'m49':a.m49,'year':a.year}),('Food groups',FOODS,{'id':f'{a.m49}:{a.year}'}),('2023 trade suppliers',TRADE,{'m49':a.m49,'food':a.food})]:
 print(label);print(json.dumps(query(db,cypher,params),indent=2))
db.close()
