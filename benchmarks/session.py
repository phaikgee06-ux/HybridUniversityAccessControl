"""Interactive launcher for run.py. Connection strings stay out of command history."""
import os, sys, subprocess
from getpass import getpass
from pathlib import Path
db=input('Database (pg/mongo): ').strip()
if db not in ('pg','mongo'): raise SystemExit('Use pg or mongo.')
model=input('Model (baseline/hybrid): ').strip()
size=input('Loaded dataset (pilot/1000/10000/50000): ').strip()
state=(input('Assignment state (original/reassigned): ').strip() if size=='pilot' else 'original')
user=input('Authenticated test identity (admin/S00001/L001/L002): ').strip()
obj=input('SQL table (schema.table) or MongoDB collection/view: ').strip()
env=os.environ.copy()
if db=='mongo': env['MONGO_DB']=input('MongoDB database name: ').strip()
env['PG_DSN' if db=='pg' else 'MONGO_URI']=getpass('Paste connection string for this identity (hidden): ')
subprocess.run([sys.executable,str(Path(__file__).with_name('run.py')),'--db',db,'--model',model,'--size',size,'--state',state,'--user',user,'--object',obj],env=env,check=True)
