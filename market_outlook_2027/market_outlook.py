# 過去の分析：3ケースの試算（最新版は single_forecast_2027/predict.py）
# 01. ライブラリと入力データ
from pathlib import Path
import pandas as pd
import numpy as np
P=Path(__file__).resolve().parent
raw=pd.read_csv(P/'market_inputs.csv').set_index('market')
total=raw.loc['Total']; d=raw.drop('Total').copy(); d.loc['Other']=total-d.sum()
assert (d>=0).all().all()

# 02. 市場別成長率と直近12か月の消費強度
d['ytd_2025']=d.annual_2025-d.nov_2025-d.dec_2025
d['yoy']=d.ytd_oct_2026/d.ytd_2025-1
d['visits_ltm_oct']=d.ytd_oct_2026+d.nov_2025+d.dec_2025
d['visits_ltm_sep']=d.visits_ltm_oct+d.oct_2025-d.oct_2026
d['spend_ltm_oku']=d.filter(regex='^spend_20').sum(axis=1)
d['effective_yen_per_arrival']=d.spend_ltm_oku*1e8/d.visits_ltm_sep

# 03. 成長率別のシナリオ試算
for name,factor in [('flat',0),('half_yoy',.5),('full_yoy',1)]:
    d[f'visits_{name}']=d.visits_ltm_oct*(1+factor*d.yoy)
    d[f'spend_{name}_oku']=d[f'visits_{name}']*d.effective_yen_per_arrival/1e8

# 04. 市場別の試算結果を保存
out=d[['ytd_2025','ytd_oct_2026','yoy','visits_ltm_oct','visits_ltm_sep','spend_ltm_oku','effective_yen_per_arrival','visits_flat','visits_half_yoy','visits_full_yoy','spend_flat_oku','spend_half_yoy_oku','spend_full_yoy_oku']].copy()
out.to_csv(P/'market_forecasts.csv',float_format='%.6f')

# 05. 消費水準の感度分析
sc=[]
for name in ['flat','half_yoy','full_yoy']:
    for g in [-.05,0,.05]:
        sc.append([name,g,out[f'visits_{name}'].sum(),out[f'spend_{name}_oku'].sum()*(1+g)])
pd.DataFrame(sc,columns=['arrival_scenario','spend_intensity_change','arrivals','spending_oku']).to_csv(P/'scenario_matrix.csv',index=False,float_format='%.6f')

# 06. 四半期消費額の予測精度検証
s=pd.read_csv(P/'spending_quarterly.csv').set_index('quarter').spending_oku
v=[]
for yr in [2025,2026]:
    a=np.array([s[f'{yr}Q{i}'] for i in range(1,4)])
    p=np.array([s[f'{yr-1}Q{i}'] for i in range(1,4)])
    candidates={'Quarterly seasonal naive':p}
    if yr==2026:
        g=sum(s[f'2025Q{i}'] for i in range(1,5))/sum(s[f'2024Q{i}'] for i in range(1,5))
        candidates['Prior annual growth extrapolation']=p*g
    for model,b in candidates.items():
        v.append([yr,model,np.mean(abs(b-a)/a)*100,np.sum(abs(b-a))/np.sum(a)*100])

# 07. 検証結果を保存
pd.DataFrame(v,columns=['year','method','MAPE','WAPE']).to_csv(P/'spending_validation.csv',index=False,float_format='%.6f')
print(out[['yoy','visits_flat','visits_half_yoy','spend_flat_oku','spend_half_yoy_oku']].round(2).to_string())
print('direct spend benchmark 2026/2027',sum(s.iloc[-4:]))
