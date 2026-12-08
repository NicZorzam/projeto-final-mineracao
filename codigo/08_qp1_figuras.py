"""QP1: figuras do artigo (horas/ano e publicadoras), a partir de resultados/qp1/."""
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent.parent / "resultados" / "qp1")
import pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, json
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.spines.top':False,'axes.spines.right':False,
 'axes.edgecolor':'#9c9c9c','axes.labelcolor':'#333','xtick.color':'#555','ytick.color':'#555'})
B,O,TXT='#257de0','#f47230','#333333'
h=pd.read_csv('qp1_horas.csv'); a=pd.read_csv('qp1_ano.csv'); a=a[a.cat>=2013]
fig,ax=plt.subplots(1,2,figsize=(6.3,2.4),sharey=True)
lab={'<1h':'<1','1-5h':'1–5','5-20h':'5–20','20-50h':'20–50','50-100h':'50–\n100','100-500h':'100–\n500','500h+':'500+'}
for axx,df,x,xl in [(ax[0],h,[lab[c] for c in h.cat],'Horas jogadas até a avaliação'),(ax[1],a,a.cat.astype(str),'Ano da avaliação')]:
    axx.plot(x,df.aaa_rate,'-o',color=B,lw=2,ms=4,label='AAA',zorder=3)
    axx.plot(x,df.dem_rate,'-s',color=O,lw=2,ms=4,label='Demais',zorder=2)
    axx.set_xlabel(xl); axx.grid(axis='y',color='#e6e6e6',lw=.6); axx.set_axisbelow(True)
ax[1].set_xticks(range(len(a))); ax[1].set_xticklabels([str(y)[2:] if i%2==0 else '' for i,y in enumerate(a.cat)])
ax[1].set_xticklabels(["'"+str(y)[2:] for y in a.cat],fontsize=6.5)
ax[0].tick_params(axis='x',labelsize=6.5)
ax[0].set_ylabel('Avaliações positivas (%)'); ax[0].set_ylim(45,100)
ax[0].text(0.08,51.7,'51,7',color=TXT,fontsize=7,va='center'); ax[0].text(0.08,67.6,'67,6',color=TXT,fontsize=7,va='bottom')
ax[0].legend(frameon=False,loc='lower right'); ax[0].set_title('(a)',loc='left',fontsize=8); ax[1].set_title('(b)',loc='left',fontsize=8)
fig.tight_layout(); fig.savefig('fig_qp1_horas_ano.pdf'); fig.savefig('fig_qp1_horas_ano.png',dpi=200)
p=pd.read_csv('qp1_publicadora.csv'); p=p[~p.grupo_publicadora.str.contains(';')].sort_values('rate')
R=json.load(open('qp1_resumo.json'))['total']
fig,ax=plt.subplots(figsize=(6.3,3.0))
ax.barh(p.grupo_publicadora,p.rate,color=B,height=.7,zorder=3)
for y,v in enumerate(p.rate): ax.text(v+.4,y,f'{v:.1f}'.replace('.',','),va='center',fontsize=6.5,color=TXT,zorder=6,bbox=dict(facecolor='white',edgecolor='none',pad=0.6))
ax.axvline(R['demais_rate'],color=O,ls='--',lw=1.2,zorder=4); ax.text(R['demais_rate']+.3,len(p)-.4,'demais jogos (86,0)',color=TXT,fontsize=6.5)
ax.axvline(R['aaa_rate'],color='#555',ls=':',lw=1.2,zorder=4); ax.text(R['aaa_rate']-.3,len(p)-.4,'AAA (84,4)',color=TXT,fontsize=6.5,ha='right')
ax.set_xlim(55,100); ax.set_xlabel('Avaliações positivas (%)'); ax.tick_params(axis='y',length=0,labelsize=7)
ax.grid(axis='x',color='#e6e6e6',lw=.6); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig('fig_qp1_publicadoras.pdf'); fig.savefig('fig_qp1_publicadoras.png',dpi=200)
