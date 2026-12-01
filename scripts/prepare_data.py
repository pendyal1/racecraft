"""Create a compact, auditable snapshot from real OpenF1 responses. No invented rows."""
import hashlib
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.cases import CASES
ROOT=Path(__file__).resolve().parents[1]/'data'
def dt(s): return datetime.fromisoformat(s)
def main():
    manifest={'schema':1,'source':'OpenF1','source_url':'https://openf1.org/docs/','license':'CC BY-NC-SA 4.0','retrieved':'2026-12-01','files':{}}
    for name,c in CASES.items():
        all_laps=[]
        for d in c['focus']:
            p=ROOT/'raw'/f'{name}_laps_{d}.json'
            rows=json.loads(p.read_text()); all_laps+=rows
        start=min(dt(r['date_start']) for r in all_laps)
        end=max(dt(r['date_start'])+timedelta(seconds=r['lap_duration'] or 0) for r in all_laps)
        for p in sorted((ROOT/'raw').glob(f'{name}_*.json')):
            rows=json.loads(p.read_text()); ep=p.stem[len(name)+1:]; lo,hi=c['window']
            if ep=='stints':
                rows=[r for r in rows if r['driver_number'] in c['focus'] and r['lap_start']<=hi and (r['lap_end'] or hi)>=lo]
            elif ep=='pit':
                rows=[r for r in rows if r['driver_number'] in c['focus'] and lo<=r['lap_number']<=hi]
            elif ep=='weather':
                rows=[r for r in rows if start-timedelta(seconds=90)<=dt(r['date'])<=end]
            elif ep=='race_control':
                rows=[r for r in rows if start-timedelta(seconds=1)<=dt(r['date'])<=end and lo<=(r['lap_number'] or lo)<=hi]
            p.write_text(json.dumps(rows,indent=2)+'\n')
            endpoint=ep if not ep.startswith('laps_') else 'laps'
            url=f'https://api.openf1.org/v1/{endpoint}?session_key={c["session_key"]}'
            if ep.startswith('laps_'):url+=f'&driver_number={ep.split("_")[1]}&lap_number>={lo}&lap_number<={hi}'
            manifest['files'][p.name]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'rows':len(rows),'source_url':url,'local_filter':{'drivers':c['focus'],'lap_window':[lo,hi],'time_start':start.isoformat(),'time_end':end.isoformat()}}
    (ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(f'Prepared {len(manifest["files"])} files, {sum(x["rows"] for x in manifest["files"].values())} records')
if __name__=='__main__':main()
