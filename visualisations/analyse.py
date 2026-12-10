"""Summarise available observations. Coverage shows exactly what is missing."""
from pathlib import Path
import sys
import pandas as pd
import matplotlib.pyplot as plt
root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'benchmarks'))
from run import cases

def main():
    files = sorted((root/'results/raw').glob('*.csv'))
    if not files:
        raise SystemExit('No observations yet. Run benchmarks/session.py first.')
    data = pd.concat([pd.read_csv(f,dtype={'size':str}) for f in files],ignore_index=True)
    out = root/'results/comparison'
    out.mkdir(parents=True,exist_ok=True)
    keys = ['db','model','size','principal','state','test']
    expected=[]
    for db in ['pg','mongo']:
        for model in ['baseline','hybrid']:
            for size in ['pilot','1000','10000','50000']:
                for user in ['admin','S00001','L001','L002']:
                    for state in ['original','reassigned']:
                        for test,_,_ in cases(size,state,user):
                            expected.append([db,model,size,user,state,test,1 if size=='pilot' else 30])
    observed=data.groupby(keys).size().rename('observed').reset_index()
    coverage=pd.DataFrame(expected,columns=keys+['planned']).merge(observed,on=keys,how='outer')
    coverage.fillna(0).to_csv(out/'coverage.csv',index=False)
    if data.duplicated(keys+['run']).any():
        raise SystemExit('Overlapping runs. Select one documented experiment batch and preserve the other raw files separately.')
    data[data['size']=='pilot'].to_csv(out/'pilot-validation.csv',index=False)
    data[~data.outcome.isin(['match','mismatch'])].to_csv(out/'errors.csv',index=False)
    perf=data[(data['size']!='pilot') & data.outcome.isin(['match','mismatch'])].copy()
    if perf.empty: return
    perf['latency_ms']=pd.to_numeric(perf.latency_ms)
    summary=perf.groupby(keys).agg(n=('latency_ms','size'),mean_ms=('latency_ms','mean'),median_ms=('latency_ms','median'),mean_returned=('count','mean'),policy_mismatches=('outcome',lambda x:(x=='mismatch').sum())).reset_index()
    summary.to_csv(out/'latency.csv',index=False)
    matched=summary[(summary.test=='P01') & (summary.n==30) & (summary.policy_mismatches==0)]
    paired=matched.pivot(index=['db','size','principal'],columns='model',values='mean_ms').reindex(columns=['baseline','hybrid']).dropna()
    paired['overhead_percent']=100*(paired.hybrid-paired.baseline)/paired.baseline
    paired.to_csv(out/'matched-overhead.csv')
    for (user,test),group in summary.groupby(['principal','test']):
        fig,ax=plt.subplots()
        for (db,model),points in group.groupby(['db','model']):
            points=points.assign(n_students=points['size'].astype(int)).sort_values('n_students')
            ax.plot(points.n_students,points.median_ms,'o-',label=f'{db} {model}')
        ax.set(xlabel='Students (four grades per student)',ylabel='Median latency (ms)',title=f'{user} · '+('Authorised lookup' if test=='P01' else 'List visible grades'))
        ax.legend()
        fig.tight_layout()
        fig.savefig(out/f'{user}-{test}.png',dpi=180)
        plt.close(fig)
if __name__=='__main__': main()
