import { createContext,useCallback,useContext,useEffect,useRef,useState,type ReactNode } from 'react'
import { profileLocale,useLocale } from '../locales'
import { ApiError,requestJson } from './request'

export type Account={id:string;username:string;display_name:string;language:string;state:string|null;district:string|null;revision:number}
export type Farm={id:string;name:string;area:string;area_unit:string;area_m2:string;state:string|null;district:string|null;
  locality:string|null;archived:boolean;revision:number}
export type Plot={id:string;name:string;farm_id:string;area:string;area_unit:string;area_m2:string;soil:string|null;
  irrigation:string|null;notes:string|null;archived:boolean;revision:number}
export type Cycle={id:string;plot_id:string;crop:string;variety:string|null;sowing_date:string;expected_harvest_date:string|null;
  status:string;stage:string;cultivated_area_m2:string|null;notes:string|null;revision:number;age_days:number|null;age_as_of:string}
export type Overview={profile:Account;farms:Farm[];recorded_area_m2:string;plot_count:number;current_cycle_count:number;
  current_cycles:Cycle[];completed_cycle_count:number;recent_completed_cycles:Cycle[]}
export type Selection={farmId:string;plotId?:string;cycleId?:string}
export type FarmAction='plan'|'expenses'|'stock'|'finance'|'observations'|'irrigation'|'water'|'review'
type Intent={action:FarmAction;selection?:Selection;nonce:number}
type Context={overview?:Overview;selection?:Selection;intent?:Intent;epoch:number;status:'checking'|'guest'|'owned'|'error';
  refresh:()=>void;accept:(data:Overview,applyLanguage?:boolean)=>void;expire:(broadcast?:boolean)=>void;
  select:(selection?:Selection)=>void;open:(action:FarmAction,selection?:Selection)=>void;consume:(nonce:number)=>void}
const FarmContext=createContext<Context|null>(null)
export const farmRoot='/api/v1/farm'
export function farmRead<T>(path:string,signal:AbortSignal) {
  return requestJson<T>(farmRoot+path,{signal,credentials:'include',label:'My Farm'})
}

export function FarmerSession({children}:{children:ReactNode}){
  const {select:localeSelect}=useLocale()
  const syncLanguage=useRef(localeSelect)
  syncLanguage.current=localeSelect
  const [overview,setOverview]=useState<Overview>()
  const [selection,select]=useState<Selection>()
  const [intent,setIntent]=useState<Intent>()
  const [status,setStatus]=useState<Context['status']>('checking')
  const [epoch,setEpoch]=useState(0)
  const owner=useRef<string|undefined>(undefined)
  const current=useRef<AbortController>(null)
  const counter=useRef(0)
  const channel=useRef<BroadcastChannel>(null)
  const expire=useCallback((broadcast=false)=>{
    current.current?.abort();current.current=null
    if(owner.current||broadcast) setEpoch(value=>value+1)
    owner.current=undefined
    setOverview(undefined);select(undefined);setIntent(undefined);setStatus('guest')
    if(broadcast)channel.current?.postMessage('session-changed')
  },[])
  const accept=useCallback((data:Overview,applyLanguage=false)=>{
    const changed=owner.current!==data.profile.id
    if(owner.current&&changed){
      setEpoch(value=>value+1);select(undefined);setIntent(undefined)
    }
    if(changed||applyLanguage) syncLanguage.current(profileLocale(data.profile.language))
    owner.current=data.profile.id
    setOverview(data);setStatus('owned')
    select(old=>old&&data.farms.some(farm=>farm.id===old.farmId&&!farm.archived)?old:undefined)
  },[])
  const refresh=useCallback(()=>{
    if(current.current)return
    const control=new AbortController()
    current.current=control
    const ownerAtStart=owner.current
    setStatus('checking')
    void farmRead<Overview>('/overview',control.signal).then(value=>{
      if(!control.signal.aborted)accept(value)
    }).catch(error=>{
      if(control.signal.aborted||ownerAtStart!==owner.current)return
      if(error instanceof ApiError&&error.status===401)expire()
      else setStatus('error')
    }).finally(()=>{if(current.current===control)current.current=null})
  },[accept,expire])
  useEffect(()=>{
    const sync=()=>{if(document.visibilityState==='visible'&&owner.current)refresh()}
    const expired=()=>expire()
    if(typeof BroadcastChannel==='function'){
      channel.current=new BroadcastChannel('km-session')
      channel.current.onmessage=event=>{if(event.data==='session-changed')expire()}
    }
    document.addEventListener('visibilitychange',sync)
    window.addEventListener('km:session-expired',expired)
    return ()=>{
      current.current?.abort();current.current=null
      document.removeEventListener('visibilitychange',sync)
      window.removeEventListener('km:session-expired',expired)
      channel.current?.close();channel.current=null
    }
  },[expire,refresh])
  const open=(action:FarmAction,pick=selection)=>{
    setIntent({action,selection:pick,nonce:++counter.current})
    location.hash='farm'
  }
  return <FarmContext.Provider value={{overview,selection,intent,epoch,status,refresh,accept,expire,select,open,
    consume:nonce=>setIntent(value=>value?.nonce===nonce?undefined:value)}}>
    {children}
  </FarmContext.Provider>
}
export function useFarmExperience(){
  const context=useContext(FarmContext)
  if(!context) throw new Error('Farm experience must be mounted inside its session.')
  return context
}
