"""Reproduce the snapshot into an isolated folder with bounded OpenF1 requests."""
import argparse,hashlib,json,time
from datetime import datetime,timedelta
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen,Request
ROOT=Path(__file__).resolve().parents[1]
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',default='.work/refetched');args=parser.parse_args()
    dest=ROOT/args.output;dest.mkdir(parents=True,exist_ok=True)
    manifest=json.loads((ROOT/'data/manifest.json').read_text());matches=0
    for name,meta in manifest['files'].items():
        url=quote(meta['source_url'],safe=':/?=&')
        for attempt in range(3):
            try:
                with urlopen(Request(url,headers={'User-Agent':'Racecraft educational snapshot/1.0'}),timeout=30) as response:rows=json.load(response)
                break
            except Exception:
                if attempt==2:raise
                time.sleep(3*(attempt+1))
        f=meta['local_filter'];lo,hi=f['lap_window'];drivers=f['drivers'];start=datetime.fromisoformat(f['time_start']);end=datetime.fromisoformat(f['time_end'])
        if '_stints' in name:rows=[r for r in rows if r['driver_number'] in drivers and r['lap_start']<=hi and (r['lap_end'] or hi)>=lo]
        elif '_pit' in name:rows=[r for r in rows if r['driver_number'] in drivers and lo<=r['lap_number']<=hi]
        elif '_weather' in name:rows=[r for r in rows if start-timedelta(seconds=90)<=datetime.fromisoformat(r['date'])<=end]
        elif '_race_control' in name:rows=[r for r in rows if start-timedelta(seconds=1)<=datetime.fromisoformat(r['date'])<=end and lo<=(r['lap_number'] or lo)<=hi]
        content=(json.dumps(rows,indent=2)+'\n').encode();(dest/name).write_bytes(content)
        same=hashlib.sha256(content).hexdigest()==meta['sha256'];matches+=int(same)
        print(name,len(rows),'MATCH' if same else 'UPSTREAM CHANGED — review before replacing')
        time.sleep(2.5)
    print(f'{matches}/{len(manifest["files"])} files match the committed snapshot')
if __name__=='__main__':main()
