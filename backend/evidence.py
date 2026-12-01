from __future__ import annotations
import hashlib
import json
from datetime import datetime, timedelta
from pathlib import Path
from statistics import mean
from .cases import CASES, PURPOSES
DATA=Path(__file__).resolve().parents[1]/'data'
class EvidenceUnavailable(Exception): pass

def load(case_id: str, endpoint: str) -> list[dict]:
    path=DATA/'raw'/f'{case_id}_{endpoint}.json'
    try:
        manifest=json.loads((DATA/'manifest.json').read_text())
        content=path.read_bytes()
        if hashlib.sha256(content).hexdigest()!=manifest['files'][path.name]['sha256']:
            raise EvidenceUnavailable('Snapshot checksum mismatch')
        return json.loads(content)
    except (OSError,KeyError,ValueError) as e:
        raise EvidenceUnavailable('This source record is unavailable') from e

def source_links(case_id: str, kind: str) -> list[dict]:
    c=CASES[case_id]; ep={'laps':'laps','gaps':'laps','tyres':'stints','pits':'pit','weather':'weather','control':'race_control'}[kind]
    url=f'https://api.openf1.org/v1/{ep}?session_key={c["session_key"]}'
    if ep=='laps':
        return [{'label':f'OpenF1 · car {d}', 'url':url+f'&driver_number={d}&lap_number>={c["window"][0]}&lap_number<={c["window"][1]}'} for d in c['focus']]
    return [{'label':f'OpenF1 · {ep}', 'url':url}]

def lap_rows(case_id: str) -> list[dict]:
    c=CASES[case_id]; rows=[]
    pits=load(case_id,'pit')
    for d in c['focus']:
        for r in load(case_id,f'laps_{d}'):
            rows.append({'lap':r['lap_number'],'driver':d,'seconds':r['lap_duration'],
                         'start':r['date_start'],'out_lap':r['is_pit_out_lap'],
                         'in_lap':any(p['driver_number']==d and p['lap_number']==r['lap_number'] for p in pits)})
    return rows

def get_evidence(case_id: str, kind: str) -> dict:
    c=CASES[case_id]; title,purpose=PURPOSES[kind]
    base={'id':f'{case_id}:{kind}','kind':kind,'title':title,'purpose':purpose,'sources':source_links(case_id,kind),'available':True}
    try:
        if kind=='laps': rows=lap_rows(case_id)
        elif kind=='gaps':
            a,b=c['focus']; laps=lap_rows(case_id); rows=[]
            aa={r['lap']:r for r in laps if r['driver']==a}; bb={r['lap']:r for r in laps if r['driver']==b}
            for lap in sorted(aa.keys()&bb.keys()):
                x,y=aa[lap],bb[lap]
                gap=None
                if x['seconds'] is not None and y['seconds'] is not None:
                    # Equal numbered lap completion estimates; never sum partial-window times.
                    tx=datetime.fromisoformat(x['start'])+timedelta(seconds=x['seconds'])
                    ty=datetime.fromisoformat(y['start'])+timedelta(seconds=y['seconds'])
                    gap=round((tx-ty).total_seconds(),3)
                rows.append({'lap':lap,'gap':gap,'first':a,'second':b})
        elif kind=='tyres':
            rows=[{'driver':r['driver_number'],'start':r['lap_start'],'end':r['lap_end'],'compound':r['compound'],'age_at_start':r['tyre_age_at_start']} for r in load(case_id,'stints')]
        elif kind=='pits':
            rows=[{'driver':r['driver_number'],'lap':r['lap_number'],'lane_seconds':r.get('lane_duration',r.get('pit_duration')),'stationary_seconds':r.get('stop_duration'),'date':r['date']} for r in load(case_id,'pit')]
        elif kind=='weather':
            rows=[{'date':r['date'],'rain':r['rainfall'],'air':r['air_temperature'],'track':r['track_temperature']} for r in load(case_id,'weather')]
        else:
            rows=[{'date':r['date'],'lap':r['lap_number'],'message':r['message'],'category':r['category'],'flag':r['flag']} for r in load(case_id,'race_control')]
        return {**base,'rows':rows,'available':bool(rows),'note':None if rows else 'No source records in this bounded window. Absence is not evidence that nothing happened.'}
    except EvidenceUnavailable as e:
        return {**base,'available':False,'rows':[],'note':str(e)+'. No values have been filled in.'}

def compare(case_id: str, start: int, end: int) -> dict:
    c=CASES[case_id]
    if not c['window'][0]<=start<=end<=c['window'][1]:raise ValueError('Window is outside the cached case')
    laps=get_evidence(case_id,'laps')
    if not laps['available']:return {'available':False,'note':laps['note']}
    values={d:{r['lap']:r for r in laps['rows'] if r['driver']==d and start<=r['lap']<=end and r['seconds'] is not None} for d in c['focus']}
    shared=sorted(set.intersection(*(set(v) for v in values.values())))
    if not shared:return {'available':False,'note':'No paired lap times in the requested window.'}
    a,b=c['focus']; delta=round(mean(values[a][n]['seconds']-values[b][n]['seconds'] for n in shared),3)
    return {'available':True,'start':start,'end':end,'paired_laps':shared,'mean_first_minus_second_seconds':delta,'first':a,'second':b,
            'caution':'All recorded paired laps are included, including pit and neutralised laps. This is a descriptive comparison, not a clean-pace or causal estimate.',
            'evidence_ids':[f'{case_id}:laps']}

def reconstruction(case_id: str) -> dict:
    c=CASES[case_id]; gaps=get_evidence(case_id,'gaps'); pits=get_evidence(case_id,'pits'); tyres=get_evidence(case_id,'tyres')
    facts=[]
    names={d['number']:d['code'] for d in c['drivers']}
    if pits['available']:
        for p in pits['rows']:
            facts.append({'text':f'{names[p["driver"]]} has a recorded stop on lap {p["lap"]}; pit-lane duration {p["lane_seconds"]:.1f} s.' if p['lane_seconds'] is not None else f'{names[p["driver"]]} has a recorded stop on lap {p["lap"]}; duration unavailable.', 'evidence_id':pits['id']})
    if gaps['available']:
        rows=[r for r in gaps['rows'] if r['gap'] is not None]
        # Choose post-cycle common observations, avoiding the unequal pit timing transient.
        checkpoints={'zandvoort':[1,4],'silverstone':[37,40],'singapore':[45,58]}[case_id]
        for r in rows:
            if r['lap'] in checkpoints:
                rel='later than' if r['gap']>0 else 'before'
                facts.append({'text':f'At the end of lap {r["lap"]}, {names[c["focus"][0]]}’s estimated crossing was {abs(r["gap"]):.3f} s {rel} {names[c["focus"][1]]}’s.', 'evidence_id':gaps['id']})
    comp=compare(case_id,*c['analysis_window'])
    if comp['available']:
        delta=comp['mean_first_minus_second_seconds']; direction='slower' if delta>0 else 'faster'
        facts.append({'text':f'Across paired laps {comp["start"]}–{comp["end"]}, {names[comp["first"]]} averaged {abs(delta):.3f} s {direction} per recorded lap than {names[comp["second"]]}. Pit and neutralised laps are not removed.', 'evidence_id':f'{case_id}:laps'})
    if tyres['available']:
        for r in tyres['rows']:
            facts.append({'text':f'{names[r["driver"]]}: {r["compound"].lower()} from lap {r["start"]} through lap {r["end"]} in the source stint record.', 'evidence_id':tyres['id']})
    essential=all(get_evidence(case_id,k)['available'] for k in ['laps','pits','tyres','gaps','control'])
    return {'observations':facts,'interpretation':c['interpretation'] if essential else 'The cached evidence is incomplete. A complete reconstruction cannot be established until the missing source records are restored.',
            'unresolved':c['unresolved'],'complete':essential,'report':{'url':c['report'],'label':c['report_label']}}
