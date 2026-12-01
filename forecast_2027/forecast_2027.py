# 過去の分析：初回の2027年予測（最新版は single_forecast_2027/predict.py）
# 01. ライブラリ・入力データ
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
from statsmodels.tsa.statespace.sarimax import SARIMAX
from statsmodels.tsa.holtwinters import ExponentialSmoothing
warnings.filterwarnings('ignore')
ROOT=Path(__file__).resolve().parent
D=pd.read_csv(ROOT/'monthly_total_china.csv',parse_dates=['date']).set_index('date').asfreq('MS')
y=D.total.astype(float)


# 02. 比較する予測手法の定義
def predict(s,h,method):
    s=s.astype(float)
    if method=='Seasonal naive': return np.resize(s.iloc[-12:].values,h)
    if method=='Recent YoY':
        growth=np.median((s/s.shift(12)).dropna().iloc[-6:])
        return np.array([s.iloc[-12+i%12]*growth**(i//12+1) for i in range(h)])
    if method=='SARIMA':
        fit=SARIMAX(np.log(s),order=(1,0,0),seasonal_order=(0,1,0,12),trend='c',enforce_stationarity=False,enforce_invertibility=False).fit(disp=False,maxiter=200)
        if not fit.mle_retvals.get('converged',False): raise ValueError('SARIMA did not converge')
        return np.exp(fit.forecast(h).values)
    if method=='ETS':
        return ExponentialSmoothing(s,trend='add',damped_trend=True,seasonal='mul',seasonal_periods=12,initialization_method='estimated').fit().forecast(h).values
    if method=='Prophet':
        from prophet import Prophet
        model=Prophet(yearly_seasonality=True,weekly_seasonality=False,daily_seasonality=False).fit(s.rename('y').rename_axis('ds').reset_index())
        return model.predict(model.make_future_dataframe(periods=h,freq='MS')).yhat.tail(h).values
    raise ValueError(method)


# 03. 過去実績を使ったモデル比較
methods=['Seasonal naive','Recent YoY','SARIMA','ETS','Prophet']
rows=[]
for cutoff in ['2024-12-01','2025-12-01']:
    train=y.loc[:cutoff]; actual=y.loc[train.index[-1]+pd.offsets.MonthBegin():]
    actual=actual.iloc[:12]
    for method in methods:
        try:
            p=predict(train,len(actual),method)
            rows.append([cutoff,method,len(actual),np.mean(abs(p/actual.values-1))*100,np.mean(abs(p-actual.values)),'ok'])
        except Exception as e: rows.append([cutoff,method,len(actual),np.nan,np.nan,str(e)])
    c=D.china.loc[:cutoff]; other=train-c
    p=predict(c,len(actual),'Recent YoY')+predict(other,len(actual),'Recent YoY')
    rows.append([cutoff,'Split recent YoY',len(actual),np.mean(abs(p/actual.values-1))*100,np.mean(abs(p-actual.values)),'ok'])

# 04. 予測精度を集計・保存
validation=pd.DataFrame(rows,columns=['train_end','model','months','MAPE','MAE','status'])
validation.to_csv(ROOT/'validation.csv',index=False)
print(validation.to_string(index=False))

# 05. 2027年までの予測とシナリオの出力
idx=pd.date_range(y.index[-1]+pd.offsets.MonthBegin(), '2027-12-01',freq='MS')
forecasts=pd.DataFrame(index=idx)
for m in methods:
    try: forecasts[m]=predict(y,len(idx),m)
    except Exception: pass
forecasts['Split recent YoY']=predict(D.china,len(idx),'Recent YoY')+predict(y-D.china,len(idx),'Recent YoY')
forecasts['China flat scenario']=predict(D.china,len(idx),'Seasonal naive')+predict(y-D.china,len(idx),'Recent YoY')
forecasts.index.name='date'; forecasts.round().to_csv(ROOT/'forecast.csv')
print(forecasts.round().to_string());print('2027 totals',forecasts.loc['2027'].sum().round().to_dict());print('2026 totals', (y.loc['2026'].sum()+forecasts.loc['2026'].sum()).round().to_dict())
