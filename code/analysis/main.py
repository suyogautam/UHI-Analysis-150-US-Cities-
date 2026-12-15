from core import *
C=pd.read_csv('city_covariates.csv')
Ad=annual2(tod='d'); An=annual2(tod='n')
Ad.to_csv('main_cityyear_day.csv',index=False); An.to_csv('main_cityyear_night.csv',index=False)
td=city_trends(Ad); tn=city_trends(An)
tdU=city_trends(Ad,'U'); tdR=city_trends(Ad,'R'); tnU=city_trends(An,'U'); tnR=city_trends(An,'R')
T=td[['CityKey','Region','slope','p_mk','p_hr','mean']].rename(columns={'slope':'sD','p_mk':'pD','p_hr':'phD','mean':'mD'})
T=T.merge(tn[['CityKey','slope','p_mk','p_hr','mean']].rename(columns={'slope':'sN','p_mk':'pN','p_hr':'phN','mean':'mN'}),on='CityKey')
T=T.merge(tdU[['CityKey','slope']].rename(columns={'slope':'sDU'}),on='CityKey').merge(tdR[['CityKey','slope']].rename(columns={'slope':'sDR'}),on='CityKey')
T=T.merge(tnU[['CityKey','slope']].rename(columns={'slope':'sNU'}),on='CityKey').merge(tnR[['CityKey','slope']].rename(columns={'slope':'sNR'}),on='CityKey')
T=T.merge(C,on='CityKey').merge(meta[['CityKey','CitySize','Hydroclimate','Grid_5deg_cluster','lat','lon']],on='CityKey')
T['DAI']=T.mD-T.mN
T.to_csv('main_city_table.csv',index=False)
print('cities',len(T))
print('== Main means: day SUHI %.2f night %.2f DAI %.2f; day slope %.3f night slope %.3f'%(T.mD.mean(),T.mN.mean(),T.DAI.mean(),T.sD.mean(),T.sN.mean()))
print('one-sample t day slope p=%.4f, night p=%.3f; Wilcoxon day p=%.4f'%(stats.ttest_1samp(T.sD,0).pvalue,stats.ttest_1samp(T.sN,0).pvalue,stats.wilcoxon(T.sD).pvalue))
g=T.groupby('Region'); print(g[['mD','mN','DAI','sD','sN','sDU','sDR','sNU','sNR']].mean().round(2).to_string())
print('SD by region:'); print(g[['sD','sN']].std().round(2).to_string())
# BH multiple testing
from statsmodels.stats.multitest import multipletests
for c in ['pD','phD','pN','phN']:
    pass
allp=np.r_[T.phD.values,T.phN.values]; rej=multipletests(allp,method='fdr_bh')[0]
print('HR-sig day/night nominal',(T.phD<.05).sum(),(T.phN<.05).sum(),' BH-sig of 300:',rej.sum(), ' day',rej[:len(T)].sum(),' night',rej[len(T):].sum())
allp=np.r_[T.pD.values,T.pN.values]; print('original MK BH-sig:',multipletests(allp,method='fdr_bh')[0].sum())
# components
print('corr sD~sDU %.2f  sD~sDR %.2f'%(T.sD.corr(T.sDU),T.sD.corr(T.sDR)))
print('urban vs ref day slope means %.3f %.3f ; night %.3f %.3f'%(T.sDU.mean(),T.sDR.mean(),T.sNU.mean(),T.sNR.mean()))
# cool islands
cool=T.mD<0; print('cool-island cities (main):',cool.sum(), T[cool].Region.value_counts().to_dict())
print('slope cool %.3f vs others %.3f'%(T[cool].sD.mean(),T[~cool].sD.mean()))
t2=T[~cool].copy(); t2['Grid_5deg_cluster']=t2.Grid_5deg_cluster
print('excluding cool: region tests day',region_tests(t2.rename(columns={'sD':'slope'})), t2.groupby('Region').sD.mean().round(2).to_dict())
# region tests main
print('region tests day',region_tests(T.rename(columns={'sD':'slope'})),' night',region_tests(T.rename(columns={'sN':'slope'})))
