# 국면 정의 점검: 직전 20일 실현 변동성(예측 시점에 알 수 있음) 5분위별 포함률. 사용: python -I rev_regime_def_check.py out.csv (rows 폴더에서 실행)
# 비교: 사후 정의(같은 기간 실현 변동성)는 국면이 없는 L1에서 오라클도 Q1-Q5 21.7%p 차이 -> 선택 편향
import pandas as pd, numpy as np, glob, sys
from scipy import stats
def prep(d):
    d=d.sort_values(['scenario','unit','episode','day']).copy()
    d['pv']=d.groupby(['scenario','unit','episode'])['y'].transform(lambda s: s.shift(1).rolling(20).std())
    d=d[d.day>20].dropna(subset=['pv'])
    d['q']=d.groupby('scenario')['pv'].transform(lambda s: pd.qcut(s,5,labels=False)+1)
    return d
def summ(d,v):
    c=((d.y>=d[v+'_lo'])&(d.y<=d[v+'_hi'])).astype(float); d=d.assign(c=c)
    t=d.groupby(['scenario','q'])['c'].mean().unstack()*100
    return t
out=[]
o=prep(pd.read_parquet('oracle__L0_-__synth.parquet'))
t=summ(o,'raw'); print('ORACLE ex-ante gap\n',(t[1]-t[5]).round(1).to_string())
for f in sorted(glob.glob('*.parquet')):
    if f.startswith('oracle'): continue
    d=pd.read_parquet(f); name=f[:-8]
    d['scenario']=d['scenario'].fillna('real') if 'real' not in f else 'real'
    d=prep(d)
    for v in ['raw','cqrr_aci']:
        t=summ(d,v)
        for sc in t.index:
            r={'cond':name,'scen':sc,'v':v,'q1':t.loc[sc,1],'q5':t.loc[sc,5],'gap':t.loc[sc,1]-t.loc[sc,5]}
            if sc=='real':
                dd=d.assign(c=((d.y>=d[v+'_lo'])&(d.y<=d[v+'_hi'])).astype(float),ym=pd.to_datetime(d.date).dt.to_period('M'))
                um=dd.groupby(['unit','ym','q'])['c'].mean().reset_index()
                r['p']=stats.ttest_ind(um[um.q==1].c,um[um.q==5].c,equal_var=False).pvalue
            out.append(r)
R=pd.DataFrame(out); R.to_csv(sys.argv[1],index=False,encoding='utf-8-sig')
