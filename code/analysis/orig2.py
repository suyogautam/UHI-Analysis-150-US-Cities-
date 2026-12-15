from core import *
import glob,os,warnings;warnings.filterwarnings('ignore')
T=pd.read_csv('orig_city_table.csv').merge(pd.read_csv('main_city_table.csv')[['CityKey','sNDVIref','sNDVIurb','lat','lon','Grid_5deg_cluster']],on='CityKey')
# ERA5 consistency: reference LST (hottest month) annual anomaly vs ERA5 JJA t2m anomaly
A=pd.read_csv('orig_cityyear_d.csv');E=[]
for f in glob.glob(os.path.join(D,'revision_rse','era5','*.csv')):
    k=os.path.basename(f)[:-4];e=pd.read_csv(f);e['Year']=e.date.str[:4].astype(int)
    E.append(e.groupby('Year').t2m_C.mean().rename('t2m').reset_index().assign(CityKey=k))
E=pd.concat(E);A['k']=A.CityKey.str.replace(' ','_');E=E.rename(columns={'CityKey':'k'});X=A.merge(E,on=['k','Year']);print('ERA5 matched cities',X.CityKey.nunique())
rs=X.groupby('CityKey').apply(lambda g:g.R.corr(g.t2m));print('per-city r(ref LST, ERA5 t2m): median %.2f, >0.5 in %d'%(rs.median(),(rs>.5).sum()))
es=pd.DataFrame([(k,stats.theilslopes(g.t2m,g.Year)[0]*10) for k,g in X.dropna(subset=['t2m']).groupby('CityKey')],columns=['CityKey','sE']);T=T.merge(es,on='CityKey')
print('corr(day SUHI slope, ERA5 warming slope)=%.2f'%T.slopeD.corr(T.sE));print(T.groupby('Region').sE.mean().round(2).to_dict())
# mechanism
for f in ['C(Region)','sNDVIref','d_urb_pct','d_imperv_aoi','crop_pct_2019','C(Region)+sNDVIref']:
    m=smf.ols('slopeD ~ '+f,T).fit();print(f'{f:22s} R2={m.rsquared:.3f} p={m.f_pvalue:.1e}')
a=smf.ols('slopeD~sNDVIref+P_ann+CWD_ann+np.log(urb_area)+d_urb_pct',T).fit();b=smf.ols('slopeD~sNDVIref+P_ann+CWD_ann+np.log(urb_area)+d_urb_pct+C(Region)',T).fit()
print('region beyond covariates p=%.3f'%b.compare_f_test(a)[1])
mw=T[T.Region=='Midwest'];print('Midwest r(slope,crop%%)=%.2f p=%.3f; mean crop%% MW %.0f vs others %.0f'%(*stats.pearsonr(mw.slopeD,mw.crop_pct_2019),mw.crop_pct_2019.mean(),T[T.Region!='Midwest'].crop_pct_2019.mean()))
print('all r(slope,crop)=%.2f p=%.3f'%stats.pearsonr(T.slopeD,T.crop_pct_2019))
print(T.groupby('Region')[['d_urb_pct','d_imperv_aoi','sNDVIref','sNDVIurb']].mean().round(3))
# Moran
la,lo=np.radians(T.lat.values),np.radians(T.lon.values)
d=np.arccos(np.clip(np.sin(la[:,None])*np.sin(la)+np.cos(la[:,None])*np.cos(la)*np.cos(lo[:,None]-lo),-1,1))
W=np.zeros_like(d);[W.__setitem__((i,r),1) for i,r in enumerate(np.argsort(d,1)[:,1:9])];W/=W.sum(1,keepdims=True)
def mor(x):
    z=x-x.mean();I=lambda z:(z@W@z)/(z@z);rng=np.random.default_rng(0);I0=I(z);return I0,(1+sum(I(rng.permutation(z))>=I0 for _ in range(999)))/1000
for v in ['slopeD','slopeN','DAI']:print(v,'Moran %.2f p=%.3f'%mor(T[v].values))
print('resid region+NDVI Moran %.2f p=%.3f'%mor(smf.ols('slopeD~C(Region)+sNDVIref',T).fit().resid.values))
# segmented DAI
P=T.P_ann.values;y=T.DAI.values;best=None
for bp in np.arange(350,1200,10):
    Xm=np.c_[np.ones_like(P),P,np.maximum(P-bp,0)];c,res,*_=np.linalg.lstsq(Xm,y,rcond=None);sse=((y-Xm@c)**2).sum()
    if best is None or sse<best[0]:best=(sse,bp,c)
sl=((y-np.polyval(np.polyfit(P,y,1),P))**2).sum();sse,bp,c=best
print('DAI segmented bp=%d mm, slope below %.2f above %.2f per100mm, R2 %.2f vs linear %.2f'%(bp,c[1]*100,(c[1]+c[2])*100,1-sse/((y-y.mean())**2).sum(),1-sl/((y-y.mean())**2).sum()))
# davies-type: permutation-free bootstrap of bp
rng=np.random.default_rng(1);bps=[]
for _ in range(300):
    i=rng.integers(0,len(P),len(P));Pi,yi=P[i],y[i]
    bps.append(min(np.arange(350,1200,10),key=lambda b:((yi-np.c_[np.ones_like(Pi),Pi,np.maximum(Pi-b,0)]@np.linalg.lstsq(np.c_[np.ones_like(Pi),Pi,np.maximum(Pi-b,0)],yi,rcond=None)[0])**2).sum()))
print('bp bootstrap 90%% CI',np.percentile(bps,[5,95]))
T.to_csv('orig_city_table.csv',index=False)