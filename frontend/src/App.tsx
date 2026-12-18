import { lazy,Suspense,useEffect,useRef,useState } from 'react'
import FarmerHome from './components/FarmerHome'
import type { SharedScreening } from './components/DiseasePanel'
import type { PlannerReference } from './components/sellingPlannerTypes'
import { isLocale,languages,LocaleProvider,useLocale } from './locales'
import { FarmerSession,useFarmExperience,type Account } from './services/farmExperience'
import { requestJson } from './services/request'

const DiseasePanel=lazy(()=>import('./components/DiseasePanel'))
import { prepareCatalogue } from './services/marketCatalogue'
const loadMarket=()=>import('./components/MarketPanel')
// Resolve this route as soon as the code arrives. The public catalogue loads in parallel.
function MarketPanel(props:{onPlanReference:(reference:PlannerReference)=>void}){
  const {t}=useLocale()
  const [panel,setPanel]=useState<Awaited<ReturnType<typeof loadMarket>>>()
  const [failed,setFailed]=useState(false)
  useEffect(()=>{
    if(failed||panel)return
    let active=true
    void loadMarket().then(module=>{if(active)setPanel(module)},()=>{if(active)setFailed(true)})
    return ()=>{active=false}
  },[failed,panel])
  if(panel)return <panel.default {...props}/>
  if(failed)return <div role="alert" className="section-state">
    {t('Mandi prices')} <button onClick={()=>setFailed(false)}>{t('Retry')}</button>
  </div>
  return <p role="status" className="section-state">{t('Opening {name}…',{name:t('Mandi prices')})}</p>
}
const SellingPanel=lazy(()=>import('./components/SellingPanel'))
const WeatherPanel=lazy(()=>import('./components/WeatherPanel'))
const AssistantPanel=lazy(()=>import('./components/AssistantPanel'))
const FarmPanel=lazy(()=>import('./components/FarmPanel'))
const KnowledgePanel=lazy(()=>import('./components/KnowledgePanel'))

const modules=[
  {id:'farm',title:'My Farm',icon:'▤'},
  {id:'market',title:'Mandi prices',icon:'▥'},
  {id:'assistant',title:'Agricultural assistant',icon:'✧'},
  {id:'disease',title:'Leaf screening',icon:'✿'},
  {id:'selling',title:'Selling simulator',icon:'⇄'},
  {id:'weather',title:'Weather and crop risk',icon:'◒'},
  {id:'knowledge',title:'Research and schemes',icon:'◇'},
] as const
const links=[{id:'overview',title:'Overview',icon:'⌂'},...modules] as const
type Page=typeof links[number]['id']
const primary=['overview','farm','market','assistant'] as const
const mobileLabels={overview:'Overview',farm:'My Farm',market:'Market',assistant:'Ask AI'}
function currentPage():Page{
  return links.find(link=>'#'+link.id===location.hash)?.id??'overview'
}

function LanguagePicker(){
  const {t,locale,select}=useLocale()
  const {overview,accept,refresh,epoch}=useFarmExperience()
  const visibleEpoch=useRef(epoch)
  visibleEpoch.current=epoch
  const [feedback,setFeedback]=useState('')
  const saving=useRef(false)
  async function change(value:string){
    if(!isLocale(value)||value===locale||saving.current)return
    select(value);setFeedback('')
    if(!overview)return
    const profile=overview.profile
    saving.current=true
    try{
      const account=await requestJson<Account>('/api/v1/farm/account',{
        method:'PUT',credentials:'include',headers:{'X-KM-Farm':'1'},label:'Language',
        body:{language:value.slice(0,2),display_name:profile.display_name,state:profile.state,district:profile.district,revision:profile.revision},
      })
      if(visibleEpoch.current===epoch)accept({...overview,profile:account})
    }catch{
      if(visibleEpoch.current!==epoch)return
      setFeedback('Could not save the account language. The session language is available here.')
      refresh()
    }finally{saving.current=false}
  }
  return <div className="language-picker">
    <label htmlFor="ui-language">{t('Language')}</label>
    <select id="ui-language" value={locale} onChange={event=>void change(event.target.value)}>
      {Object.entries(languages).map(([value,label])=><option key={value} value={value} lang={value}>{label}</option>)}
    </select>
    {feedback&&<p role="status">{t(feedback)}</p>}
  </div>
}

function ConnectionNotice(){
  const {t}=useLocale()
  const [state,setState]=useState(navigator.onLine?'':'offline')
  useEffect(()=>{
    const offline=()=>setState('offline'), online=()=>setState('back')
    window.addEventListener('offline',offline);window.addEventListener('online',online)
    return ()=>{window.removeEventListener('offline',offline);window.removeEventListener('online',online)}
  },[])
  return state?<p className="connection-banner" role="status">{t(state==='offline'
    ?'You are offline. Keep this page open to preserve unsaved inputs.'
    :'Back online. Retry any unfinished request when you are ready.')}</p>:null
}

function Shell(){
  const {t,locale}=useLocale()
  const farmSession=useFarmExperience()
  const [page,setPage]=useState(currentPage)
  const [visited,setVisited]=useState<ReadonlySet<Page>>(()=>new Set([currentPage()]))
  const [screening,setScreening]=useState<SharedScreening|null>(null)
  const [plannerReference,setPlannerReference]=useState<PlannerReference>()
  const main=useRef<HTMLElement>(null)
  const more=useRef<HTMLDetailsElement>(null)
  const navigation=useRef(false)
  const title=t(links.find(link=>link.id===page)!.title)
  useEffect(()=>{
    const onHash=()=>{
      const next=currentPage()
      if(more.current)more.current.open=false
      setVisited(pages=>pages.has(next)?pages:new Set([...pages,next]))
      navigation.current=true
      setPage(next)
    }
    window.addEventListener('hashchange',onHash)
    return ()=>window.removeEventListener('hashchange',onHash)
  },[])
  useEffect(()=>{
    document.title=title+' | Krishi Mitra AI'
  },[title])
  useEffect(()=>{
    if(!navigation.current)return
    navigation.current=false
    window.scrollTo(0,0)
    main.current?.focus({preventScroll:true})
  },[page])
  useEffect(()=>{setScreening(null);setPlannerReference(undefined)},[farmSession.epoch])
  function navLink(link:typeof links[number],text=link.title as string){
    const warmMarket=link.id==='market'&&!visited.has('market')
      ? ()=>{void loadMarket().catch(()=>undefined)}
      : undefined
    return <a onPointerEnter={warmMarket} onPointerDown={warmMarket} onFocus={warmMarket} key={link.id} href={'#'+link.id} aria-current={page===link.id?'page':undefined}
      onClick={()=>{if(warmMarket){warmMarket();prepareCatalogue()}if(more.current)more.current.open=false}}>
      <span className="nav-icon" aria-hidden="true">{link.icon}</span><span>{t(text)}</span>
    </a>
  }
  const owned=farmSession.selection&&farmSession.overview
  const panels={
    farm:<FarmPanel key={farmSession.epoch}/>,
    disease:<DiseasePanel onShare={report=>{setScreening(report);location.hash='assistant'}}/>,
    market:<MarketPanel onPlanReference={reference=>{setPlannerReference(reference);location.hash='selling'}}/>,
    selling:<SellingPanel plannerReference={plannerReference} clearPlannerReference={()=>setPlannerReference(undefined)}/>,
    weather:<WeatherPanel/>,
    assistant:<AssistantPanel key={farmSession.epoch} screening={screening} clearScreening={()=>setScreening(null)}/>,
    knowledge:<KnowledgePanel/>,
  }
  const primaryLinks=links.filter(link=>primary.some(key=>key===link.id))
  const otherLinks=links.slice(4)
  return <div className="dashboard-frame">
    <a className="skip-link" href="#main" onClick={event=>{event.preventDefault();main.current?.focus()}}>{t('Skip to content')}</a>
    <header className="dashboard-sidebar">
      <a className="brand" href="#overview"><span className="brand-mark" aria-hidden="true">✳</span><span>Krishi Mitra <strong>AI</strong></span></a>
      <nav className="desktop-navigation" aria-label={t('Main navigation')}>{primaryLinks.map(link=>navLink(link))}
        <div className="nav-divider" aria-hidden="true"/>
        {otherLinks.map(link=>navLink(link))}
      </nav>
      <LanguagePicker/>
    </header>
    <nav className="mobile-navigation" aria-label={t('Main navigation')}>
      {primaryLinks.map(link=>navLink(link,mobileLabels[link.id as keyof typeof mobileLabels]))}
      <details ref={more} onKeyDown={event=>{if(event.key==='Escape'&&more.current?.open){
        more.current.open=false;more.current.querySelector('summary')?.focus()
      }}}>
        <summary><span className="nav-icon" aria-hidden="true">···</span><span>{t('More')}</span></summary>
        <div className="mobile-more" role="group" aria-label={t('More farmer tools')}>{otherLinks.map(link=>navLink(link))}</div>
      </details>
    </nav>
    <main id="main" ref={main} tabIndex={-1} className="dashboard-main">
      <div className="dashboard-heading"><h1>{title}</h1>
        {owned&&page!=='overview'&&<a className="context-link" href="#farm">{t('Selected farm')}{' · '}
          {farmSession.overview?.farms.find(row=>row.id===farmSession.selection?.farmId)?.name}</a>}
      </div>
      <ConnectionNotice/>
      {locale!=='en-IN'&&<p className="locale-scope">{t('Interface available in three languages. Research and some tool details remain in English.')}</p>}
      {page==='overview'&&<FarmerHome/>}
      {modules.filter(module=>visited.has(module.id)).map(module=><div key={module.id} hidden={page!==module.id}>
        <Suspense fallback={<p className="section-state" role="status">{t('Opening {name}…',{name:t(module.title)})}</p>}>{panels[module.id]}</Suspense>
      </div>)}
    </main>
  </div>
}
export default function App(){
  return <LocaleProvider><FarmerSession><Shell/></FarmerSession></LocaleProvider>
}
