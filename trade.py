"""Extract importer-reported 2023 raw wheat and maize bilateral tonnage."""
import pandas as pd,zipfile
from pathlib import Path
raw=Path('data/raw/trade.zip')
if not raw.exists():
 import urllib.request
 urllib.request.urlretrieve('https://bulks-faostat.fao.org/production/Trade_DetailedTradeMatrix_E_All_Data_(Normalized).zip',raw)
cols=['Reporter Country Code (M49)','Partner Country Code (M49)','Item Code','Element Code','Year','Value','Unit']
out=[]
with zipfile.ZipFile(raw) as z:
 for c in pd.read_csv(z.open(z.namelist()[0]),encoding='latin1',usecols=cols,chunksize=1000000):
  c=c[(c.Year==2023)&(c['Element Code']==5610)&c['Item Code'].isin([15,56])&(c.Unit=='t')&(c.Value>0)].copy()
  out.append(c)
d=pd.concat(out).rename(columns={cols[0]:'importer',cols[1]:'supplier','Value':'tonnes'})
for col in ['importer','supplier']: d[col]=pd.to_numeric(d[col].str.replace("'","",regex=False),errors='coerce')
import pycountry
codes={int(c.numeric) for c in pycountry.countries}
d=d[d.importer.isin(codes)&d.supplier.isin(codes)&d.importer.ne(d.supplier)]
d['food']=d['Item Code'].map({15:'wheat',56:'maize'})
d=d.groupby(['importer','supplier','food'],as_index=False).tonnes.sum()
d.to_csv('data/processed/trade_2023.csv',index=False)
print('Trade edges',len(d))
