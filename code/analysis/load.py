import pandas as pd, numpy as np, glob, warnings
warnings.filterwarnings('ignore')
import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
D=os.path.join(ROOT,'data')
meta=pd.read_csv(f'{D}/outputs/city_metadata_and_clusters.csv'); meta['CityKey']=meta.State+' '+meta.City
M=pd.concat([pd.read_csv(f) for f in glob.glob(f'{D}/revision_rse/monthly/*.csv')],ignore_index=True).copy()
pub=pd.read_csv(f'{D}/outputs/city_year_suhi_150.csv')
fix={'Idaho Boise City':'Idaho Boise','Indiana Indianapolis city (balance)':'Indiana Indianapolis','Tennessee Nashville-Davidson metropolitan government (balance)':'Tennessee Nashville'}
pub['CityKey']=pub.CityKey.replace(fix)
def col(mask,sens,tod,qc='std'): return f'{mask}__{sens}_{tod}_{qc}_median'
def annual(M,sens='TA',agg='hottest',mask_u='urb',mask_r='ref',qc='std',sel_sens=None,tod='d'):
    """Return city-year SUHI. agg: hottest (by AOI median day LST of sel_sens, std QC), jja (mean of 3 months), or month int."""
    sel_sens=sel_sens or sens
    out=[]
    for (k,y),g in M.groupby(['CityKey','Year']):
        if agg=='hottest':
            s=g.dropna(subset=[col('aoi',sel_sens,'d')])
            if s.empty: continue
            r=s.loc[s[col('aoi',sel_sens,'d')].idxmax()]
            v=r.get(col(mask_u,sens,tod,qc),np.nan)-r.get(col(mask_r,sens,tod,qc),np.nan)
        elif agg=='jja':
            if col(mask_u,sens,tod,qc) not in g: continue
            vv=(g[col(mask_u,sens,tod,qc)]-g[col(mask_r,sens,tod,qc)])
            v=vv.mean() if vv.notna().sum()==3 else np.nan
        else:
            r=g[g.Month==agg]
            if r.empty or col(mask_u,sens,tod,qc) not in r: continue
            r=r.iloc[0]; v=r[col(mask_u,sens,tod,qc)]-r[col(mask_r,sens,tod,qc)]
        out.append((k,y,v))
    return pd.DataFrame(out,columns=['CityKey','Year','SUHI'])
