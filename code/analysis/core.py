import sys; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from load import *
from scipy import stats
import pymannkendall as mk
import statsmodels.formula.api as smf
REG=['Midwest','Northeast','Southeast','Southwest','West']
def annual2(sens='A',agg='jja',mu='urb',mr='ref_elev',qc='std',tod='d',y0=2003,y1=2024,parts=False):
    out=[]
    cu,cr,ca=col(mu,sens,tod,qc),col(mr,sens,tod,qc),col('aoi',sens,tod,qc)
    sub=M[(M.Year>=y0)&(M.Year<=y1)]
    for (k,y),g in sub.groupby(['CityKey','Year']):
        if cu not in g: continue
        if agg=='jja':
            if g[cu].notna().sum()<3 or g[cr].notna().sum()<3: u=r=np.nan
            else: u,r=g[cu].mean(),g[cr].mean()
        elif agg=='hottest':
            s=g.dropna(subset=[col('aoi',sens,'d','std')])
            if s.empty: continue
            row=s.loc[s[col('aoi',sens,'d','std')].idxmax()]; u,r=row[cu],row[cr]
        else:
            row=g[g.Month==agg]; 
            if row.empty: continue
            u,r=row.iloc[0][cu],row.iloc[0][cr]
        out.append((k,y,u-r,u,r))
    A=pd.DataFrame(out,columns=['CityKey','Year','SUHI','U','R'])
    return A
def city_trends(A,v='SUHI'):
    r=[]
    for k,g in A.dropna(subset=[v]).groupby('CityKey'):
        if len(g)<15: continue
        g=g.sort_values('Year')
        s=stats.theilslopes(g[v],g.Year)[0]*10
        p=mk.original_test(g[v].values).p
        try: ph=mk.hamed_rao_modification_test(g[v].values).p
        except Exception: ph=np.nan
        r.append((k,s,p,ph,g[v].mean(),len(g)))
    t=pd.DataFrame(r,columns=['CityKey','slope','p_mk','p_hr','mean','n'])
    return t.merge(meta[['CityKey','Region','CitySize','Hydroclimate','Grid_5deg_cluster','lat','lon']],on='CityKey')
def region_tests(t,v='slope'):
    g=[t[t.Region==r][v] for r in REG]
    kw=stats.kruskal(*g).pvalue; an=stats.f_oneway(*g).pvalue
    # cluster-robust (5-degree grid) Wald test for region
    m=smf.ols(f'{v} ~ C(Region)',t).fit(cov_type='cluster',cov_kwds={'groups':t.Grid_5deg_cluster})
    names=[n for n in m.params.index if 'Region' in n]
    w=m.wald_test(' , '.join(f'{n}=0' for n in names),scalar=True).pvalue
    # permutation test (spatially naive) of F
    return kw,an,float(w)
