"""Optional, explicit sync to an empty Neo4j AuraDB Free database. No credentials are stored."""
import os,relate
from neo4j import GraphDatabase
from graph import query
uri=os.environ['NEO4J_URI'];user=os.environ.get('NEO4J_USERNAME','neo4j');password=os.environ['NEO4J_PASSWORD']
local=relate.connect('data/nutrition.rl',read_only=True)
with GraphDatabase.driver(uri,auth=(user,password)) as driver:
 driver.verify_connectivity()
 if driver.execute_query('MATCH (n) RETURN count(n) AS n').records[0]['n']!=0:raise SystemExit('Refusing to write to a nonempty Aura database.')
 # Preserve each label and copy property maps, then connect endpoints by their unique identity.
 for label,key in [('Country','m49'),('Profile','id'),('Food','code')]:
  rows=query(local,f'MATCH (n:{label}) RETURN properties(n) AS props')
  driver.execute_query(f'CREATE CONSTRAINT IF NOT EXISTS FOR (n:{label}) REQUIRE n.{key} IS UNIQUE')
  for i in range(0,len(rows),500):driver.execute_query(f'UNWIND $rows AS r CREATE (n:{label}) SET n = r.props',rows=rows[i:i+500])
 for l1,k1,r,l2,k2 in [('Country','m49','HAS_YEAR','Profile','id'),('Profile','id','HAS_FOOD','Food','code'),('Profile','id','SIMILAR_DIET','Profile','id'),('Country','m49','IMPORTS_FROM','Country','m49')]:
  rows=query(local,f'MATCH (a:{l1})-[r:{r}]->(b:{l2}) RETURN a.{k1} AS src,b.{k2} AS dst,properties(r) AS props')
  for i in range(0,len(rows),500):driver.execute_query(f'UNWIND $rows AS row MATCH (a:{l1} {{{k1}:row.src}}),(b:{l2} {{{k2}:row.dst}}) CREATE (a)-[r:{r}]->(b) SET r = row.props',rows=rows[i:i+500])
 print(driver.execute_query('MATCH (n) RETURN count(n) AS nodes').records)
 print(driver.execute_query('MATCH ()-[r]->() RETURN count(r) AS relationships').records)
local.close()
