import { useLocale } from '../locales'
import { useEffect,useId,useRef,useState,type FormEvent } from 'react'
import { requestJson } from '../services/request'
import { streamFarmReview,type ReviewDraft,type ReviewResult,type ReviewScope } from '../services/farmReview'
import { crops,type Crop } from './cultivationTypes'
import CollectiveEntry from './CollectiveEntry'
import EvidenceEntry from './EvidenceEntry'
import EnvironmentEntry from './EnvironmentEntry'
import FarmReviewResults,{toolNames} from './FarmReviewResults'
import './FarmActionCenter.css'

const focusOptions={
  review:'Farm review',finance:'Budget and stock',market:'Archived prices',selling:'Selling options',cultivation:'Crop profitability',
  budget:'Budget-aware research',knowledge:'Crop studies',schemes:'Government schemes',health:'Recorded crop stage',
}
type Focus=keyof typeof focusOptions
const guide:Record<string,string>={
  selling:'Enter selling assumptions in the selling planner. You can send a calculated scenario here for review.',
  cultivation:'Enter land, yield, costs and crop choices in the crop planner, then send your comparison here.',
  budget:'Enter the crop activity and resource assumptions in the crop and budget planner.',
}
const hasDraft=(draft:ReviewDraft)=>!!(draft.selling||draft.cultivation||draft.budget)

export default function FarmActionCenter({scope,draft={},close}:{scope?:ReviewScope;draft?:ReviewDraft;close:()=>void}) {
  const {t}=useLocale()
  const dialog=useRef<HTMLDialogElement>(null)
  const title=useRef<HTMLHeadingElement>(null)
  const resultTarget=useRef<HTMLDivElement>(null)
  const active=useRef<AbortController|undefined>(undefined)
  const token=useRef<string|undefined>(undefined)
  const titleId=useId()
  const [focus,setFocus]=useState<Focus[]>(scope?['review']:[])
  const [prompt,setPrompt]=useState('')
  const [crop,setCrop]=useState<Crop|' '>(' ')
  const [state,setState]=useState('')
  const [market,setMarket]=useState({first:'',second:'',variety:'',grade:'',on:''})
  const [attached,setAttached]=useState(()=>hasDraft(draft))
  const [busy,setBusy]=useState(false)
  const [progress,setProgress]=useState('')
  const [cancelling,setCancelling]=useState(false)
  const [result,setResult]=useState<ReviewResult>()
  const [notice,setNotice]=useState('')
  const [error,setError]=useState('')
  useEffect(()=>{
    if(dialog.current&&!dialog.current.open)dialog.current.showModal()
    title.current?.focus()
    return ()=>active.current?.abort()
  },[])
  useEffect(()=>{if(result)resultTarget.current?.focus()},[result])

  function changeMarket(key:keyof typeof market,value:string) {
    setMarket(old=>({...old,[key]:value}))
  }
  function choose(item:Focus) {
    setFocus(old=>old.includes(item)?old.filter(value=>value!==item):[...old,item])
  }
  const environmentScope=scope?.selection.cycle_id&&scope.plot_id&&scope.crop?{
    farm_id:scope.selection.farm_id,plot_id:scope.plot_id,cycle_id:scope.selection.cycle_id,
    crop:scope.crop,stage:scope.stage??'unknown',title:scope.title??'Selected crop cycle',
  }:undefined
  const completeMarket=crop!==' '&&market.first&&market.variety&&market.grade&&market.on
  async function submit(event:FormEvent) {
    event.preventDefault()
    if(active.current) return
    const controller=new AbortController()
    active.current=controller
    token.current=undefined
    setError('');setNotice('');setResult(undefined);setBusy(true);setProgress('Preparing the requested checks…')
    const deadline=window.setTimeout(()=>controller.abort('deadline'),15000)
    try {
      await streamFarmReview({
        message:prompt,focus,crop:crop===' '?null:crop,state:state||null,
        market:completeMarket?{crop,market:market.first,second_market:market.second||null,variety:market.variety,
          grade:market.grade,observed_on:market.on}:null,
        ...(attached?draft:{}),...(scope?{plot_id:scope.plot_id,selection:scope.selection}:{}),
      },scope,controller.signal,event=>{
        if(controller.signal.aborted) return
        if(event.event==='started')token.current=event.cancellation_token
        if(event.event==='tool_started')setProgress(toolNames[event.tool]+' is checking the selected information.')
        if(event.event==='tool_finished')setProgress(toolNames[event.tool]+' finished its check.')
        if(event.event==='finished'){setResult(event.result);setProgress('')}
      })
    } catch(cause) {
      if(controller.signal.reason==='deadline')setError('The review did not finish before the browser deadline. Try again.')
      else if(!controller.signal.aborted)setError(cause instanceof Error?cause.message:'The farm review is unavailable.')
    } finally {
      window.clearTimeout(deadline)
      token.current=undefined
      if(active.current===controller){active.current=undefined;setBusy(false);setProgress('');setCancelling(false)}
    }
  }
  async function cancel() {
    const controller=active.current
    if(!controller) return
    setCancelling(true)
    if(token.current) {
      try {
        await requestJson('/api/v1/decisions/farm-manager/cancel',{
          body:{token:token.current},timeout:1500,signal:controller.signal,label:'Cancel farm review',
        })
        return
      } catch { /* Disconnect if the explicit cancellation receipt is unavailable. */ }
    }
    if(active.current===controller) {
      controller.abort()
      setNotice('Review cancelled.')
    }
  }
  function toggleDraft() {
    setAttached(false)
    setNotice('Scenario assumptions removed from this review.')
  }
  return <dialog className="farm-review-dialog selling-planner" ref={dialog} aria-labelledby={titleId} onClose={event=>{event.stopPropagation();close()}}>
    <header className="planner-header"><h2 id={titleId} ref={title} tabIndex={-1}>{t('Farm Action Center')}</h2>
      <button type="button" onClick={()=>dialog.current?.close()}>{t('Close Farm Action Center')}</button></header>
    <p>{scope?scope.title??'Using the selected farm records.':'Manual review. Choose a crop or ask a research question.'}
      {' '}Review activities stay unsaved.</p>
    <CollectiveEntry/>
    {environmentScope&&<EvidenceEntry readOnly farm={environmentScope.farm_id} plot={environmentScope.plot_id} cycle={environmentScope.cycle_id}/>}
    <EnvironmentEntry scope={environmentScope} start="review" label="Review weather and irrigation"/>
    <form onSubmit={event=>void submit(event)}>
      <fieldset disabled={busy} className="farm-review-inputs">
        <legend>What would you like to review?</legend>
        <label>{t('Farm review question')}<textarea maxLength={1000} value={prompt} onChange={event=>setPrompt(event.target.value)}/></label>
        <div className="farm-review-choices">
          {Object.entries(focusOptions).filter(([key])=>scope||!['review','finance','health'].includes(key)).map(([key,label])=>
            <label key={key}><input type="checkbox" checked={focus.includes(key as Focus)}
              disabled={focus.length>=6&&!focus.includes(key as Focus)} onChange={()=>choose(key as Focus)}/>{label}</label>)}
        </div>
        <div className="weather-form">
          <label>Review crop<select value={crop} onChange={event=>setCrop(event.target.value as Crop|' ')}>
            <option value=" ">{scope?'Use the selected crop cycle':'Choose a crop if needed'}</option>
            {Object.entries(crops).map(([key,label])=><option key={key} value={key}>{label}</option>)}
          </select></label>
          <label>Review state (optional)<input maxLength={80} value={state} onChange={event=>setState(event.target.value)}/></label>
        </div>
        <details open={focus.includes('market')||undefined}><summary>Exact archive price inputs</summary>
          <p>Choose the crop above, then enter the exact market, variety, grade and observation date.</p>
          <div className="weather-form">
            <label>First archived mandi<input value={market.first} maxLength={100} onChange={e=>changeMarket('first',e.target.value)}/></label>
            <label>Second archived mandi (optional)<input value={market.second} maxLength={100} onChange={e=>changeMarket('second',e.target.value)}/></label>
            <label>Archived variety<input value={market.variety} maxLength={100} onChange={e=>changeMarket('variety',e.target.value)}/></label>
            <label>Archived grade<input value={market.grade} maxLength={100} onChange={e=>changeMarket('grade',e.target.value)}/></label>
            <label>Archived observation date<input type="date" value={market.on} onChange={e=>changeMarket('on',e.target.value)}/></label>
          </div>
        </details>
        {focus.filter(key=>key in guide&&!(attached&&draft[key as keyof ReviewDraft])).map(key=><p key={key}>{guide[key]}</p>)}
        {attached&&<div className="farm-review-attached"><p>Includes the unsaved assumptions from the planner you opened this from.</p>
          <button type="button" onClick={toggleDraft}>Remove scenario assumptions</button></div>}
        <button type="submit" disabled={!focus.length&&!prompt.trim()&&!completeMarket&&!attached}>{t('Preview farm review')}</button>
      </fieldset>
    </form>
    {busy&&<div className="finance-loading farm-review-enter">
      <p role="status">{cancelling?'Cancelling the review…':progress}</p>
      <button type="button" disabled={cancelling} onClick={()=>void cancel()}>Cancel farm review</button>
    </div>}
    {notice&&<p role="status">{notice}</p>}
    {error&&<p role="alert">{error}</p>}
    {result&&<div ref={resultTarget} tabIndex={-1}><FarmReviewResults result={result}/></div>}
  </dialog>
}
