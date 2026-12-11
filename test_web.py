"""Browser integration checks. pip install playwright; playwright install chromium."""
import functools
import http.server
import json
import os
import threading
import unittest
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

class WebTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((ROOT/'dist/evidence.json').read_text())
        cls.server=http.server.ThreadingHTTPServer(('127.0.0.1',0), functools.partial(QuietHandler,directory=str(ROOT/'dist')))
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.url=f'http://127.0.0.1:{cls.server.server_port}/'
        cls.pw=sync_playwright().start()
        executable=os.environ.get('CHROME_BIN')
        cls.browser=cls.pw.chromium.launch(headless=True,executable_path=executable,args=['--no-sandbox'])
    @classmethod
    def tearDownClass(cls):
        cls.browser.close();cls.pw.stop();cls.server.shutdown();cls.server.server_close()
    def setUp(self):
        self.page=self.browser.new_page(viewport={'width':1440,'height':900})
        self.errors=[]
        self.page.on('pageerror',lambda e:self.errors.append(str(e)))
        self.page.goto(self.url,wait_until='domcontentloaded')
        self.wait_live()
    def tearDown(self):
        self.page.close()
        self.assertEqual(self.errors,[], 'Unexpected browser JavaScript errors')
    def wait_live(self):
        self.page.wait_for_function("document.querySelector('#status').textContent.includes('Live Relate WebAssembly queries completed')",timeout=45000)
        self.assertIn('both selected countries',self.page.locator('#status').inner_text())
    def choose(self,country,comparison,year='2023'):
        self.page.locator('#year').select_option(year)
        self.page.locator('#country').select_option(str(country))
        self.page.locator('#compare').select_option(str(comparison))
        self.wait_live()
    def test_default_and_all_three_sections(self):
        self.assertEqual(self.page.locator('#country').input_value(),'724')
        self.assertEqual(self.page.locator('#compare').input_value(),'203')
        self.assertEqual(self.page.locator('#year').input_value(),'2023')
        for href,section,heading in [('#scatter','#scatter',"Calories don't tell the whole story."),('#explore','#explore','Follow the food, not just the numbers.'),('#models','#models','Does composition add information?')]:
            self.page.locator(f'header nav a[href="{href}"]').click()
            self.assertEqual(self.page.locator(section+' h2').inner_text(),heading)
            self.assertTrue(self.page.locator(section).is_visible())
            self.assertTrue(self.page.url.endswith(href))
        self.assertIn('9.0 percentage points',self.page.locator('#comparison').inner_text())
        self.assertIn('both selected countries',self.page.locator('#status').inner_text())
        self.assertEqual(self.page.locator('#peers .peer-row').count(),3)
        self.assertEqual(self.page.locator('#peerComparison .comparison-peer').count(),3)
        for value in ['6.53','6.35','7.27','6.31']:
            self.assertIn(value,self.page.locator('#modelchart').inner_text())
        self.assertEqual(self.page.locator('#corr .bar-row').count(),6)
        self.assertIn('not proof of causation',self.page.locator('#takeaway').inner_text())
    def test_spain_czechia_and_trade(self):
        self.choose(724,203)
        s=self.page.locator('#comparison').inner_text()
        for value in ['Spain','Czechia','15.6%','24.6%','3,362','3,371','9.0 percentage points']:
            self.assertIn(value,s)
        self.assertEqual(self.page.locator('#scatterchart circle.primary').count(),1)
        self.assertEqual(self.page.locator('#scatterchart circle.secondary').count(),1)
        self.assertEqual(self.page.locator('#foodComparison .paired-group').count(),6)
        self.assertIn('Czechia',self.page.locator('#peerComparison').inner_text())
        self.page.locator('#remove').select_option(label='Ukraine')
        self.assertIn('42.5%',self.page.locator('#exposure').inner_text())
        self.assertIn('42.5%',self.page.locator('#tradeComparison').inner_text())
        self.assertEqual(self.page.locator('#remove').input_value(),'804')
        self.page.locator('#compare').select_option('300')
        self.wait_live()
        self.assertEqual(self.page.locator('#remove').input_value(),'804')
        self.assertIn('42.5%',self.page.locator('#exposure').inner_text())
        self.page.locator('#swap').click();self.wait_live()
        self.assertEqual(self.page.locator('#country').input_value(),'300')
        self.assertEqual(self.page.locator('#compare').input_value(),'724')
        self.page.locator('#commodity').select_option('maize');self.wait_live()
        self.assertIn('maize dependencies',self.page.locator('#tradeComparison').inner_text())
    def test_every_year_live_and_missing_trade(self):
        for year in range(2010,2024):
            self.page.locator('#year').select_option(str(year));self.wait_live()
            self.assertIn(str(year),self.page.locator('#status').inner_text())
            self.assertNotEqual(self.page.locator('#country').input_value(),self.page.locator('#compare').input_value())
            self.assertEqual(self.page.locator('#scatterchart circle.point').count(),sum(p['year']==year for p in self.data['profiles']))
            self.assertEqual(self.page.locator('#foodComparison .paired-group').count(),6)
            if year!=2023:
                self.assertTrue(self.page.locator('#remove').is_disabled())
                self.assertIn('only in 2023',self.page.locator('#tradechart').inner_text())
                self.assertTrue(self.page.locator('#tradeComparison').is_hidden())
        self.choose(50,586)
        self.assertTrue(self.page.locator('#remove').is_disabled())
        self.assertIn('Missing does not mean zero imports',self.page.locator('#tradechart').inner_text())
        self.assertIn('Not available',self.page.locator('#tradeComparison').inner_text())
    def test_peer_buttons_scatter_highlight_and_mobile(self):
        self.choose(724,203)
        self.page.locator('#peers .peer-compare').first.click();self.wait_live()
        self.assertNotEqual(self.page.locator('#country').input_value(),self.page.locator('#compare').input_value())
        self.page.locator('#scatterchart circle[data-country="840"]').click();self.wait_live()
        self.assertEqual(self.page.locator('#country').input_value(),'840')
        for key in ['cereals','anemia','animal']:
            self.page.locator('#color').select_option(key)
            self.assertEqual(self.page.locator('#scatterchart circle.primary').count(),1)
            self.assertEqual(self.page.locator('#scatterchart circle.secondary').count(),1)
        self.assertIn('6.31',self.page.locator('#modelchart').inner_text())
        self.assertIn('−0.652'.replace('−','-'),self.page.locator('#corr').inner_text())
        self.assertIn('Ananya Kura',self.page.locator('footer').inner_text())
        self.page.set_viewport_size({'width':390,'height':844})
        self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'))
        self.page.locator('#compare').select_option('826');self.wait_live()
        self.assertIn('United Kingdom',self.page.locator('#comparison').inner_text())
        self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'))
    def test_dataset_integrity(self):
        profiles={(p['m49'],p['year']):p for p in self.data['profiles']}
        self.assertEqual(len(profiles),2405)
        for (m49,year),p in profiles.items():
            self.assertTrue(0 <= p['low'] <= p['anemia'] <= p['high'] <= 100)
            self.assertGreater(p['kcal'],0)
            self.assertEqual(len({f['code'] for f in p['foods']}),len(p['foods']))
            for peer in p['peers']:
                self.assertNotEqual(peer['m49'],m49)
                self.assertIn((peer['m49'],year),profiles)
        for flows in self.data['trade'].values():
            self.assertTrue(all(x['tonnes']>0 for x in flows))
            self.assertEqual(len(set(x['m49'] for x in flows)),len(flows))

if __name__=='__main__':
    unittest.main()
