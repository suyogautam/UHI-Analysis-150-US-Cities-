from core import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from statsmodels.stats.multitest import multipletests
import warnings;warnings.filterwarnings('ignore')
O=os.path.join(ROOT,'figures')+os.sep
plt.rcParams.update({'font.size':12,'axes.spines.top':False,'axes.spines.right':False})
REGO=['Northeast','Southeast','Midwest','Southwest','West']
C={'Northeast':'#D55E00','Southeast':'#E69F00','Midwest':'#0072B2','Southwest':'#CC79A7','West':'#009E73'}
MK={'Northeast':'s','Southeast':'^','Midwest':'o','Southwest':'D','West':'v'}
d=pd.read_csv('tab1_city_d.csv');n=pd.read_csv('tab1_city_n.csv')
# Fig1
fig,ax=plt.subplots(figsize=(7.2,4.6),dpi=300)
for i,r in enumerate(REGO):
    for k,(t,al,off) in enumerate([(d,1,-0.18),(n,0.45,0.18)]):
        x=t[t.Region==r].slope;m,se=x.mean(),x.sem();y=i+off
        ax.barh(y,m,0.36,color=C[r],alpha=al);ax.errorbar(m,y,xerr=se,color='#333',capsize=3,lw=1)
        ax.text(m+se+0.012 if m>=0 else m-se-0.012,y,f'{m:+.2f}',va='center',ha='left' if m>=0 else 'right',fontsize=10)
ax.set_yticks(range(5));ax.set_yticklabels(REGO);ax.invert_yaxis();ax.axvline(0,color='#555',lw=1)
ax.set_xlim(-0.15,0.6);ax.grid(alpha=.3);ax.set_xlabel('Mean city-level Theil–Sen slope of SUHI (°C per decade)')
from matplotlib.patches import Patch
ax.legend([Patch(color='#555'),Patch(color='#555',alpha=.45)],['Daytime SUHI','Nighttime SUHI'],frameon=False,loc='upper right')
fig.tight_layout();fig.savefig(O+'Fig1_regional_trends_decade.png');plt.close()
# phases
fig,axs=plt.subplots(1,2,figsize=(11,4.6),dpi=300)
labs=['2000–06','2007–12','2013–18','2019–24']
for ax,tod,tt in zip(axs,'dn',['(a) Daytime SUHI','(b) Nighttime SUHI']):
    A=pd.read_csv(f'orig_cityyear_{tod}.csv');A['ph']=pd.cut(A.Year,[1999,2006,2012,2018,2024],labels=[0,1,2,3]).astype(int)
    P=A.groupby(['CityKey','ph']).SUHI.mean().reset_index().merge(meta[['CityKey','Region']]).groupby(['Region','ph']).SUHI.mean().unstack()
    ax.axvspan(2.5,3.4,color='#e8c8c8',alpha=.4)
    for r in REGO:
        ax.plot(range(4),P.loc[r],marker=MK[r],color=C[r],lw=2.2,ms=8,label=r);ax.text(3.12,P.loc[r,3],f'{P.loc[r,3]:.2f}',color=C[r],va='center',fontsize=10)
    ax.set_xticks(range(4));ax.set_xticklabels(labs);ax.set_xlim(-0.3,3.4);ax.set_title(tt);ax.set_ylabel('Mean SUHI per phase (°C)');ax.grid(alpha=.3)
h,l=axs[0].get_legend_handles_labels();fig.legend(h,l,loc='lower center',ncol=5,frameon=False)
fig.tight_layout(rect=(0,0.08,1,1));fig.savefig(O+'Fig_phase_trajectories.png');plt.close()
# delta3
A=pd.read_csv('orig_cityyear_d.csv')
d3=(A[A.Year>=2019].groupby('CityKey').SUHI.mean()-A[(A.Year>=2013)&(A.Year<=2018)].groupby('CityKey').SUHI.mean()).rename('d3').reset_index().merge(meta[['CityKey','Region']])
D=pd.read_csv('tab2_day.csv').set_index('Region');Nn=pd.read_csv('tab2_night.csv').set_index('Region')
q=multipletests(np.r_[D.loc[REG,'p'],Nn.loc[REG,'p']],method='fdr_bh')[1][:5];Q=dict(zip(REG,q))
fig,axs=plt.subplots(1,2,figsize=(12,4.6),dpi=300,gridspec_kw={'width_ratios':[1,1.15]})
ax=axs[0];b=np.arange(-1.6,1.6,0.1);neg=d3.d3[d3.d3<0];pos=d3.d3[d3.d3>=0]
ax.hist(neg,b,color='#888',label=f'Δ₃ < 0 (n = {len(neg)})',rwidth=.9);ax.hist(pos,b,color='#d0d0d0',label=f'Δ₃ ≥ 0 (n = {len(pos)})',rwidth=.9)
ax.axvline(d3.d3.mean(),color='#D55E00',lw=3,label=f'Mean = {d3.d3.mean():.2f} °C');ax.axvline(0,color='k',ls='--',lw=.8)
ax.set_xlabel('Δ₃ of daytime SUHI (°C): 2019–2024 minus 2013–2018');ax.set_ylabel('Number of cities');ax.set_title('(a) All 150 cities');ax.legend(frameon=False,loc='upper left');ax.grid(alpha=.3)
ax=axs[1];rng=np.random.default_rng(1)
for i,r in enumerate(REGO):
    x=d3[d3.Region==r].d3;ax.scatter(x,i+rng.uniform(-.12,.12,len(x)),marker=MK[r],color=C[r],alpha=.6,s=28,lw=0)
    ax.plot([D.loc[r,'lo'],D.loc[r,'hi']],[i,i],color='#222',lw=2.5);ax.plot([x.mean()]*2,[i-.2,i+.2],color='#222',lw=2.5)
    ax.text(1.02,i,f"p = {D.loc[r,'p']:.3f} (q = {Q[r]:.3f})",transform=ax.get_yaxis_transform(),va='center',fontsize=10)
ax.set_yticks(range(5));ax.set_yticklabels(REGO);ax.invert_yaxis();ax.axvline(0,color='k',ls='--',lw=.8);ax.grid(alpha=.3)
ax.set_xlabel('Δ₃ of daytime SUHI (°C)');ax.set_title('(b) By region: mean, 95% bootstrap CI, Wilcoxon p (BH q)')
fig.tight_layout();fig.savefig(O+'Fig_delta3_distribution.png',bbox_inches='tight');plt.close()
# DAI & hydro
T=d[['CityKey','mean']].rename(columns={'mean':'mD'}).merge(n[['CityKey','mean']].rename(columns={'mean':'mN'}));T['DAI']=T.mD-T.mN
P=pd.read_csv(os.path.join(ROOT,'data','prism','PRISM_mean_annual_precip_150_cities.csv'))[['CityKey','mean_annual_ppt_mm_2000_2024']].rename(columns={'mean_annual_ppt_mm_2000_2024':'P'})
P['CityKey']=P.CityKey.replace({'Idaho Boise City':'Idaho Boise','Indiana Indianapolis city (balance)':'Indiana Indianapolis','Tennessee Nashville-Davidson metropolitan government (balance)':'Tennessee Nashville'})
T=T.merge(P).merge(meta[['CityKey','Hydroclimate']]);print(len(T))
HO=['Hot Desert','Semi-Arid','Mediterranean','Humid Subtropical','Humid Continental','Marine West Coast','Continental','Semi-Arid Steppe','Tropical Humid']
HM=dict(zip(HO,['X','^','D','s','o','P','v','*','h']));HC=dict(zip(HO,plt.cm.tab10.colors))
fig,ax=plt.subplots(figsize=(10,7),dpi=300)
for h in HO:
    x=T[T.Hydroclimate==h];ax.scatter(x.P,x.DAI,marker=HM[h],color=HC[h],edgecolor='k',lw=.4,s=60,label=f'{h.replace("-"," ")} (n = {len(x)})')
s=stats.linregress(T.P,T.DAI);xx=np.linspace(T.P.min(),T.P.max(),10);ax.plot(xx,s.intercept+s.slope*xx,'k',lw=2);ax.axhline(0,color='grey',lw=1)
ax.text(0.02,0.97,f'n = {len(T)}\nPearson r = {s.rvalue:.2f}\nSpearman ρ = {stats.spearmanr(T.P,T.DAI).statistic:.2f}\nSlope = {s.slope*100:.2f} °C per 100 mm\nR² = {s.rvalue**2:.2f}',transform=ax.transAxes,va='top',bbox=dict(fc='w',ec='#bbb'))
ax.set_xlabel('Mean annual precipitation, PRISM 2000 to 2024 (mm)');ax.set_ylabel('DAI (mean daytime SUHI minus mean nighttime SUHI, °C)');ax.grid(alpha=.2)
ax.legend(title='Study hydroclimate class',loc='center left',bbox_to_anchor=(1.01,.5))
fig.savefig(O+'DAI_vs_PRISM.png',bbox_inches='tight');plt.close()
G=T.groupby('Hydroclimate')[['mD','mN']].mean().reindex(HO);cnt=T.Hydroclimate.value_counts()
fig,ax=plt.subplots(figsize=(12,4.6),dpi=300);x=np.arange(len(HO))
ax.bar(x-.18,G.mD,.36,color='#EE9240',label='Daytime');ax.bar(x+.18,G.mN,.36,color='#36BFA6',label='Nighttime');ax.axhline(0,color='grey',lw=1)
ax.set_xticks(x);ax.set_xticklabels([h.replace('-',' ').replace(' ','\n')+f'\n(n = {cnt[h]})' for h in HO]);ax.set_ylabel('Mean SUHI (°C)');ax.legend();ax.grid(axis='y',alpha=.2)
fig.tight_layout();fig.savefig(O+'Fig3_day_vs_night_UHI_by_hydroclimate.png');plt.close()
print(G.round(2))
