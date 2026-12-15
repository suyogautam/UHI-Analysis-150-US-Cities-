from core import *
import warnings;warnings.filterwarnings('ignore')
T=pd.read_csv('orig_city_table.csv')
for lab,kw in [('Terra only',dict(sens='T')),('Aqua only 2003+',dict(sens='A',y0=2003)),('TA to 2021',dict(sens='TA',y1=2021)),('TA strict QC',dict(sens='TA',qc='str')),('TA elev ref',dict(sens='TA',mr='ref_elev')),('TA pure',dict(sens='TA',mu='urb_pure',mr='ref_pure')),('TA stable mask',dict(sens='TA',mu='urb_stab',mr='ref_stab'))]:
  for tod in 'dn':
    a=dict(sens='TA',agg='hottest',mr='ref',tod=tod,y0=2000);a.update(kw);t=city_trends(annual2(**a))
    r=t.groupby('Region').slope.mean()
    print(f'{lab:16s}{tod} mean {t.slope.mean():+.3f} | '+' '.join(f'{x[:2]} {v:+.2f}' for x,v in r.items())+' | KW %.3f AN %.3f CW %.3f'%region_tests(t))
mw=T[T.Region=='Midwest'];print('Midwest slope, crop<median %.3f vs crop>=median %.3f'%(mw[mw.crop_pct_2019<mw.crop_pct_2019.median()].slopeD.mean(),mw[mw.crop_pct_2019>=mw.crop_pct_2019.median()].slopeD.mean()))
