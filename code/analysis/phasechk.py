from core import *
import warnings;warnings.filterwarnings('ignore')
D=pd.read_csv('orig_cityyear_d.csv');N=pd.read_csv('orig_cityyear_n.csv')
def ph(A,v='SUHI',cuts=(2013,2018,2019,2024)):
    a=A[(A.Year>=cuts[0])&(A.Year<=cuts[1])].groupby('CityKey')[v].mean();b=A[(A.Year>=cuts[2])&(A.Year<=cuts[3])].groupby('CityKey')[v].mean();return (b-a).dropna()
d3=ph(D);n3=ph(N);print('corr d3 day-night %.2f'%d3.corr(n3))
print('neg',(d3<0).sum(),'wil %.4f'%stats.wilcoxon(d3).pvalue,'sign %.1e'%stats.binomtest(int((d3<0).sum()),150).pvalue)
t18=city_trends(D[D.Year<=2018]);tf=city_trends(D);m=t18.merge(tf,on='CityKey')
print('2000-2018 slope %.2f, full %.2f, smaller incl %d'%(t18.slope.mean(),tf.slope.mean(),(m.slope_y<m.slope_x).sum()))
for c in [(2012,2017,2018,2024),(2014,2018,2019,2023),(2015,2019,2020,2024)]:
    x=ph(D,cuts=c);print(c,'%.2f p=%.3f'%(x.mean(),stats.wilcoxon(x).pvalue))
md=D[(D.Year>=2019)].groupby('CityKey').SUHI.median()-D[(D.Year>=2013)&(D.Year<=2018)].groupby('CityKey').SUHI.median();print('median %.2f p=%.3f'%(md.mean(),stats.wilcoxon(md).pvalue))
lo=[ph(D[D.Year!=y]).mean() for y in range(2013,2025)];print('LOYO %.2f..%.2f'%(min(lo),max(lo)))
mm=meta.set_index('CityKey').Region;lr=[d3[mm.reindex(d3.index)!=r].mean() for r in REG];print('LORO %.2f..%.2f'%(min(lr),max(lr)))
u=ph(D,'U');r=ph(D,'R');print('U %.2f p=%.1e R %.2f p=%.1e'%(u.mean(),stats.wilcoxon(u).pvalue,r.mean(),stats.wilcoxon(r).pvalue))
print(pd.DataFrame({'U':u,'R':r}).join(mm).groupby('Region').mean().round(2))
# endpoint drops
s=[];import itertools
for a,b in [(2000,2024),(2001,2024),(2002,2024),(2000,2023),(2000,2022),(2001,2023)]:
    t=city_trends(D[(D.Year>=a)&(D.Year<=b)]);g=t.groupby('Region').slope.mean();s.append((a,b,round(t.slope.mean(),2),g.idxmax(),g.idxmin()))
print(s)
# block bootstrap years (2-yr circular within phase), CI for d3
rng=np.random.default_rng(0);P=D.pivot(index='Year',columns='CityKey',values='SUHI')
def bb(years):
    ys=list(years);n=len(ys);out=[]
    while len(out)<n:
        i=rng.integers(n);out+= [ys[(i+k)%n] for k in range(2)]
    return out[:n]
bs=[(P.loc[bb(range(2019,2025))].mean()-P.loc[bb(range(2013,2019))].mean()).mean() for _ in range(5000)]
print('year block bootstrap 95%%: %.2f %.2f'%tuple(np.percentile(bs,[2.5,97.5])))
# spatial block (state) bootstrap
st=pd.Series(d3.index.str.split(' ').str[0],index=d3.index) # approximate state
