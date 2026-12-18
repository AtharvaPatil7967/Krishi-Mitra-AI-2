import {useEffect,useRef,useState,type FormEvent} from 'react'
import {useLocale} from '../locales'
import {API_BASE_URL} from '../services/api'
import {requestJson} from '../services/request'

const actions={export:'Download my records',password:'Change my password',sign_out_all:'Sign out everywhere',request_deletion:'Request deletion review'}
const path='/api/v1/farm/account/security'
type Status={active_sessions:number;requested_at:string|null}

export default function AccountSecurity({expire}:{expire:()=>void}){
  const {t}=useLocale()
  const [choice,setChoice]=useState<keyof typeof actions>('export')
  const [state,setState]=useState<Status>()
  const [error,setError]=useState('')
  const [message,setMessage]=useState('')
  const [busy,setBusy]=useState(false)
  const active=useRef<AbortController|undefined>(undefined)
  useEffect(()=>()=>active.current?.abort(),[])
  async function refresh(){
    if(active.current)return
    const control=active.current=new AbortController()
    setError('')
    try{setState(await requestJson<Status>(path,{credentials:'include',signal:control.signal}))}
    catch{if(!control.signal.aborted)setError('Account controls unavailable. Check your session and the required database upgrade.')}
    finally{if(active.current===control)active.current=undefined}
  }
  async function submit(event:FormEvent<HTMLFormElement>){
    event.preventDefault()
    if(active.current)return
    const form=event.currentTarget, fields=new FormData(form)
    setError('');setMessage('')
    if(choice==='password' && fields.get('next')!==fields.get('repeat')){
      setError('New passwords must match.');return
    }
    const control=active.current=new AbortController()
    const timer=setTimeout(()=>control.abort(),30000)
    setBusy(true)
    const body=JSON.stringify({action:choice,confirm:choice,password:fields.get('current'),
      new_password:choice==='password'?fields.get('next'):undefined})
    form.reset()
    try{
      const response=await fetch(API_BASE_URL+path,{method:'POST',credentials:'include',cache:'no-store',
        headers:{'Content-Type':'application/json','X-KM-Farm':'1'},body,signal:control.signal})
      if(response.status===401){expire();return}
      if(!response.ok){
        const info=await response.json().catch(()=>null)
        setError(info?.error?.message||'Account request unavailable.');return
      }
      if(choice==='export'){
        const blob=await response.blob()
        if(control.signal.aborted)return
        const url=URL.createObjectURL(blob)
        const a=document.createElement('a')
        a.download='my-farm.json';a.href=url;a.click()
        setTimeout(()=>URL.revokeObjectURL(url),1000)
        setMessage('Private copy prepared. Keep the downloaded file secure.')
      }else if(choice==='request_deletion'){
        setMessage('Request received for review. Records and backups remain in place.')
        active.current=undefined
        await refresh()
      }else expire()
    }catch{setError('Could not confirm the result. Check your account before retrying.')}
    finally{clearTimeout(timer);setBusy(false);if(active.current===control)active.current=undefined}
  }
  return <details onToggle={e=>{if(e.currentTarget.open)void refresh()
    else {e.currentTarget.querySelector('form')?.reset();setMessage('');setError('')}}}>
    <summary>{t('Privacy and security')}</summary>
    <p>{t('Use practice data only. Keep your private copy safe.')}</p>
    <div lang="en">
      <p>Privacy notice · English draft. This device stores your profile, farm locations, crop records, money entries and optional photos for planning. Research screening can be wrong. Hosted AI and live weather are off in this demo.</p>
      <p>Edit your profile and farm details in My Farm. Use corrections or reversals for ledger entries. The JSON copy excludes photos and credentials. A deletion request starts review only. Financial history and backups remain until an approved retention decision. Support contact and recovery delivery are pending.</p>
      {state && <p>Active sessions · {state.active_sessions}. Sessions end after 30 minutes of inactivity or 8 hours. {state.requested_at && 'Deletion review pending.'}</p>}
    </div>
    {state && <form onSubmit={submit}>
      <fieldset disabled={busy} style={{minWidth:0}}>
        <legend>{t('Privacy and security')}</legend>
        <label>{t('Account action')}<select value={choice} onChange={e=>{setChoice(e.target.value as keyof typeof actions);setMessage('');setError('')}}>
          {Object.entries(actions).map(([key,value])=><option key={key} value={key}>{t(value)}</option>)}
        </select></label>
        <div key={choice}>
          <label>{t('Current password')}<input name="current" required type="password" minLength={12} maxLength={128} autoComplete="current-password"/></label>
          {choice==='password' && <><label>{t('New password')}<input name="next" type="password" required minLength={12} maxLength={128} autoComplete="new-password"/></label>
          <label>{t('Repeat new password')}<input name="repeat" type="password" required minLength={12} maxLength={128} autoComplete="new-password"/></label></>}
          {(choice==='password'||choice==='sign_out_all') && <p lang="en">This ends every session, including this one.</p>}
          <label><input required type="checkbox"/> {t('I confirm this action')}</label>
          <button type="submit">{t(actions[choice])}</button>
        </div>
      </fieldset>
    </form>}
    {message && <p role="status">{message}</p>}
    {error && <p role="alert">{error}</p>}
  </details>
}

