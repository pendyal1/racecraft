from __future__ import annotations
import asyncio
import os
import time
from collections import defaultdict, deque
from pathlib import Path
from typing import Literal
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .cases import CASES, KINDS, public_case
from .evidence import get_evidence, reconstruction
from .state import Progress, read, envelope
from . import agent

app=FastAPI(title='Racecraft',version='1.0.0',docs_url=None,redoc_url=None)
FRONTEND=Path(__file__).resolve().parents[1]/'frontend'/'dist'
# Bounded process-local limits. Cloud Run instance count is also capped.
requests=defaultdict(deque); model_calls=deque(); semaphore=asyncio.Semaphore(2)
class Action(BaseModel):
    token:str=Field(max_length=24000)
class EvidenceRequest(Action):
    kind:Literal['laps','tyres','pits','gaps','weather','control']
class CoachRequest(Action):
    message:str=Field(default='Help me find the next useful piece of evidence.',max_length=800)
    hypothesis:str=Field(default='',max_length=2500)
class SubmitRequest(Action):
    explanation:str=Field(min_length=35,max_length=2500)
    citations:list[str]=Field(default_factory=list,max_length=6)

def get_case(case_id):
    if case_id not in CASES:raise HTTPException(404,'Case not found')
    return CASES[case_id]
def state_for(case_id,token):
    get_case(case_id)
    try:return read(token,case_id)
    except ValueError as e:raise HTTPException(409,str(e)) from e

def model_limit():
    now=time.monotonic()
    while model_calls and now-model_calls[0]>3600:model_calls.popleft()
    if len(model_calls)>=int(os.getenv('MODEL_REQUESTS_PER_HOUR','40')):raise HTTPException(429,'The live coaching budget is resting. Evidence remains available; try again later.')
    model_calls.append(now)

@app.middleware('http')
async def controls(request:Request,call_next):
    if request.url.path.startswith('/api/') and request.method=='POST':
        # Do not trust X-Forwarded-For from arbitrary clients for budget enforcement.
        key=request.client.host if request.client else 'unknown'; now=time.monotonic()
        if len(requests)>4096:requests.clear()
        q=requests[key]
        while q and now-q[0]>60:q.popleft()
        if len(q)>=90:return JSONResponse({'detail':'Request limit reached. Please pause for a minute.'},status_code=429)
        q.append(now)
        try:length=int(request.headers.get('content-length','0'))
        except ValueError:return JSONResponse({'detail':'Invalid request size'},status_code=400)
        if length>30000:return JSONResponse({'detail':'Request too large'},status_code=413)
        # Bound actual bytes as well, including chunked requests.
        body=await request.body()
        if len(body)>30000:return JSONResponse({'detail':'Request too large'},status_code=413)
    response=await call_next(request)
    response.headers['X-Content-Type-Options']='nosniff'
    response.headers['Referrer-Policy']='strict-origin-when-cross-origin'
    response.headers['X-Frame-Options']='DENY'
    response.headers['Content-Security-Policy']="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'"
    if request.url.path.startswith('/api/'):response.headers['Cache-Control']='no-store'
    return response

@app.get('/health')
def health():
    availability={name:all(get_evidence(name,k)['available'] for k in KINDS) for name in CASES}
    return {'status':'ok' if all(availability.values()) else 'degraded','cases':availability,'agent_mode':agent.MODE,'model':agent.MODEL if agent.MODE=='vertex' else None}
@app.get('/api/cases')
def cases():return {'cases':[public_case(c) for c in CASES.values()],'agent_mode':agent.MODE,'data_source':'OpenF1 · cached historical snapshot'}
@app.post('/api/cases/{case_id}/start')
def start(case_id:str):
    get_case(case_id)
    state=Progress(case_id=case_id)
    ev=get_evidence(case_id,'laps')
    if ev['available']:state.discovered=['laps']
    return envelope(state,evidence=[ev])
@app.post('/api/cases/{case_id}/resume')
def resume(case_id:str,body:Action):
    state=state_for(case_id,body.token)
    return envelope(state,evidence=[get_evidence(case_id,k) for k in state.discovered],reconstruction=reconstruction(case_id) if state.submitted else None)
@app.post('/api/cases/{case_id}/evidence')
def evidence(case_id:str,body:EvidenceRequest):
    state=state_for(case_id,body.token); ev=get_evidence(case_id,body.kind)
    if ev['available'] and body.kind not in state.discovered:state.discovered.append(body.kind)
    return envelope(state,evidence=[ev])
@app.post('/api/cases/{case_id}/coach')
async def coach(case_id:str,body:CoachRequest):
    state=state_for(case_id,body.token)
    if state.submitted:raise HTTPException(409,'This case is reconstructed. Reopen the evidence or start a new investigation.')
    if state.hints>=8:raise HTTPException(429,'You have used the coaching allowance for this investigation. Keep exploring the evidence or submit your explanation.')
    if agent.MODE=='vertex':model_limit()
    async with semaphore:result=await agent.coach(case_id,state,body.message,body.hypothesis)
    state.hints+=1
    for ev in result['evidence']:
        if ev['available'] and ev['kind'] not in state.discovered:state.discovered.append(ev['kind'])
    return envelope(state,coach=result,evidence=result['evidence'])
@app.post('/api/cases/{case_id}/submit')
async def submit(case_id:str,body:SubmitRequest):
    state=state_for(case_id,body.token)
    if state.submitted:return envelope(state,feedback=state.result,reconstruction=reconstruction(case_id),evidence=[])
    valid=sorted(set(body.citations)&set(state.discovered))
    if len(valid)<2:raise HTTPException(422,'Select at least two inspected evidence types to support your explanation.')
    if set(body.citations)-set(state.discovered):raise HTTPException(422,'Cite only evidence you have inspected.')
    if agent.MODE=='vertex':model_limit()
    async with semaphore:result=await agent.evaluate(case_id,body.explanation,valid,state.discovered)
    state.submitted=True;state.explanation=body.explanation;state.citations=valid;state.result=result
    return envelope(state,feedback=result,reconstruction=reconstruction(case_id),evidence=[])

if (FRONTEND/'assets').exists():app.mount('/assets',StaticFiles(directory=FRONTEND/'assets'),name='assets')
@app.get('/favicon.svg')
def favicon():return FileResponse(Path(__file__).resolve().parents[1]/'frontend'/'public'/'favicon.svg',media_type='image/svg+xml')
@app.get('/')
def home():
    if not (FRONTEND/'index.html').exists():raise HTTPException(503,'Frontend has not been built. Run npm run build in frontend.')
    return FileResponse(FRONTEND/'index.html')
