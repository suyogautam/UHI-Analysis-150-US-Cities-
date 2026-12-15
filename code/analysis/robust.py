from core import *
import warnings;warnings.filterwarnings('ignore')
base=dict(sens='TA',agg='hottest',mu='urb',mr='ref',y0=2000)
specs=[('Baseline (published configuration)',{}),
('Aqua only, 2003–2024',dict(sens='A',y0=2003)),('Terra only',dict(sens='T')),
('Fixed June–August mean',dict(agg='jja')),('Strict QC (LST error ≤ 1 K)',dict(qc='str')),
('Reference within ±50 m of urban elevation',dict(mr='ref_elev')),
('Pure pixels (class share ≥ 50%)',dict(mu='urb_pure',mr='ref_pure')),
('Stable land cover (same class 2001 and 2019)',dict(mu='urb_stab',mr='ref_stab')),
('NLCD 2019 for 2020–2024 (no 2021 map)',dict(mu='urb_r19',mr='ref_r19')),
('Record ends 2021 (before orbit drift)',dict(y1=2021))]
rows=[];bs={}
for lab,kw in specs:
    r=[lab]
    for tod in 'dn':
        a=dict(base,tod=tod);a.update(kw);A=annual2(**a);t=city_trends(A)
        if lab.startswith('Baseline'): bs[tod]=t.set_index('CityKey').slope
        g=t.groupby('Region').slope.mean();rho=stats.spearmanr(t.set_index('CityKey').slope,bs[tod].reindex(t.CityKey)).statistic
        r+= [len(t),A.groupby('CityKey').SUHI.mean().mean(),t.slope.mean(),g['West'],g['Midwest'],stats.kruskal(*[t[t.Region==x].slope for x in REG]).pvalue,rho]
    rows.append(r)
cols=['spec']+[f'{p}_{tod}' for tod in 'DN' for p in ['n','mean','slope','W','MW','KWp','rho']]
R=pd.DataFrame(rows,columns=cols);R.to_csv('robustness_table.csv',index=False)
pd.set_option('display.width',250);print(R.round(3).to_string())
