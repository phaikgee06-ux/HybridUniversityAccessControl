"""One authenticated principal per run. Does not change DB contents or privileges."""
import argparse, csv, os, time, uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def rows(path):
    with path.open(newline='') as f: return list(csv.DictReader(f))
def cases(size,state,user):
    if size=='pilot':
        return [(r['id'],r['request'],{int(i) for i in r['expected_ids'].split('|') if i})
                for r in rows(ROOT/'benchmarks/pilot-cases.csv') if r['state']==state and r['principal']==user]
    if state!='original' or user not in ('L001','S00001'): return []
    folder = ROOT/'datasets'/size
    assigned = {r['course_id'] for r in rows(folder/'teaching_assignments.csv') if r['lecturer_id']==user}
    records = rows(folder/'academic_records.csv')
    ids = {int(r['record_id']) for r in records if r['student_id']==user or r['course_id'] in assigned}
    return [('P01','lookup 1',{1}),('P02','list',ids)]
def adapter(db,obj):
    if db=='pg':
        import psycopg
        from psycopg import sql
        conn=psycopg.connect(os.environ['PG_DSN'],autocommit=True)
        base=sql.SQL('SELECT record_id FROM {}').format(sql.Identifier(*obj.split('.')))
        def fetch(key):
            with conn.cursor() as cur:
                cur.execute(base if key is None else base+sql.SQL(' WHERE record_id = %s'),() if key is None else (key,))
                return [r[0] for r in cur.fetchall()]
    else:
        from pymongo import MongoClient
        conn=MongoClient(os.environ['MONGO_URI'],serverSelectionTimeoutMS=5000)
        col=conn[os.environ['MONGO_DB']][obj]
        def fetch(key):
            return [r['record_id'] for r in col.find({} if key is None else {'record_id':key},{'_id':0,'record_id':1})]
    return fetch,conn.close
def main():
    p=argparse.ArgumentParser()
    for k,choices in [('db',['pg','mongo']),('model',['baseline','hybrid']),('size',['pilot','1000','10000','50000']),('user',['admin','S00001','L001','L002']),('state',['original','reassigned'])]:
        p.add_argument('--'+k,choices=choices,required=k!='state',default='original' if k=='state' else None)
    p.add_argument('--object',required=True)
    a=p.parse_args()
    tests=cases(a.size,a.state,a.user)
    if not tests: p.error('No cases for this combination. See RUNBOOK.md.')
    fetch,close=adapter(a.db,a.object)
    out=ROOT/'results/raw'/(uuid.uuid4().hex+'.csv')
    out.parent.mkdir(parents=True,exist_ok=True)
    pilot=a.size=='pilot'
    try:
        with out.open('x',newline='') as f:
            w=csv.writer(f)
            w.writerow('db,model,size,principal,state,test,run,latency_ms,count,unexpected,missing,duplicates,outcome,returned_pilot_ids'.split(','))
            for test,req,expected in tests:
                key=None if req=='list' else int(req.split()[1])
                for i in range(1 if pilot else -5,2 if pilot else 30):
                    try:
                        t=time.perf_counter_ns()
                        got=fetch(key)
                        ms=(time.perf_counter_ns()-t)/1e6
                        s=set(got)
                        extra,miss,dup=len(s-expected),len(expected-s),len(got)-len(s)
                        result=[ms,len(got),extra,miss,dup,'mismatch' if extra or miss or dup else 'match','|'.join(map(str,sorted(s))) if pilot else '']
                    except Exception as e:
                        w.writerow([a.db,a.model,a.size,a.user,a.state,test,i,'','','','','','error_'+type(e).__name__,''])
                        raise
                    if i>=0: w.writerow([a.db,a.model,a.size,a.user,a.state,test,i if pilot else i+1]+result)
    finally:
        close()
        print(out)
if __name__=='__main__': main()
