"""Smoke test judges can run without downloading raw data."""
import unittest,relate,json
from pathlib import Path
from graph import PEERS,TRADE,FOODS,query
class GraphTests(unittest.TestCase):
 def setUp(self):self.db=relate.connect('data/nutrition.rl',read_only=True)
 def tearDown(self):self.db.close()
 def test_counts(self):
  d=json.loads(Path('dist/evidence.json').read_text())
  self.assertEqual(query(self.db,'MATCH (n) RETURN count(n) AS n')[0]['n'],d['counts']['nodes'])
  self.assertEqual(query(self.db,'MATCH ()-[r]->() RETURN count(r) AS n')[0]['n'],d['counts']['relationships'])
 def test_country_peers(self):
  x=query(self.db,PEERS,{'m49':50,'year':2023})
  self.assertEqual(len(x),3);self.assertNotIn(50,[r['m49'] for r in x])
 def test_trade(self):
  x=query(self.db,TRADE,{'m49':586,'food':'wheat'})
  self.assertGreater(len(x),0);self.assertTrue(all(r['tonnes']>0 for r in x))
 def test_food(self):
  x=query(self.db,FOODS,{'id':'50:2023'})
  self.assertEqual(len(x),10)
if __name__=='__main__':unittest.main()
