"""Compare conventional and composition features using country-grouped CV."""
from pathlib import Path
import pandas as pd,numpy as np,json
from sklearn.model_selection import GroupKFold,cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from scipy.stats import spearmanr
P=Path('data/processed')
d=pd.read_csv(P/'country_year.csv'); d['log_gdp']=np.log(d.gdp.where(d.gdp>0))
base=['total_kcal','log_gdp','sanitation']; extra=['cereals_share','roots_share','pulses_share','animal_share','fruit_share','vegetables_share']
results=[]
for title,cols in [('Energy + controls',base),('Energy + controls + food composition',base+extra)]:
 for name,model in [('Ridge',Ridge(alpha=10)),('Random forest',RandomForestRegressor(n_estimators=100,min_samples_leaf=8,random_state=42,n_jobs=2))]:
  pipe=make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),model)
  s=cross_validate(pipe,d[cols],d.anemia,groups=d.m49,cv=GroupKFold(5),scoring={'mae':'neg_mean_absolute_error','rmse':'neg_root_mean_squared_error','r2':'r2'})
  results.append(dict(features=title,model=name,mae=round(-s['test_mae'].mean(),2),mae_sd=round(s['test_mae'].std(),2),rmse=round(-s['test_rmse'].mean(),2),r2=round(s['test_r2'].mean(),3)))
s=d[d.year.eq(2023)].copy()
cor=[]
for col in ['total_kcal','cereals_share','animal_share','pulses_share','log_gdp','sanitation']:
 x=s[[col,'anemia']].dropna(); r,p=spearmanr(x[col],x.anemia);cor.append(dict(feature=col,rho=round(r,3),p=float(p),n=len(x)))
# Descriptive peer similarity using only food energy and composition, NOT outcome.
peers=[]
for year,g in d.groupby('year'):
 g=g.dropna(subset=['total_kcal','animal_share','cereals_share','pulses_share','roots_share','fruit_share','vegetables_share']).reset_index(drop=True)
 X=StandardScaler().fit_transform(g[['total_kcal','animal_share','cereals_share','pulses_share','roots_share','fruit_share','vegetables_share']])
 for i,a in g.iterrows():
  dist=np.linalg.norm(X-X[i],axis=1); dist[i]=np.inf
  for j in np.argsort(dist)[:3]:
   b=g.iloc[j];peers.append(dict(src=f'{a.m49}:{year}',dst=f'{b.m49}:{year}',distance=round(float(dist[j]),4)))
pd.DataFrame(peers).to_csv(P/'peers.csv',index=False)
info={'coverage':{'rows':len(d),'countries':d.m49.nunique(),'years':[int(d.year.min()),int(d.year.max())],'latest_countries':len(s)},'models':results,'correlations':cor}
(P/'statistics.json').write_text(json.dumps(info,indent=2));print(json.dumps(info,indent=2))
