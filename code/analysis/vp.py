from core import *
T=pd.read_csv('main_city_table.csv')
T['lUA']=np.log(T.urb_area); T['P100']=T.P_ann/100; T['CWD100']=T.CWD_ann/100
# NDVI trend of reference & urban
ndr=[];
for k,g in M[(M.Year>=2003)].groupby('CityKey'):
    a=g.groupby('Year')[['ref_elev__ndvi_median','urb__ndvi_median']].mean().dropna()
    ndr.append((k,stats.theilslopes(a.iloc[:,0],a.index)[0]*10,stats.theilslopes(a.iloc[:,1],a.index)[0]*10,a.iloc[:,0].mean()))
T=T.merge(pd.DataFrame(ndr,columns=['CityKey','sNDVIref','sNDVIurb','NDVIref']),on='CityKey')
T.to_csv('main_city_table.csv',index=False)
def fit(f,y='sD'):
    m=smf.ols(f'{y} ~ {f}',T).fit(); return m
for y in ['sD','sN']:
    print('====',y)
    for f in ['C(Region)','C(KG2)','P100','CWD100','P100 + CWD100','lUA','d_urb_pct','d_imperv_aoi','sNDVIref','sNDVIurb','mD','C(Region) + P100','C(Region) + C(KG2)','C(KG2) + P100 + CWD100 + lUA + d_urb_pct + sNDVIref','C(Region) + P100 + CWD100 + lUA + d_urb_pct + sNDVIref']:
        m=fit(f,y); print(f'{f:65s} R2={m.rsquared:.3f} adjR2={m.rsquared_adj:+.3f} F p={m.f_pvalue:.2e}')
# does region add beyond climate? nested F
for y in ['sD']:
    a=fit('C(KG2) + P100 + CWD100 + lUA + d_urb_pct + sNDVIref',y); b=fit('C(KG2) + P100 + CWD100 + lUA + d_urb_pct + sNDVIref + C(Region)',y)
    print('region beyond covariates: F p', b.compare_f_test(a))
    a=fit('C(Region)',y); b=fit('C(Region) + P100 + CWD100',y); print('climate beyond region:', b.compare_f_test(a))
    a=fit('C(Region)',y); b=fit('C(Region) + sNDVIref',y); print('NDVIref beyond region:', b.compare_f_test(a), b.params['sNDVIref'])
    print(fit('sNDVIref').params, fit('sNDVIref').pvalues)
print('corr sD vs sNDVIref %.2f, sD vs d_urb_pct %.2f, sD vs d_imperv %.2f'%(T.sD.corr(T.sNDVIref),T.sD.corr(T.d_urb_pct),T.sD.corr(T.d_imperv_aoi)))
print(T.groupby('Region')[['d_urb_pct','d_imperv_aoi','sNDVIref','sNDVIurb','NDVIref']].mean().round(3))
