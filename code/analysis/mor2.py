from core import *
T=pd.read_csv('orig_city_table.csv');T=T.drop(columns=[c for c in T if c.startswith(('lat','lon'))]).merge(meta[['CityKey','lat','lon']],on='CityKey')
la,lo=np.radians(T.lat.values),np.radians(T.lon.values)
d=np.arccos(np.clip(np.sin(la[:,None])*np.sin(la)+np.cos(la[:,None])*np.cos(la)*np.cos(lo[:,None]-lo),-1,1))
W=np.zeros_like(d)
for i,r in enumerate(np.argsort(d,1)[:,1:9]):W[i,r]=1
W/=W.sum(1,keepdims=True)
def mor(x):
    z=x-x.mean();I=lambda z:(z@W@z)/(z@z);rng=np.random.default_rng(0);I0=I(z);return I0,(1+sum(I(rng.permutation(z))>=I0 for _ in range(999)))/1000
print('day raw %.2f %.3f'%mor(T.slopeD.values),'resid region %.2f %.3f'%mor(smf.ols('slopeD~C(Region)',T).fit().resid.values),'night raw %.2f %.3f'%mor(T.slopeN.values))
