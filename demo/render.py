import json, pandas as pd, matplotlib.pyplot as plt,numpy as np
from pathlib import Path
from matplotlib import gridspec
d=json.load(open('dist/evidence.json'));p=pd.DataFrame(d['profiles']);a=p[p.year==2023];pk=a[a.m49==586].iloc[0]
O=Path('demo/frames');O.mkdir(parents=True,exist_ok=True);bg='#f8f7f0';ink='#172620';green='#245d4c';rust='#b95035';muted='#52645a'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':ink,'axes.labelcolor':muted,'xtick.color':muted,'ytick.color':muted,'axes.edgecolor':'#bfc9be','font.size':15,'axes.titleweight':'bold'})
def f(i,eyebrow,title,subtitle):
 fig=plt.figure(figsize=(12.8,7.2),dpi=100,facecolor=bg)
 fig.text(.055,.94,'BEYOND CALORIES   /   '+eyebrow,fontsize=14,color=green,weight='bold')
 fig.text(.055,.85,title,fontsize=34,weight='bold',family='DejaVu Serif')
 fig.text(.055,.79,subtitle,fontsize=16,color=muted)
 fig.text(.055,.025,'Ananya Kura  •  Relate  •  WHO / FAOSTAT / World Bank   |   Associations, not causation',fontsize=11,color=muted)
 return fig
def save(f,i):f.savefig(O/f'{i}.png',facecolor=bg);plt.close(f)
fig=f(1,'THE QUESTION','Enough food. Unequal health.','Compare food availability, anaemia and grain import connections.')
for x,y,l in [(.075,'178','countries'),(.37,'2,405','country-year profiles'),(.70,'37,734','graph relationships')]:
 fig.text(x,.51,y,fontsize=49,color=rust,weight='bold');fig.text(x,.43,l,fontsize=17,color=green)
fig.text(.075,.22,'2010–2023 · Persistent Relate store + live browser WebAssembly',fontsize=21,color=green);save(fig,1)
fig=f(2,'THE PARADOX','Energy alone misses the picture.','Every dot is a country in 2023. Select a point in the live explorer.')
ax=fig.add_axes([.10,.15,.80,.54],facecolor='white');ax.scatter(a.kcal,a.anemia,c=a.animal,cmap='YlGn',s=35,alpha=.8);ax.scatter(pk.kcal,pk.anemia,s=130,c=rust,edgecolor=ink);ax.annotate('Pakistan',(pk.kcal,pk.anemia),xytext=(15,10),textcoords='offset points');ax.set(xlabel='Food energy available (kcal/person/day)',ylabel='Anaemia prevalence (%)');ax.axvline(a.kcal.median(),ls='--',color=muted);ax.axhline(a.anemia.median(),ls='--',color=muted);ax.grid(alpha=.15);save(fig,2)
fig=f(3,'CONNECTED CONTEXT','Follow the relationships.','Live Cypher traverses country-year profiles, shared foods and nearest dietary peers.')
ax=fig.add_axes([.05,.13,.9,.56]);ax.set_xlim(0,10);ax.set_ylim(0,5);ax.axis('off')
for i,x in enumerate(pk.foods):
 if x['code'] not in ['animal','cereals','roots','pulses','vegetables','fruit']:continue
 y=4.5- .55*['animal','cereals','roots','pulses','vegetables','fruit'].index(x['code']);ax.plot([5,2.6],[2.5,y],color='#9cb787',lw=1.8);ax.scatter(2.6,y,s=100,c='#9cb787');ax.text(2.45,y,x['food']+'  '+f"{x['share']:.1f}%",ha='right',va='center',fontsize=12)
for i,x in enumerate(pk.peers):
 y=4-i*1.5;ax.plot([5,7.5],[2.5,y],color='#d79a87',lw=2);ax.scatter(7.5,y,s=120,c=rust);ax.text(7.65,y,x['country']+'\n'+str(x['anemia'])+'% anaemia',va='center',fontsize=12)
ax.scatter(5,2.5,s=4700,c=green,zorder=5);ax.text(5,2.5,'Pakistan\n2023',ha='center',va='center',color='white',weight='bold',zorder=6);save(fig,3)
fig=f(4,'TRADE EXPOSURE','Remove a supplier.','Hypothetical direct exposure in 2023: recorded raw wheat imports to Pakistan.')
t=sorted(d['trade']['586:wheat'],key=lambda x:x['tonnes'],reverse=True);total=sum(x['tonnes'] for x in t);ax=fig.add_axes([.16,.15,.53,.53]);ax.barh([x['supplier'] for x in t][::-1],[100*x['tonnes']/total for x in t][::-1],color=[green]*(len(t)-1)+[rust]);ax.set_xlabel('Share of recorded bilateral tonnes (%)');ax.grid(axis='x',alpha=.2);fig.text(.74,.49,f"{100*t[0]['tonnes']/total:.1f}%",fontsize=48,color=rust,weight='bold');fig.text(.74,.40,'direct exposure\nif top supplier removed',fontsize=16);fig.text(.74,.26,'Not a shortage forecast.',fontsize=13,color=muted);save(fig,4)
fig=f(5,'STATISTICAL EVIDENCE','Composition adds information.','Five-fold country-grouped cross-validation; no country crosses folds.')
ax=fig.add_axes([.25,.15,.42,.53]);m=d['stats']['models'];labels=['Ridge · baseline','Forest · baseline','Ridge · composition','Forest · composition'];ax.barh(labels[::-1],[x['mae'] for x in m][::-1],color=[rust,rust,green,green]);ax.set_xlim(0,9);ax.set_xlabel('Mean absolute error (percentage points)');ax.grid(axis='x',alpha=.2)
for i,x in enumerate(m[::-1]):ax.text(x['mae']+.08,i,str(x['mae']),va='center',fontsize=13)
fig.text(.73,.50,'−0.652',fontsize=39,color=green,weight='bold');fig.text(.73,.40,'Spearman correlation:\nanimal-product calorie\nshare and anaemia',fontsize=15);save(fig,5)
fig=f(6,'REPRODUCIBILITY','An inspectable graph.','No API keys. No database server. No private data.')
fig.text(.075,.60,'data/nutrition.rl',fontsize=31,weight='bold',color=green);fig.text(.075,.53,'2,605 nodes · 37,734 relationships · native Relate 1.6.0',fontsize=18)
fig.text(.075,.40,'python -m unittest test_graph -v',fontsize=19,family='monospace');fig.text(.075,.34,'python query_demo.py --m49 586 --food wheat',fontsize=17,family='monospace')
fig.text(.075,.21,'Live explorer: ananyamk1.github.io/beyond-calories/',fontsize=15,color=green)
fig.text(.075,.13,'Food availability ≠ individual intake or measured iron. Anaemia is multifactorial.',fontsize=14,color=muted);save(fig,6)
