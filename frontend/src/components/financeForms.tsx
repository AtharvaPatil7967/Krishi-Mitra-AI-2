import { useEffect, useRef, useState, type FormEvent, type ReactNode } from 'react'
import { useLocale } from '../locales'
import { requestJson } from '../services/request'

export type Draft = Record<string,string | null>
export type Field = {
  key:string; label:string; type?:'date'|'number'; step?:string; min?:string; max?:string
  required?:boolean; choices?:Record<string,string>; defaultValue?:string; length?:number
}
export type Ledger = {
  root:string; revision:number; archived:boolean
  send:(path:string,body:unknown,method?:'POST'|'PUT')=>Promise<unknown>
}
export const categories:Record<string,string> = {
  seeds:'Seeds',fertilizer:'Fertilizer',crop_protection:'Crop protection',labour:'Labour',
  irrigation:'Irrigation',equipment:'Equipment',storage:'Storage',transportation:'Transportation',
  market_charges:'Market charges',other:'Other cultivation expenses',selling_other:'Other selling expenses',
}
export const kinds:Record<string,string> = {expense:'Expense',harvest:'Harvest',opening:'Opening inventory',loss:'Stock loss',sale:'Sale',payment:'Payment'}
export const units={kg:'Kilograms (kg)',quintal:'Quintals'}
export const notes:Field={key:'notes',label:'Notes (optional)',length:500}
export const reason:Field={key:'reason',label:'Reason',required:true,length:200}
export { today,number,money,kilos,pct } from '../services/numberFormat'
import { today } from '../services/numberFormat'
export const cash=(key:string,label:string,zero=false):Field=>({key,label,type:'number',step:'0.01',
  min:zero?'0':'0.01',max:'1000000000',required:true,defaultValue:zero?'0':undefined})
export const quantity=(key:string,label:string,zero=false):Field=>({...cash(key,label,zero),step:'0.000001',min:zero?'0':'0.000001'})
export const onDate=(key:string,label:string):Field=>({key,label,type:'date',required:true,defaultValue:today()})
export const unit=(key:string,label:string):Field=>({key,label,choices:units,defaultValue:'kg',required:true})

export function useLedger<T>(path:string,revision:number) {
  const [data,setData]=useState<T>()
  const [error,setError]=useState('')
  const [loaded,setLoaded]=useState<{path:string;revision:number}>()
  useEffect(()=>{
    const control=new AbortController()
    setError('')
    void requestJson<T>(path,{credentials:'include',signal:control.signal,label:'Farm finances'}).then(value=>{
      if (!control.signal.aborted) {setData(value);setLoaded({path,revision})}
    }).catch(cause=>{
      if (!control.signal.aborted) {
        setData(undefined)
        setError(cause instanceof Error?cause.message:'Farm finances are unavailable.')
      }
    })
    return ()=>control.abort()
  },[path,revision])
  return {data,error,fresh:loaded?.path===path && loaded.revision===revision}
}

export function Loading({message,error}:{message:string;error?:string}) {
  const {t}=useLocale()
  return error?<p role="alert">{t(error)}</p>:<div className="finance-loading"><p role="status">{t(message)}</p><span aria-hidden="true"/></div>
}
export function Metric({name,value}:{name:string;value:string}) {
  const {t}=useLocale()
  return <div><dt>{t(name)}</dt><dd className="finance-update" key={value}>{value==='Unavailable'?t(value):value}</dd></div>
}
export function Pager({page,count,go}:{page:number;count:number;go:(page:number)=>void}) {
  return <div className="finance-actions">
    {page>0 && <button type="button" onClick={()=>go(page-1)}>Previous page</button>}
    {count===30 && <button type="button" onClick={()=>go(page+1)}>Next page</button>}
  </div>
}
export function Form({fields,values,label,onSave,children,response='Saved.',reset=true,disabled=false}:{
  fields:Field[];values?:Draft;label:string;onSave:(draft:Draft,id:string,form:FormData)=>Promise<void>;
  children?:ReactNode;response?:string;reset?:boolean;disabled?:boolean
}) {
  const active=useRef(false)
  const attempt=useRef<{body:string;id:string}|null>(null)
  const {t}=useLocale()
  const alert=useRef<HTMLParagraphElement>(null)
  const [busy,setBusy]=useState(false)
  const [saved,setSaved]=useState(false)
  const [error,setError]=useState('')
  useEffect(()=>{if(error) alert.current?.focus()},[error])
  async function submit(event:FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if(active.current||disabled) return
    const form=event.currentTarget
    const data=new FormData(form)
    const draft=Object.fromEntries(fields.map(field=>[field.key,String(data.get(field.key)??'').trim()||null]))
    const body=JSON.stringify(Array.from(data.entries()))
    if(attempt.current?.body!==body) attempt.current={body,id:crypto.randomUUID()}
    active.current=true
    setBusy(true)
    setSaved(false)
    setError('')
    try {
      await onSave(draft,attempt.current.id,data)
      attempt.current=null
      if(reset) form.reset()
      setSaved(true)
    } catch(cause) {
      setError(cause instanceof Error?cause.message:'Unable to complete the request. Try again.')
    } finally {
      active.current=false
      setBusy(false)
    }
  }
  return <form className="farm-form finance-form" onSubmit={event=>void submit(event)}>
    <fieldset disabled={busy||disabled}>
      {fields.map(field=><label key={field.key}><span>{t(field.label)}</span>
        {field.choices?<select name={field.key} required={field.required}
          defaultValue={values?.[field.key]??field.defaultValue??''}>
          {!field.defaultValue && <option value="">Choose</option>}
          {Object.entries(field.choices).map(([key,title])=><option key={key} value={key}>{title}</option>)}
        </select>:<input type={field.type??'text'} name={field.key} required={field.required} autoComplete="off"
          step={field.step} min={field.min} max={field.type==='date'?today():field.max}
          maxLength={field.length} defaultValue={values?.[field.key]??field.defaultValue??''}/>}
      </label>)}
      {children}
      <button type="submit">{t(busy?'Working…':label)}</button>
    </fieldset>
    {error && <p role="alert" ref={alert} tabIndex={-1}>{t(error)}</p>}
    {saved && <p className="finance-update" role="status">{t(response)}</p>}
  </form>
}
export function post(ledger:Ledger,path:string) {
  return async(draft:Draft,id:string)=>{await ledger.send(path,{...draft,request_id:id})}
}
