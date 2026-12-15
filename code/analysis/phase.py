from core import *
import pymannkendall as mk
for tod in ['d','n']:
  for sens,y0 in [('A',2003),('TA',2000)]:
    A=annual2(sens=sens,tod=tod,y0=y0)
    s=A.groupby('Year').SUHI.mean()
    pt=mk.hamed_rao_modification_test(s.values)
    # Pettitt
    x=s.values;n=len(x);U=[sum(np.sign(x[j]-x[i]) for i in range(t+1) for j in range(t+1,n)) for t in range(n-1)]
    K=max(abs(u) for u in U);k=int(np.argmax(np.abs(U)));p=2*np.exp(-6*K**2/(n**3+n**2))
    late=s.loc[2019:]; sl=stats.theilslopes(late.values,late.index)[0]*10 if len(late)>2 else np.nan
    s21=s.loc[:2021]; t21=stats.theilslopes(s21.values,s21.index)[0]*10
    print(f'{tod} {sens} {y0}: slope {stats.theilslopes(x,s.index)[0]*10:+.3f} HR p={pt.p:.3f} | Pettitt year={s.index[k+1]} p={min(p,1):.2f} | 2019+ slope {sl:+.2f} | to2021 {t21:+.3f}')
