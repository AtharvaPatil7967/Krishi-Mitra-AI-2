import { createContext,useContext,useEffect,useState,type ReactNode } from 'react'
export type Locale='en-IN'|'hi-IN'|'mr-IN'
export type Dictionary=Readonly<Record<string,string>>
export const languages={ 'en-IN':'English','hi-IN':'हिन्दी','mr-IN':'मराठी' } as const
const preference='km.locale.v1'
const loaders={'hi-IN':()=>import('./hi-IN'),'mr-IN':()=>import('./mr-IN')}
export const isLocale=(value:unknown):value is Locale=>typeof value==='string'&&Object.hasOwn(languages,value)
export function profileLocale(value:unknown):Locale{
  const code=String(value)+'-IN'
  return isLocale(code)?code:'en-IN'
}
export const missing=new Set<string>()
export type Translate=(key:string,values?:Record<string,string|number>)=>string
const fallback:Translate=(key,values)=>key.replace(/\{(\w+)\}/g,(literal,name)=>String(values?.[name]??literal))
const LocaleContext=createContext({locale:'en-IN' as Locale,t:fallback,select:(_value:Locale)=>{}})
function readPreference(){
  try { const value=localStorage.getItem(preference);return isLocale(value)?value:'en-IN' }
  catch { return 'en-IN' }
}
export function LocaleProvider({children}:{children:ReactNode}){
  const [locale,setLocale]=useState<Locale>(readPreference)
  const [loaded,setLoaded]=useState<{locale:Locale;dictionary:Dictionary}>()
  const [failed,setFailed]=useState(false)
  useEffect(()=>{
    let current=true
    setFailed(false)
    if(locale!=='en-IN') void Promise.all([loaders[locale](),import('./en-IN')]).then(([result,english])=>{
      if(!current)return
      for(const key of Object.keys(english.default)){
        if(!Object.hasOwn(result.default,key))missing.add(locale+':'+key)
      }
      setLoaded({locale,dictionary:result.default})
    }).catch(()=>{if(current)setFailed(true)})
    return ()=>{current=false}
  },[locale])
  const active=locale==='en-IN'||loaded?.locale!==locale?'en-IN':locale
  useEffect(()=>{document.documentElement.lang=active},[active])
  const t:Translate=(key,values)=>{
    const translated=active==='en-IN'?undefined:loaded?.dictionary[key]
    return fallback(translated??key,values)
  }
  return <LocaleContext.Provider value={{locale,t,select:value=>{
    setLocale(value)
    try{localStorage.setItem(preference,value)}catch{ /* Preference works in memory when storage is blocked. */ }
  }}}>
    {failed&&<p role="status" lang="en-IN">The selected language could not load. English is available.</p>}
    {children}
  </LocaleContext.Provider>
}
export const useLocale=()=>useContext(LocaleContext)
export function formatDate(value:string,locale:Locale){
  return new Intl.DateTimeFormat(locale,{day:'numeric',month:'short',year:'numeric',timeZone:'Asia/Kolkata'}).format(
    new Date(value.length===10?value+'T00:00:00+05:30':value))
}
