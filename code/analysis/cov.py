from core import *
import glob, os
def fk(k): return k.replace(' ','_')
rows=[]
for k in meta.CityKey:
    c=pd.read_csv(f'{D}/revision_rse/climate/{fk(k)}.csv'); c['Y']=c.date.str[:4].astype(int); c['Mo']=c.date.str[5:7].astype(int)
    c=c[(c.Y>=2003)&(c.Y<=2024)]
    ann=c.groupby('Y')[['ppt','def','aet','pet']].sum().mean()
    jja=c[c.Mo.isin([6,7,8])].groupby('Y')[['ppt','def','aet','pet','tmean']].agg({'ppt':'sum','def':'sum','aet':'sum','pet':'sum','tmean':'mean'}).mean()
    s=pd.read_csv(f'{D}/revision_rse/static/{fk(k)}.csv').iloc[0]
    e=pd.read_csv(f'{D}/revision_rse/era5/{fk(k)}.csv')
    rows.append(dict(CityKey=k,P_ann=ann.ppt,CWD_ann=ann['def'],AET_ann=ann.aet,P_jja=jja.ppt,CWD_jja=jja['def'],AET_jja=jja.aet,PET_jja=jja.pet,T_jja=jja.tmean,
        urb_area=s.UrbanArea_km2_NLCD2019,aoi_km2=s.aoi_km2,ref_pct_2019=100*s.ref_km2_2019/s.aoi_km2,urb_pct_2019=100*s.urb_km2_2019/s.aoi_km2,
        urb_pct_2001=100*s.urb_km2_2001/s.aoi_km2,crop_pct_2019=100*s.crop_km2_2019/s.aoi_km2,
        imperv_urb_01=s.imperv_urb_2001,imperv_urb_19=s.imperv_urb_2019,imperv_aoi_01=s.imperv_aoi_2001,imperv_aoi_19=s.imperv_aoi_2019,
        urb_elev=s.urb_elev_med,ref_elev_p10=s.ref_elev_elevation_p10,ref_elev_p90=s.ref_elev_elevation_p90))
C=pd.DataFrame(rows).merge(pd.read_csv(f'{D}/revision_rse/koppen.csv'),on='CityKey')
C['KG1']=C.Koppen.str[0]; C['KG2']=C.Koppen.str[:2]
C['d_imperv_aoi']=C.imperv_aoi_19-C.imperv_aoi_01; C['d_urb_pct']=C.urb_pct_2019-C.urb_pct_2001
C.to_csv('city_covariates.csv',index=False)
