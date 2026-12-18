import { lazy,Suspense,useState } from 'react'
import { useLocale } from '../locales'
import { useFarmExperience } from '../services/farmExperience'
const Simulator=lazy(()=>import('./CollectiveSimulator'))
export default function CollectiveEntry(){
  const {t}=useLocale()
  const {epoch,selection}=useFarmExperience()
  const [open,setOpen]=useState(false)
  return <><button type="button" aria-expanded={open} onClick={()=>setOpen(!open)}>{t('Shared transport')}</button>
    {open&&<Suspense fallback={<p role="status">Opening simulator…</p>}><Simulator key={epoch+'-'+selection?.cycleId}/></Suspense>}</>
}

