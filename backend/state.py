"""Portable HMAC-signed investigation state; stored by the browser, not a database."""
import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from pydantic import BaseModel, Field
class Progress(BaseModel):
    version:int=1
    case_id:str
    session_id:str=Field(default_factory=lambda:secrets.token_urlsafe(18))
    discovered:list[str]=Field(default_factory=list)
    hints:int=0
    submitted:bool=False
    explanation:str=''
    citations:list[str]=Field(default_factory=list)
    result:dict|None=None
    expires:int=Field(default_factory=lambda:int(time.time())+60*60*24*90)
KEY=os.getenv('STATE_SECRET','').encode()
if not KEY:
    if os.getenv('K_SERVICE'):raise RuntimeError('STATE_SECRET is required on Cloud Run')
    # Stable within this local process. Production deploy supplies a persistent secret.
    KEY=secrets.token_bytes(32)
def sign(state:Progress)->str:
    body=base64.urlsafe_b64encode(state.model_dump_json().encode()).decode().rstrip('=')
    sig=hmac.new(KEY,body.encode(),hashlib.sha256).hexdigest()
    return body+'.'+sig

def read(token:str,case_id:str)->Progress:
    try:
        body,sig=token.rsplit('.',1)
        if not hmac.compare_digest(hmac.new(KEY,body.encode(),hashlib.sha256).hexdigest(),sig):raise ValueError()
        state=Progress.model_validate(json.loads(base64.urlsafe_b64decode(body+'='*(-len(body)%4))))
        if state.case_id!=case_id or state.expires<int(time.time()) or state.version!=1:raise ValueError()
        return state
    except Exception as e:raise ValueError('Progress could not be verified. Start a new investigation; your local draft is retained.') from e

def envelope(state:Progress,**kwargs):
    return {'token':sign(state),'state':state.model_dump(),**kwargs}
