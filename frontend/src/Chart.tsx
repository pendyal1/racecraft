import {useId} from 'react';
import type {Case,Evidence,Kind,Row} from './types';
const compoundColors:Record<string,string>={SOFT:'#fa7177',MEDIUM:'#f5d861',HARD:'#e1e7ea',INTERMEDIATE:'#72ca8e',WET:'#69adff'};
export function Tyres({evidence,c,lap,onLap}:{evidence:Evidence;c:Case;lap:number;onLap:(n:number)=>void}){
 const [lo,hi]=c.window;const span=hi-lo+1;
 return <div className="stints">{c.drivers.map(d=><div className="stint-row" key={d.number}><span className="driver-tag" style={{color:d.color}}>{d.code}</span><div className="stint-track">{evidence.rows.filter(r=>r.driver===d.number).map((r,i)=>{const start=Math.max(lo,Number(r.start)),end=Math.min(hi,Number(r.end));return <button key={i} className="stint" onClick={()=>onLap(start)} style={{left:`${(start-lo)/span*100}%`,width:`${(end-start+1)/span*100}%`,background:compoundColors[r.compound||'']||'#aaa'}} title={`${d.code}: ${r.compound}, laps ${r.start}–${r.end}; age at start ${r.age_at_start} laps`}><span>{r.compound}</span></button>;})}<div className="stint-cursor" style={{left:`${(lap-lo+.5)/span*100}%`}}/></div></div>)}<div className="compound-key">{Object.entries(compoundColors).filter(([k])=>evidence.rows.some(r=>r.compound===k)).map(([k,col])=><span key={k}><i style={{background:col}}/>{k.toLowerCase()}</span>)}</div></div>;
}
export function Plot({evidence,c,lap,onLap}:{evidence:Evidence;c:Case;lap:number;onLap:(n:number)=>void}){
 const id=useId();const kind=evidence.kind;const [lo,hi]=c.window;
 const W=880,H=294,L=52,R=24,T=24,B=38;
 const rows=evidence.rows;
 const values=rows.map(r=>kind==='gaps'?r.gap:r.seconds).filter((v):v is number=>typeof v==='number');
 if(!values.length)return <div className="empty">No paired values in this window.</div>;
 const min=Math.floor(Math.min(...values,kind==='gaps'?0:Infinity)/5)*5-2,max=Math.ceil(Math.max(...values,kind==='gaps'?0:-Infinity)/5)*5+2;
 const x=(n:number)=>L+(n-lo)/(hi-lo)*(W-L-R);const y=(n:number)=>T+(max-n)/(max-min)*(H-T-B);
 const series=kind==='gaps'?[{...c.drivers[0],rows:rows}]:c.drivers.map(d=>({...d,rows:rows.filter(r=>r.driver===d.number)}));
 const val=(r:Row)=>kind==='gaps'?r.gap:r.seconds;
 const selected=rows.filter(r=>r.lap===lap);
 return <div className="plot-wrap"><svg viewBox={`0 0 ${W} ${H}`} className="plot" role="img" aria-labelledby={id}><title id={id}>{kind==='gaps'?'Estimated same-lap crossing-time gap':'Recorded lap durations'}; use the lap slider below for exact accessible values.</title>
 {[0,1,2,3,4].map(i=>{const n=min+(max-min)*i/4;return <g key={i}><line x1={L} x2={W-R} y1={y(n)} y2={y(n)} className="grid-line"/><text x={L-12} y={y(n)+4} textAnchor="end">{n.toFixed(0)}</text></g>;})}
 {kind==='gaps'&&<line x1={L} x2={W-R} y1={y(0)} y2={y(0)} className="zero-line"/>}
 {Array.from({length:hi-lo+1},(_,i)=>lo+i).filter(n=>hi-lo<12||n%2===1).map(n=><text key={n} x={x(n)} y={H-13} textAnchor="middle">{n}</text>)}
 {series.map(s=>{let path='';let previous=false;for(const r of s.rows){const v=val(r);if(typeof v!=='number'){previous=false;continue;}path+=`${previous?'L':'M'}${x(r.lap!)} ${y(v)} `;previous=true;}return <g key={s.number}><path d={path} fill="none" stroke={s.color} strokeWidth="2.5" strokeLinejoin="round"/>{s.rows.map((r,i)=>typeof val(r)==='number'?<circle key={i} cx={x(r.lap!)} cy={y(val(r)!)} r={r.lap===lap?5:3} fill={s.color} stroke="#111b1d" strokeWidth="2"/>:null)}</g>;})}
 <line x1={x(lap)} x2={x(lap)} y1={T} y2={H-B} className="cursor-line"/>
 {Array.from({length:hi-lo+1},(_,i)=>lo+i).map(n=><rect key={n} x={x(n)-(W-L-R)/(hi-lo)/2} y={T} width={(W-L-R)/(hi-lo)} height={H-T-B} fill="transparent" onPointerMove={()=>onLap(n)} onClick={()=>onLap(n)}/>)}
 <text x={L} y={13} className="axis-unit">SECONDS</text><text x={W-R} y={H-13} textAnchor="end" className="axis-unit">LAP</text>
 </svg><div className="plot-readout" aria-live="polite"><span className="mono">LAP {lap}</span>{kind==='gaps'?<strong>{selected[0]?.gap==null?'Unavailable':`${selected[0].gap>0?'+':''}${selected[0].gap.toFixed(3)} s`} <small>{c.drivers[0].code} − {c.drivers[1].code}</small></strong>:c.drivers.map(d=>{const r=selected.find(a=>a.driver===d.number);return <span key={d.number} style={{color:d.color}}>{d.code} <strong>{r?.seconds==null?'Unavailable':`${r.seconds.toFixed(3)} s`}</strong>{r?.out_lap?<small>out-lap</small>:r?.in_lap?<small>in-lap</small>:null}</span>;})}</div></div>;
}
export function EvidenceView({ev,c,lap,onLap}:{ev:Evidence;c:Case;lap:number;onLap:(n:number)=>void}){
 if(!ev.available)return <div className="unavailable"><strong>Evidence unavailable</strong><p>{ev.note}</p><span>Keep this part of the explanation unresolved.</span></div>;
 const driver=(n?:number)=>c.drivers.find(d=>d.number===n)?.code||n;
 return <>{(ev.kind==='laps'||ev.kind==='gaps')&&<Plot evidence={ev} c={c} lap={lap} onLap={onLap}/>}
 {ev.kind==='tyres'&&<Tyres evidence={ev} c={c} lap={lap} onLap={onLap}/>}
 {ev.kind==='pits'&&<div className="evidence-table"><table><thead><tr><th>Driver</th><th>Pit lap</th><th>Pit lane</th><th>Stationary</th></tr></thead><tbody>{ev.rows.map((r,i)=><tr key={i} className={r.lap===lap?'selected-row':''}><td>{driver(r.driver)}</td><td><button className="text-button" onClick={()=>onLap(r.lap!)}>L{r.lap}</button></td><td>{r.lane_seconds==null?'Unavailable':`${r.lane_seconds.toFixed(1)} s`}</td><td>{r.stationary_seconds==null?'Not provided':`${r.stationary_seconds} s`}</td></tr>)}</tbody></table><p>Dates use UTC. A stop’s pit-lane timing can extend into the next recorded lap.</p></div>}
 {ev.kind==='weather'&&<div className="evidence-table weather-table"><table><thead><tr><th>Time · UTC</th><th>Rain indicator</th><th>Track</th><th>Air</th></tr></thead><tbody>{ev.rows.map((r,i)=><tr key={i}><td>{r.date?.slice(11,19)}</td><td><span className={r.rain?'rain-badge':'dry-badge'}>{r.rain?'Rain detected':'No rain detected'}</span></td><td>{r.track??'—'} °C</td><td>{r.air??'—'} °C</td></tr>)}</tbody></table></div>}
 {ev.kind==='control'&&<div className="control-log">{ev.rows.map((r,i)=><button key={i} onClick={()=>onLap(Math.max(c.window[0],Math.min(c.window[1],r.lap!)))} className={r.lap===lap?'active':''}><span className="log-time">{r.date?.slice(11,19)} <b>L{r.lap}</b></span><span>{r.message}</span></button>)}</div>}
 <details className="raw-rows"><summary>Inspect source values <span>{ev.rows.length} records</span></summary><div className="raw-scroll"><table><thead><tr>{Object.keys(ev.rows[0]||{}).map(k=><th key={k}>{k}</th>)}</tr></thead><tbody>{ev.rows.map((r,i)=><tr key={i}>{Object.values(r).map((v,j)=><td key={j}>{v===null?'unavailable':String(v)}</td>)}</tr>)}</tbody></table></div></details></>;
}
