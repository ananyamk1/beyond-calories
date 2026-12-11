"""Download and harmonize country-year observations; no imputation of outcomes."""
from pathlib import Path
import json, zipfile, urllib.request
import pandas as pd, numpy as np, pycountry
ROOT=Path(__file__).resolve().parent
RAW=ROOT/'data/raw'; OUT=ROOT/'data/processed'
RAW.mkdir(parents=True,exist_ok=True); OUT.mkdir(parents=True,exist_ok=True)
URLS={
 'who.csv':'https://srhdpeuwpubsa.blob.core.windows.net/whdh/DATADOT/INDICATOR/8D58801_ALL_LATEST.csv',
 'fao.zip':'https://bulks-faostat.fao.org/production/FoodBalanceSheets_E_All_Data_(Normalized).zip',
 'gdp.json':'https://api.worldbank.org/v2/country/all/indicator/NY.GDP.PCAP.PP.KD?date=2010:2023&format=json&per_page=20000',
 'sanitation.json':'https://api.worldbank.org/v2/country/all/indicator/SH.STA.BASS.ZS?date=2010:2023&format=json&per_page=20000'}
ITEMS={2901:'total',2905:'cereals',2907:'roots',2911:'pulses',2918:'vegetables',2919:'fruit',2941:'animal',2943:'meat',2511:'wheat',2807:'rice',2514:'maize'}
ELEMENTS={664:'kcal',674:'protein',645:'kg',5611:'imports',5511:'production',5301:'domestic'}
def main():
 for f,u in URLS.items():
  if not (RAW/f).exists(): urllib.request.urlretrieve(u,RAW/f)
 w=pd.read_csv(RAW/'who.csv')
 w=w.query("DIM_GEO_CODE_TYPE == 'COUNTRY' and DIM_PREGNANCYSTATUS == 'TOTAL' and DIM_SEX == 'FEMALE' and 2010 <= DIM_TIME <= 2023").rename(columns={'DIM_GEO_CODE_M49':'m49','DIM_TIME':'year','GEO_NAME_SHORT':'country','RATE_PER_100_N':'anemia','RATE_PER_100_NL':'low','RATE_PER_100_NU':'high'})[['m49','year','country','anemia','low','high']]
 assert not w.duplicated(['m49','year']).any()
 with zipfile.ZipFile(RAW/'fao.zip') as z:
  chunks=[]
  for c in pd.read_csv(z.open(z.namelist()[0]),encoding='latin1',usecols=['Area Code (M49)','Item Code','Element Code','Year','Value','Flag'],chunksize=300000):
   c=c[c['Item Code'].isin(ITEMS)&c['Element Code'].isin(ELEMENTS)&c.Year.between(2010,2023)].copy()
   c['m49']=c['Area Code (M49)'].str.replace("'","",regex=False).astype(int)
   chunks.append(c[c.m49.isin(w.m49)])
 f=pd.concat(chunks).rename(columns={'Year':'year','Value':'value','Flag':'flag'})
 f['food']=f['Item Code'].map(ITEMS); f['metric']=f['Element Code'].map(ELEMENTS)
 assert not f.duplicated(['m49','year','food','metric']).any()
 f[['m49','year','food','metric','value','flag']].to_csv(OUT/'food_observations.csv',index=False)
 p=f.pivot(index=['m49','year'],columns=['food','metric'],values='value');p.columns=['_'.join(x) for x in p.columns];p=p.reset_index()
 d=w.merge(p,on=['m49','year'],how='inner',validate='one_to_one').dropna(subset=['anemia','total_kcal'])
 d['iso3']=d.m49.map(lambda x: (c.alpha_3 if (c:=pycountry.countries.get(numeric=f'{x:03d}')) else None))
 for fn,col in [('gdp.json','gdp'),('sanitation.json','sanitation')]:
  r=json.load(open(RAW/fn))[1]; b=pd.DataFrame([(x['countryiso3code'],int(x['date']),x['value']) for x in r],columns=['iso3','year',col]);b=b[b.iso3.ne('')]; d=d.merge(b,on=['iso3','year'],how='left',validate='many_to_one')
 for food in ['cereals','roots','pulses','vegetables','fruit','animal','meat']:
  d[food+'_share']=100*d[food+'_kcal']/d.total_kcal
 for food in ['wheat','rice','maize']:
  d[food+'_import_ratio']=d[food+'_imports']/d[food+'_domestic'].where(d[food+'_domestic']>0)
 d.to_csv(OUT/'country_year.csv',index=False)
 print('Matched country-years',len(d),'countries',d.m49.nunique(),'range',d.year.min(),d.year.max())
 print(d[d.year.eq(2023)][['country','anemia','total_kcal','animal_share','cereals_share']].sort_values('anemia',ascending=False).head(15).to_string(index=False))
 print(d[['total_kcal','animal_share','cereals_share','pulses_share','gdp','sanitation']].isna().sum())
if __name__=='__main__': main()
