from core import *
from statsmodels.stats.multitest import multipletests
import warnings;warnings.filterwarnings('ignore')
rng=np.random.default_rng(42)
out={}
for tod in 'dn':
    A=pd.read_csv(f'orig_cityyear_{tod}.csv')
    t=city_trends(A);tu=city_trends(A,'U');tr=city_trends(A,'R')
    t=t.merge(tu[['CityKey','slope']].rename(columns={'slope':'sU'})).merge(tr[['CityKey','slope']].rename(columns={'slope':'sR'}))
    out[tod]=t
    g=t.groupby('Region')
    tab=pd.DataFrame({'mean':g.slope.mean(),'se':g.slope.sem(),'sd':g.slope.std(),
      'inc':g.apply(lambda x:((x.p_mk<.05)&(x.slope>0)).sum()),'dec':g.apply(lambda x:((x.p_mk<.05)&(x.slope<0)).sum()),
      'U':g.sU.mean(),'R':g.sR.mean(),'npos':g.apply(lambda x:(x.slope>0).sum())})
    tab.loc['All']=[t.slope.mean(),t.slope.sem(),t.slope.std(),((t.p_mk<.05)&(t.slope>0)).sum(),((t.p_mk<.05)&(t.slope<0)).sum(),t.sU.mean(),t.sR.mean(),(t.slope>0).sum()]
    print('\nTABLE1',tod);print(tab.round(2))
    print('KW H=%.1f p=%.3f'%stats.kruskal(*[t[t.Region==r].slope for r in REG]))
    print('urban vs veg excess %.2f, n cities U>R %d, wilcoxon p %.1e; r(U,R)=%.2f'%((t.sU-t.sR).mean(),(t.sU>t.sR).sum(),stats.wilcoxon(t.sU,t.sR).pvalue,t.sU.corr(t.sR)))
    # Delta3 / phases
    A['ph']=pd.cut(A.Year,[1999,2006,2012,2018,2024],labels=[1,2,3,4])
    P=A.groupby(['CityKey','ph']).SUHI.mean().unstack().merge(meta[['CityKey','Region']].set_index('CityKey'),left_index=True,right_index=True)
    P['d3']=P[4]-P[3];P['d1']=P[2]-P[1];P['d2']=P[3]-P[2]
    print('phase means',P[[1,2,3,4]].mean().round(2).to_dict(),'d1 %.2f d2 %.2f d3 %.2f'%(P.d1.mean(),P.d2.mean(),P.d3.mean()), 'wil d1 %.1e d2 %.1e'%(stats.wilcoxon(P.d1).pvalue,stats.wilcoxon(P.d2).pvalue))
    rows=[]
    for r in REG+['All']:
        x=(P if r=='All' else P[P.Region==r]).d3.values
        bs=[rng.choice(x,len(x)).mean() for _ in range(10000)]
        rows.append((r,x.mean(),*np.percentile(bs,[2.5,97.5]),(x<0).sum(),stats.wilcoxon(x).pvalue,stats.binomtest(int((x<0).sum()),len(x)).pvalue))
    D=pd.DataFrame(rows,columns=['Region','mean','lo','hi','neg','p','sign_p']).set_index('Region');out['D'+tod]=D
    print('TABLE2',tod);print(D.round(3))
# BH over the 10 regional tests (5 regions x day/night)
pp=np.r_[out['Dd'].p[:5],out['Dn'].p[:5]];q=multipletests(pp,method='fdr_bh')[1]
print('\nBH q day',dict(zip(REG,q[:5].round(3))),'\nBH q night',dict(zip(REG,q[5:].round(3))))
d,n=out['d'],out['n']
print('BH q<0.05 day',multipletests(d.p_mk,method='fdr_bh')[0].sum() ,'within-300 day/night:',end=' ')
r=multipletests(np.r_[d.p_mk,n.p_mk],method='fdr_bh')[0];print(r[:150].sum(),r[150:].sum())
x=d[['CityKey','slope','mean']].merge(n[['CityKey','slope','mean']],on='CityKey');print('r day-night means %.2f trends %.2f'%(x.mean_x.corr(x.mean_y),x.slope_x.corr(x.slope_y)))
for tod in 'dn': out[tod].to_csv(f'tab1_city_{tod}.csv',index=False)
out['Dd'].to_csv('tab2_day.csv');out['Dn'].to_csv('tab2_night.csv')
