from core import *
from statsmodels.stats.multitest import multipletests
import warnings;warnings.filterwarnings('ignore')
C=pd.read_csv('city_covariates.csv')
def pett(x):
    n=len(x);U=[sum(np.sign(x[j]-x[i]) for i in range(t+1) for j in range(t+1,n)) for t in range(n-1)]
    k=int(np.argmax(np.abs(U)));K=abs(U[k]);return k,min(1,2*np.exp(-6*K**2/(n**3+n**2)))
R={}
for tod in 'dn':
    A=annual2(sens='TA',agg='hottest',mr='ref',tod=tod,y0=2000);A.to_csv(f'orig_cityyear_{tod}.csv',index=False)
    t=city_trends(A);R[tod]=t
    s=A.groupby('Year').SUHI.mean();k,pp=pett(s.values)
    print(f'\n===== {"DAY" if tod=="d" else "NIGHT"}  n cities={len(t)}  mean SUHI={t["mean"].mean():.2f}')
    print(f'mean city slope {t.slope.mean():+.3f} (t p={stats.ttest_1samp(t.slope,0).pvalue:.1e}); national series slope {stats.theilslopes(s.values,s.index)[0]*10:+.3f} HR p={mk.hamed_rao_modification_test(s.values).p:.3f}; Pettitt {s.index[k+1]} p={pp:.2f}')
    s2=s.loc[2019:];print(f'2019-24 slope {stats.theilslopes(s2.values,s2.index)[0]*10:+.2f}, MK p={mk.original_test(s2.values).p:.2f}; 2000-2018 vs 2019-24 mean {s.loc[:2018].mean():.2f} vs {s2.mean():.2f}')
    print(t.groupby('Region').agg(n=('slope','size'),mean=('mean','mean'),slope=('slope','mean'),sd=('slope','std'),pos=('slope',lambda x:(x>0).mean())).round(3))
    print('KW %.3g ANOVA %.3g cluster-Wald %.3g'%region_tests(t))
    for grp in ['CitySize','Hydroclimate']:
        g=[x.slope for _,x in t.groupby(grp)];print(grp,'KW %.3g'%stats.kruskal(*g).pvalue, t.groupby(grp).slope.mean().round(3).to_dict())
    print('nominal MK sig',(t.p_mk<.05).sum(),' HR sig',(t.p_hr<.05).sum())
    # one-sample per region with BH (Table 2)
    pr=[stats.wilcoxon(t[t.Region==r].slope).pvalue for r in REG]
    print('region wilcoxon p',dict(zip(REG,np.round(pr,3))),'BH',dict(zip(REG,np.round(multipletests(pr,method='fdr_bh')[1],3))))
    A.to_csv(f'o_{tod}.csv')
allp=np.r_[R['d'].p_hr.fillna(1),R['n'].p_hr.fillna(1)];print('\nBH sig across 300 (HR):',multipletests(allp,method='fdr_bh')[0].sum(), ' (orig MK):',multipletests(np.r_[R['d'].p_mk,R['n'].p_mk],method='fdr_bh')[0].sum())
# compare with published
pub_t=city_trends(pub_d:=pub.rename(columns={pub.filter(like='day').columns[0]:'SUHI'})) if False else None
T=R['d'][['CityKey','slope','mean','Region']].merge(R['n'][['CityKey','slope','mean']],on='CityKey',suffixes=('D','N'))
T['DAI']=T.meanD-T.meanN;T=T.merge(C,on='CityKey');T.to_csv('orig_city_table.csv',index=False)
print('cool-island cities',(T.meanD<0).sum(),T[T.meanD<0].Region.value_counts().to_dict())
x=T[T.meanD>=0];print('excl cool: KW %.3g ANOVA %.3g'%(stats.kruskal(*[x[x.Region==r].slopeD for r in REG]).pvalue,stats.f_oneway(*[x[x.Region==r].slopeD for r in REG]).pvalue))
print('DAI~P_ann r=%.2f; meanD~P r=%.2f; meanN~P r=%.2f; corr(DAI,meanD)=%.2f'%(T.DAI.corr(T.P_ann),T.meanD.corr(T.P_ann),T.meanN.corr(T.P_ann),T.DAI.corr(T.meanD)))
