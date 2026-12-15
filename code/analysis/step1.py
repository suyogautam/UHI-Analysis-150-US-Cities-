from core import *
import warnings;warnings.filterwarnings('ignore')
T=pd.read_csv('orig_city_table.csv');aoi=col('aoi','TA','d','std')
# 1. hottest-month selection + valid obs in the selected month
S=M[(M.Year>=2000)].dropna(subset=[aoi]);S=S.loc[S.groupby(['CityKey','Year'])[aoi].idxmax()]
print('Hottest month share:',(S.Month.value_counts(normalize=True)*100).round(1).to_dict())
print(S.merge(meta[['CityKey','Region']]).groupby('Region').Month.value_counts(normalize=True).unstack().mul(100).round(0))
for tod in 'dn':
    for z in ['urb','ref']:
        c=f'{z}__TA_cnt_{tod}_std_median';print(tod,z,'median valid days/pixel in selected month: median %.0f, p10 %.0f, min %.0f'%(S[c].median(),S[c].quantile(.1),S[c].min()))
cs=S.merge(meta[['CityKey','Region']]).groupby('Region')[[f'urb__TA_cnt_{t}_std_median' for t in 'dn']+[f'ref__TA_cnt_{t}_std_median' for t in 'dn']].median();print(cs)
S[['CityKey','Year','Month']+[c for c in S if '__TA_cnt_' in c and '_std_median' in c]].to_csv('table_obs_counts.csv',index=False)
# 2. fixed JJA window, TA
for tod in 'dn':
    t=city_trends(annual2(sens='TA',agg='jja',mr='ref',tod=tod,y0=2000))
    print(f'JJA {tod}: mean slope {t.slope.mean():+.3f}',t.groupby('Region').slope.mean().round(2).to_dict(),'KW %.3f AN %.3f CW %.3f'%region_tests(t))
# 3. continuous size
for y in ['slopeD','slopeN']:
    m=smf.ols(f'{y}~np.log(urb_area)',T).fit();print(y,'log urban area b=%.3f p=%.2f'%(m.params.iloc[1],m.pvalues.iloc[1]))
    m=smf.ols(f'{y}~np.log(urb_area)+C(Region)',T).fit();print('   +region b=%.3f p=%.2f'%(m.params.iloc[-1],m.pvalues.iloc[-1]))
# 4. Koppen
print(T.KG2.value_counts().to_dict())
k=T.groupby('KG2').filter(lambda g:len(g)>=5)
for y in ['slopeD','slopeN']:
    print(y,'Koppen KW p=%.3f'%stats.kruskal(*[g[y] for _,g in k.groupby('KG2')]).pvalue,k.groupby('KG2')[y].agg(['size','mean']).round(2).T.to_dict())
a=smf.ols('slopeD~C(KG2)',k).fit();b=smf.ols('slopeD~C(KG2)+C(Region)',k).fit();print('region beyond Koppen p=%.4f'%b.compare_f_test(a)[1])
# 5. low reference share
T['lowref']=T.ref_pct_2019<10;print('cities with ref<10%%: %d'%T.lowref.sum(),T[T.lowref].Region.value_counts().to_dict())
for y in ['slopeD','slopeN']:print(y,'low-ref %.3f vs others %.3f, MWU p=%.2f'%(T[T.lowref][y].mean(),T[~T.lowref][y].mean(),stats.mannwhitneyu(T[T.lowref][y],T[~T.lowref][y]).pvalue))
x=T[~T.lowref];print('excluding low-ref: KW %.4f'%stats.kruskal(*[x[x.Region==r].slopeD for r in REG]).pvalue, x.groupby('Region').slopeD.mean().round(2).to_dict())
print('ref_pct summary',T.ref_pct_2019.describe().round(1).to_dict())
