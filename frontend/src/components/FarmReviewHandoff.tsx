import { lazy,Suspense,useEffect,useRef,useState } from 'react'
import { useLocale } from '../locales'
import type { ReviewDraft,ReviewScope } from '../services/farmReview'
const FarmActionCenter=lazy(()=>import('./FarmActionCenter'))

export default function FarmReviewHandoff({scope,draft,label='Review this scenario in Farm Action Center',autoOpen=false}:{
  scope?:ReviewScope;draft:ReviewDraft;label?:string;autoOpen?:boolean
}) {
  const {t}=useLocale()
  const trigger=useRef<HTMLButtonElement>(null)
  const [open,setOpen]=useState(autoOpen)
  useEffect(()=>{if(autoOpen)setOpen(true)},[autoOpen])
  return <>
    <button ref={trigger} type="button" onClick={()=>setOpen(true)}>{t(label)}</button>
    {open&&<Suspense fallback={<p role="status">Opening Farm Action Center…</p>}>
      <FarmActionCenter scope={scope} draft={draft} close={()=>{setOpen(false);trigger.current?.focus()}}/>
    </Suspense>}
  </>
}
