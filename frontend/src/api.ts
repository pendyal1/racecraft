import type {Envelope} from './types';
export async function api<T>(path:string,body?:unknown):Promise<T>{
 const response=await fetch(path,{method:body===undefined?'GET':'POST',headers:{'Content-Type':'application/json'},body:body===undefined?undefined:JSON.stringify(body),signal:AbortSignal.timeout(70000)});
 const data=await response.json(); if(!response.ok)throw new Error(typeof data.detail==='string'?data.detail:'Please check your explanation and try again.'); return data;
}
export function loadStored(id:string):{token:string;draft:string;citations:string[];coach?:unknown}|null{try{return JSON.parse(localStorage.getItem('racecraft:'+id)||'null');}catch{return null;}}
export function saveStored(id:string,value:unknown){try{localStorage.setItem('racecraft:'+id,JSON.stringify(value));return true;}catch{return false;}}
export const post=(id:string,action:string,body:unknown)=>api<Envelope>(`/api/cases/${id}/${action}`,body);
