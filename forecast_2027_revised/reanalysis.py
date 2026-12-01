# 過去の分析：国別予測モデルの比較（最新版は single_forecast_2027/predict.py）
# 01. ライブラリ・入力データ
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.statespace.sarimax import SARIMAX
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
P=Path(__file__).resolve().parent
D=pd.read_csv(P/'monthly_markets.csv',parse_dates=['date']).set_index('date').asfreq('MS')
assert not D.isna().any().any()
assert (D[['china','korea','taiwan']].sum(axis=1)<D.total).all()
D['other']=D.total-D[['china','korea','taiwan']].sum(axis=1)

# 02. 予測モデルと特徴量の定義
METHODS=['Seasonal naive','ETS','SARIMA','Ridge']
def features(idx,origin):
    t=(idx.year-origin.year)*12+idx.month-origin.month
    return np.c_[t,np.sin(2*np.pi*idx.month/12),np.cos(2*np.pi*idx.month/12),np.sin(4*np.pi*idx.month/12),np.cos(4*np.pi*idx.month/12)]
def forecast(s,h,m):
    future=pd.date_range(s.index[-1]+pd.offsets.MonthBegin(),periods=h,freq='MS')
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        if m=='Seasonal naive': p=np.resize(s.iloc[-12:].to_numpy(),h)
        elif m=='ETS': p=ExponentialSmoothing(s,trend='add',damped_trend=True,seasonal='mul',seasonal_periods=12,initialization_method='estimated').fit().forecast(h)
        elif m=='SARIMA':
            fit=SARIMAX(np.log(s),order=(1,0,0),seasonal_order=(0,1,0,12),trend='c',enforce_stationarity=False,enforce_invertibility=False).fit(disp=False,maxiter=250)
            if not fit.mle_retvals.get('converged',False): raise RuntimeError('nonconvergent')
            p=np.exp(fit.forecast(h))
        elif m=='Ridge':
            model=make_pipeline(StandardScaler(),Ridge(alpha=1.0)).fit(features(s.index,s.index[0]),np.log(s))
            p=np.exp(model.predict(features(future,s.index[0])))
        else: raise ValueError(m)
    return np.maximum(np.asarray(p),0)

# 03. 市場別の時系列検証と将来予測
rows=[]; fs=[]
for market in D.columns:
    s=D[market].astype(float)
    for cutoff in ['2024-12-01','2025-12-01']:
        tr=s.loc[:cutoff]; te=s.loc[tr.index[-1]+pd.offsets.MonthBegin():].iloc[:12]
        for method in METHODS:
            try:
                pred=forecast(tr,len(te),method);err=pred-te.values
                rows.append([market,cutoff,method,len(te),np.mean(np.abs(err/te.values))*100,np.mean(np.abs(err)),'ok'])
            except Exception as e: rows.append([market,cutoff,method,len(te),np.nan,np.nan,str(e)])
    idx=pd.date_range(s.index[-1]+pd.offsets.MonthBegin(),'2027-12-01',freq='MS')
    for method in METHODS:
        try:
            p=forecast(s,len(idx),method)
            fs.extend([[market,dt.date(),method,int(round(v))] for dt,v in zip(idx,p)])
        except Exception as e: print(market,method,e)

# 04. 検証結果と月別予測を保存
V=pd.DataFrame(rows,columns=['market','train_end','method','months','MAPE','MAE','status']);V.to_csv(P/'validation.csv',index=False)
F=pd.DataFrame(fs,columns=['market','date','method','arrivals']);F.to_csv(P/'forecast.csv',index=False)
print(V.pivot(index=['market','method'],columns='train_end',values='MAPE').round(2))
print(F[F.date.astype(str).str.startswith('2027')].groupby(['market','method']).arrivals.sum().unstack().round())

# 05. 市場別成長率によるシナリオ試算
B=F[(F.method=='Seasonal naive') & (F.market!='total')].pivot(index='date',columns='market',values='arrivals')
r=(D.loc['2026'].sum()/D.loc['2025-01':'2025-10'].sum()-1).drop('total')
S=[]
for scenario,factor in [('baseline',0),('half recent YoY',.5),('full recent YoY',1)]:
    for dt,row in B.iterrows():
        if dt.year!=2027: continue
        p=row*(1+r*factor)
        for m,v in p.items(): S.append([scenario,dt,m,round(v)])
        S.append([scenario,dt,'total',round(p.sum())])

# 06. シナリオ結果を保存
S=pd.DataFrame(S,columns=['scenario','date','market','arrivals']);S.to_csv(P/'scenarios.csv',index=False)
print(S.groupby(['scenario','market']).arrivals.sum().unstack())
