import { lazy,Suspense,useState } from 'react'
import { useLocale } from '../locales'
const Workspace=lazy(()=>import('./EvidenceWorkspace'))

export default function EvidenceEntry({farm,plot,cycle,readOnly=false}:{farm:string;plot:string;cycle:string;readOnly?:boolean}) {
  const {t}=useLocale()
  const [open,setOpen]=useState(false)
  return <><button type="button" aria-expanded={open} onClick={()=>setOpen(!open)}>{t('Damage evidence')}</button>
    {open&&<Suspense fallback={<p role="status">Opening evidence…</p>}><Workspace
      readOnly={readOnly} key={cycle} base={'/api/v1/farm/evidence/'+[farm,plot,cycle].join('/')}/></Suspense>}</>
}

