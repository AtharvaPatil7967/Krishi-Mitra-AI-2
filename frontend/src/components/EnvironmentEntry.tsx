import { lazy,Suspense,useEffect,useRef,useState } from 'react'
import { useLocale } from '../locales'
import type { Scope } from './environmentTypes'
const Workspace=lazy(()=>import('./EnvironmentWorkspace'))

export default function EnvironmentEntry({scope,label='Open weather and water workspace',start='weather',autoOpen=false}:{
  scope?:Scope;label?:string;start?:'weather'|'review'|'water'|'observations'|'irrigation';autoOpen?:boolean
}) {
  const {t}=useLocale()
  const [open,setOpen]=useState(autoOpen)
  useEffect(()=>{if(autoOpen)setOpen(true)},[autoOpen])
  const trigger=useRef<HTMLButtonElement>(null)
  return <>
    <button ref={trigger} type="button" onClick={()=>setOpen(true)}>{t(label)}</button>
    {open&&<Suspense fallback={<p role="status">Opening weather and water workspace…</p>}>
      <Workspace scope={scope} start={start} close={()=>{setOpen(false);trigger.current?.focus()}}/>
    </Suspense>}
  </>
}
