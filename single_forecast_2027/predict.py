from pathlib import Path
import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing
P=Path(__file__).resolve().parent
D=pd.read_csv(P.parent/'forecast_2027_revised/monthly_markets.csv',parse_dates=['date']).set_index('date').asfreq('MS')
D['other']=D.total-D[['china','korea','taiwan']].sum(axis=1)
groups=['china','korea','taiwan','other']
def ets(s,h):
    f=ExponentialSmoothing(s.astype(float)/1e6,trend='add',damped_trend=True,seasonal='mul',seasonal_periods=12,initialization_method='estimated').fit()
    if not f.mle_retvals.success: raise RuntimeError(str(f.mle_retvals.message))
    return f.forecast(h).to_numpy()*1e6
rows=[]
for year in [2025,2026]:
    tr=D.loc[:f'{year-1}-12']; te=D.loc[f'{year}-01':f'{year}-10']; h=len(te)
    for name,p in [('Seasonal naive',tr.total.iloc[-12:].values[:h]),('Direct ETS',ets(tr.total,h)),('Bottom-up ETS',sum(ets(tr[m],h) for m in groups))]:
        rows.append([year,name,np.mean(abs(p/te.total.values-1))*100])
V=pd.DataFrame(rows,columns=['year','model','MAPE']); V.to_csv(P/'validation.csv',index=False)
idx=pd.date_range('2026-11-01','2027-12-01',freq='MS')
f=pd.DataFrame({m:ets(D[m],len(idx)) for m in groups},index=idx); f['total']=f.sum(axis=1); f.to_csv(P/'monthly_forecast.csv',index_label='date')
r=pd.read_csv(P.parent/'market_outlook_2027/market_inputs.csv').set_index('market'); d=r.drop('Total').copy(); d.loc['Other']=r.loc['Total']-d.sum()
d['ltm_arrivals']=d.ytd_oct_2026+d.nov_2025+d.dec_2025
d['matched_arrivals']=d.ltm_arrivals+d.oct_2025-d.oct_2026
d['spend_per_arrival']=d.filter(regex='^spend_').sum(axis=1)*1e8/d.matched_arrivals
annual=f.loc['2027'].sum(); direct={'China':'china','Korea':'korea','Taiwan':'taiwan'}
remaining=d.index.difference(direct.keys()); d['forecast_arrivals']=0.0
for market,group in direct.items(): d.loc[market,'forecast_arrivals']=annual[group]
d.loc[remaining,'forecast_arrivals']=annual['other']*d.loc[remaining,'ltm_arrivals']/d.loc[remaining,'ltm_arrivals'].sum()
d['forecast_spend_oku']=d.forecast_arrivals*d.spend_per_arrival/1e8
d['yoy_2026']=d.ytd_oct_2026/(d.annual_2025-d.nov_2025-d.dec_2025)-1
out=d[['ltm_arrivals','spend_per_arrival','forecast_arrivals','forecast_spend_oku','yoy_2026']].sort_values('forecast_spend_oku',ascending=False)
out.to_csv(P/'market_forecast.csv')
print(V); print(out); print(out[['forecast_arrivals','forecast_spend_oku']].sum())
