"""QP1: compara a recomendação dos jogos AAA (C4) com a dos demais jogos da Steam.
Entradas: base_final/descricao_base.json, base_final/jogos_aaa.parquet (Drive),
dados_derivados/sprint1_resumo_dataset.json e dados_derivados/reviews_por_jogo_idioma.csv.
Saídas: resultados/qp1/ (tabelas por variável, qui-quadrado e V de Cramér)."""
import json, numpy as np, pandas as pd
from scipy.stats import chi2_contingency
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent          # raiz do repositório
U = str(RAIZ)
SAIDA = RAIZ / 'resultados' / 'qp1'; SAIDA.mkdir(parents=True, exist_ok=True)
A=json.load(open(f'{U}/base_final/descricao_base.json'))
T=json.load(open(f'{U}/dados_derivados/sprint1_resumo_dataset.json'))
c4=pd.read_parquet(f'{U}/base_final/jogos_aaa.parquet')   # baixar do Drive (ver README)
r=pd.read_csv(f'{U}/dados_derivados/reviews_por_jogo_idioma.csv')
out={}
def chi(tab):
    tab=np.asarray(tab,float); c2,p,dof,_=chi2_contingency(tab,correction=False)
    n=tab.sum(); k=min(tab.shape)-1
    return dict(chi2=float(c2),dof=int(dof),p=float(p),V=float(np.sqrt(c2/(n*k))))
# --- total
nA=A['reviews']; pA=A['pos_total']
nT=T['n_reviews']; pT=round(T['pos_rate']*nT)
nD=nT-nA; pD=pT-pA
# registered-games only via per game file
r['aaa']=r.game_id.isin(c4.game_id)
g=r.groupby('aaa')[['n','pos']].sum()
out['total']=dict(aaa_n=nA,aaa_pos=pA,aaa_rate=100*pA/nA,demais_n=nD,demais_pos=pD,demais_rate=100*pD/nD,
  completa_n=nT,orfas=nT-int(r.n.sum()),
  arquivo_por_jogo={str(k):dict(n=int(v.n),pos=int(v.pos),rate=100*v.pos/v.n) for k,v in g.iterrows()},
  **chi([[pA,nA-pA],[pD,nD-pD]]))
print(json.dumps(out['total'],indent=1))

def comp(dA, dT, rate_T_is_frac=True, cats=None):
    rows=[]
    for k in (cats or dA.keys()):
        if k not in dA or k not in dT: continue
        na,pa=dA[k]['n'],dA[k]['pos']
        nt=dT[k]['n']; pt=round(dT[k]['pos']*nt) if rate_T_is_frac else dT[k]['pos']
        nd,pd_=nt-na,pt-pa
        rows.append(dict(cat=k,aaa_n=na,aaa_rate=100*pa/na,dem_n=nd,dem_rate=100*pd_/nd,dif_pp=100*pa/na-100*pd_/nd,aaa_pos=pa,dem_pos=pd_))
    df=pd.DataFrame(rows)
    df['aaa_share']=100*df.aaa_n/df.aaa_n.sum(); df['dem_share']=100*df.dem_n/df.dem_n.sum()
    # V da diferença de recomendação dentro de cada faixa
    df['V_rec']=[chi([[x.aaa_pos,x.aaa_n-x.aaa_pos],[x.dem_pos,x.dem_n-x.dem_pos]])['V'] for x in df.itertuples()]
    dist=chi([df.aaa_n.values,df.dem_n.values])   # distribuição das avaliações pelas faixas
    return df, dist
res={}
pt_order=['<1h','1-5h','5-20h','20-50h','50-100h','100-500h','500h+']
for nome,dA,dT,cats in [('horas',A['pt_bin'],T['pt_bin'],pt_order),('ano',A['ano'],T['year'],[str(y) for y in range(2010,2027)]),
                         ('acesso_antecipado',A['written_during_early_access'],T['written_during_early_access'],None),
                         ('gratis',A['received_for_free'],T['received_for_free'],None),
                         ('compra_steam',A['steam_purchase'],T['steam_purchase'],None),
                         ('steam_deck',A['primarily_steam_deck'],T['primarily_steam_deck'],None)]:
    df,dist=comp(dA,dT,True,cats); res[nome]=(df,dist)
# idioma: exato pelo arquivo por jogo
li=r.groupby(['language','aaa'])[['n','pos']].sum().unstack()
lang=pd.DataFrame({'aaa_n':li['n'][True],'aaa_pos':li['pos'][True],'dem_n':li['n'][False],'dem_pos':li['pos'][False]}).fillna(0)
lang['aaa_rate']=100*lang.aaa_pos/lang.aaa_n; lang['dem_rate']=100*lang.dem_pos/lang.dem_n; lang['dif_pp']=lang.aaa_rate-lang.dem_rate
lang['aaa_share']=100*lang.aaa_n/lang.aaa_n.sum(); lang['dem_share']=100*lang.dem_n/lang.dem_n.sum()
lang=lang.sort_values('aaa_n',ascending=False)
lang['V_rec']=[chi([[x.aaa_pos,x.aaa_n-x.aaa_pos],[x.dem_pos,x.dem_n-x.dem_pos]])['V'] for x in lang.itertuples()]
res['idioma']=(lang.reset_index().rename(columns={'language':'cat'}),chi([lang.aaa_n.values,lang.dem_n.values]))
# publicadora
pub=r[r.aaa].merge(c4[['game_id','grupo_publicadora']],on='game_id').groupby('grupo_publicadora')[['n','pos']].sum()
pub['rate']=100*pub.pos/pub.n; pub['share']=100*pub.n/pub.n.sum(); pub['dif_vs_demais']=pub.rate-out['total']['demais_rate']
pub['jogos_com_review']=r[r.aaa].merge(c4[['game_id','grupo_publicadora']],on='game_id').groupby('grupo_publicadora').game_id.nunique()
pub=pub.sort_values('rate',ascending=False)
out['publicadora_chi']=chi(np.c_[pub.pos.values,(pub.n-pub.pos).values])
out['publicadora_chi_mais_demais']=chi(np.r_[np.c_[pub.pos.values,(pub.n-pub.pos).values],[[out['total']['demais_pos'],out['total']['demais_n']-out['total']['demais_pos']]]])
pd.set_option('display.width',220); pd.set_option('display.float_format',lambda v:f'{v:,.2f}')
for k,(df,dist) in res.items():
    print('\n=====',k,'distribuição V=',round(dist['V'],4))
    print(df[['cat','aaa_n','aaa_share','aaa_rate','dem_n','dem_share','dem_rate','dif_pp','V_rec']].head(12).to_string(index=False))
    df.to_csv(SAIDA/f'qp1_{k}.csv',index=False); out[k+'_dist']=dist
print('\n===== publicadora',out['publicadora_chi'],out['publicadora_chi_mais_demais']); print(pub.to_string())
pub.to_csv(SAIDA/'qp1_publicadora.csv')
json.dump(out,open(SAIDA/'qp1_resumo.json','w'),indent=1,default=float)
