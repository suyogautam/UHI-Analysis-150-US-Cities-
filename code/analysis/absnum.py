from core import *
import warnings;warnings.filterwarnings('ignore')
T=pd.read_csv('orig_city_table.csv')
P=pd.read_csv(os.path.join(ROOT,'data','prism','PRISM_mean_annual_precip_150_cities.csv'))[['CityKey','mean_annual_ppt_mm_2000_2024']].rename(columns={'mean_annual_ppt_mm_2000_2024':'Pp'})
fix={'Idaho Boise City':'Idaho Boise','Indiana Indianapolis city (balance)':'Indiana Indianapolis','Tennessee Nashville-Davidson metropolitan government (balance)':'Tennessee Nashville'}
P['CityKey']=P.CityKey.replace(fix);T=T.merge(P,on='CityKey');T=T.drop(columns=[c for c in ['CitySize','Hydroclimate'] if c in T]).merge(meta[['CityKey','CitySize','Hydroclimate']],on='CityKey')
print(len(T))
print('DAI~P r=%.2f p=%.1e rho=%.2f'%(*stats.pearsonr(T.DAI,T.Pp),stats.spearmanr(T.DAI,T.Pp).statistic))
m=smf.ols('DAI~Pp',T).fit();print('slope per100 %.2f R2 %.2f'%(m.params.Pp*100,m.rsquared))
print('DAI by hydro',T.groupby('Hydroclimate').DAI.mean().round(2).to_dict())
for f in ['C(CitySize)','Pp','C(Region)','C(Region)+Pp','C(Region)+Pp+C(CitySize)']:
    m=smf.ols('slopeD~'+f,T).fit();print(f,'R2 %.3f adj %.3f F %.2f p %.4f'%(m.rsquared,m.rsquared_adj,m.fvalue,m.f_pvalue))
a=smf.ols('slopeD~C(Region)',T).fit();b=smf.ols('slopeD~C(Region)+Pp',T).fit();c=smf.ols('slopeD~C(Region)+Pp+C(CitySize)',T).fit()
print('partial P',b.compare_f_test(a)[:2],'size',c.compare_f_test(b)[:2])
print('marine resid',smf.ols('DAI~Pp',T).fit().resid.groupby(T.Hydroclimate).mean().round(2).to_dict())
print('<500 DAI mean %.2f; >1000 %.2f'%(T[T.Pp<500].DAI.mean(),T[T.Pp>1000].DAI.mean()))
