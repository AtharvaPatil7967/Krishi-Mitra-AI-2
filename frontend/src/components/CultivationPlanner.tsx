import { useLocale } from '../locales'
import { useEffect,useRef,useState,type FormEvent } from 'react'
import { requestJson,ApiError } from '../services/request'
import { Loading,today } from './financeForms'
import { BudgetResults,ComparisonResults,RecordedContext } from './CultivationResults'
import { CandidateFields,Choice,Numeric,Resources } from './CultivationFields'
import { activities,areaUnits,crops,emptyResources,newCandidate,resourcePayload,seasonNames,sensitivities,toCandidate,
  type Activity,type BudgetAnswer,type Comparison,type Crop,type PlotContext,type Scope } from './cultivationTypes'
import './CultivationPlanner.css'
import FarmReviewHandoff from './FarmReviewHandoff'
import type { ReviewDraft } from '../services/farmReview'

const root='/api/v1'
const errorText=(error:unknown)=>error instanceof Error?
  error.message+(error instanceof ApiError&&error.fields.length?' Check '+error.fields.join(', ')+'.':''):'Planner unavailable.'
const blankActivity=()=>({cost:'',resources:emptyResources()})
const steps=['Set season and limits','Enter crop assumptions','Review crop comparison']

export default function CultivationPlanner({scope,close}:{scope?:Scope;close:()=>void}) {
  const {t}=useLocale()
  const [mode,setMode]=useState<'crops'|'question'>('crops')
  const [step,setStep]=useState(0)
  const [setup,setSetup]=useState({season:'other',starts:today(),ends:'',land:'',areaUnit:'ha',budget:'',state:scope?.state??''})
  const [limits,setLimits]=useState(emptyResources)
  const [budgetSource,setBudgetSource]=useState<'manual'|'remaining_cycle'>('manual')
  const initial=scope?.initialCycle
  const defaultCrop=initial&&initial.crop in crops?initial.crop as Crop:'tomato'
  const historical=scope?.cycles.filter(row=>row.status==='archived'||row.status==='completed')??[]
  const current=scope?.cycles.filter(row=>row.status==='active'||row.status==='planned')??[]
  const [cycle,setCycle]=useState(initial&&current.some(row=>row.id===initial.id)?initial.id:'')
  const [history,setHistory]=useState<string[]>(initial&&historical.some(row=>row.id===initial.id)?[initial.id]:[])
  const [context,setContext]=useState<PlotContext>()
  const [comparisonDraft,setComparisonDraft]=useState<ReviewDraft>()
  const [answerDraft,setAnswerDraft]=useState<ReviewDraft>()
  const [rows,setRows]=useState([newCandidate(1,defaultCrop)])
  const [risk,setRisk]=useState<Record<string,string>>(Object.fromEntries(Object.entries(sensitivities).map(([key,[,value]])=>[key,value])))
  const [question,setQuestion]=useState('')
  const [questionCrop,setQuestionCrop]=useState<Crop>(defaultCrop)
  const [activity,setActivity]=useState<Activity|''>('')
  const [activityValues,setActivityValues]=useState(blankActivity)
  const [comparison,setComparison]=useState<Comparison>()
  const [answer,setAnswer]=useState<BudgetAnswer>()
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const dialog=useRef<HTMLDialogElement>(null)
  const heading=useRef<HTMLHeadingElement>(null)
  const active=useRef<AbortController|undefined>(undefined)
  const counter=useRef(2)
  const scoped=scope?root+'/farm/plots/'+scope.plotId:root+'/decisions'
  useEffect(()=>{
    if(dialog.current&&!dialog.current.open) dialog.current.showModal()
    return ()=>active.current?.abort()
  },[])
  useEffect(()=>{heading.current?.focus()},[step,mode])
  useEffect(()=>{if(answer) heading.current?.focus()},[answer])

  function setting(key:keyof typeof setup, value:string) {
    setSetup(old=>({...old,[key]:value}))
  }
  function selection() {
    return {farm_id:scope?.farmId,cycle_id:cycle||null,historical_cycle_ids:history}
  }
  function budgetPayload() {
    return {budget_inr:budgetSource==='remaining_cycle'?null:setup.budget||null,resources:resourcePayload(limits),
      state:setup.state||null}
  }
  const ownership=()=>scope?{selection:selection(),budget_source:budgetSource}:{}
  const reviewScope=scope?{plot_id:scope.plotId,selection:{farm_id:scope.farmId,cycle_id:cycle||undefined,
    historical_cycle_ids:history},title:'Selected farm plot'}:undefined
  async function run(action:(signal:AbortSignal)=>Promise<void>) {
    if(active.current) return
    const controller=new AbortController()
    active.current=controller
    setBusy(true);setError('')
    try { await action(controller.signal) }
    catch(error) {if(!controller.signal.aborted)setError(errorText(error))}
    finally {active.current=undefined;if(!controller.signal.aborted)setBusy(false)}
  }
  function readContext() {
    if(!scope) return
    const params=new URLSearchParams({farm_id:scope.farmId})
    if(cycle)params.set('cycle_id',cycle)
    history.forEach(key=>params.append('historical_cycle_ids',key))
    if(mode==='crops'&&setup.starts&&setup.ends) {params.set('starts_on',setup.starts);params.set('ends_on',setup.ends)}
    void run(async signal=>{
      const result=await requestJson<PlotContext>(scoped+'/crop-profitability?'+params,{
        credentials:'include',signal,label:'Recorded plot and finances'})
      if(!signal.aborted)setContext(result)
    })
  }
  const send=<T,>(path:string,body:unknown,signal:AbortSignal)=>requestJson<T>(scoped+path,{body,signal,timeout:22000,
    ...(scope?{credentials:'include',headers:{'X-KM-Farm':'1'}}:{}),label:'Cultivation planner'})
  async function calculate(event:FormEvent) {
    event.preventDefault()
    if(step===0){setError('');setStep(1);return}
    setComparison(undefined)
    await run(async signal=>{
      const assumptions={...budgetPayload(),season:{name:setup.season,starts_on:setup.starts,ends_on:setup.ends},
        available_land:setup.land?{amount:setup.land,unit:setup.areaUnit}:null,candidates:rows.map(toCandidate),sensitivity:risk}
      const data=await send<Comparison>('/crop-profitability',{...assumptions,...ownership()},signal)
      if(!signal.aborted) {
        setComparison(data);setStep(2)
        setComparisonDraft({cultivation:assumptions,...(scope?{cultivation_budget_source:budgetSource}:{})})
      }
    })
  }
  async function ask(event:FormEvent) {
    event.preventDefault()
    setAnswer(undefined)
    await run(async signal=>{
      const assumptions={...budgetPayload(),crop:questionCrop,question,
        options:activity===''?[]:[{activity,cost_inr:activityValues.cost||null,resources:resourcePayload(activityValues.resources)}]}
      const data=await send<BudgetAnswer>('/budget-aware',{...assumptions,...ownership()},signal)
      if(!signal.aborted){setAnswer(data);setAnswerDraft({budget:assumptions,...(scope?{budget_question_source:budgetSource}:{})})}
    })
  }

  function scopeFields() {
    return <>
      {scope&&<fieldset className="cultivation-fields"><legend>Selected farm context</legend>
        <Choice label="Current crop cycle" value={cycle} placeholder="Use plot only"
          options={Object.fromEntries(current.map(item=>[item.id,item.crop+' · '+item.sowing_date]))}
          change={id=>{
            setCycle(id);setContext(undefined)
            if(!id)setBudgetSource('manual')
            const crop=current.find(item=>item.id===id)?.crop
            if(crop&&crop in crops)setQuestionCrop(crop as Crop)
          }}/>
        {historical.length>0&&<details><summary>Select up to three past crop cycles for reference</summary>
          {historical.map(item=><label className="cultivation-checkbox" key={item.id}>
            <input type="checkbox" checked={history.includes(item.id)} disabled={!history.includes(item.id)&&history.length===3}
              onChange={event=>{setContext(undefined);setHistory(old=>event.target.checked?[...old,item.id]:old.filter(key=>key!==item.id))}}/>
            {item.crop} · {item.sowing_date} · {item.status}</label>)}
        </details>}
        <button type="button" disabled={busy} onClick={readContext}>Review selected recorded balances</button>
      </fieldset>}
      {context&&<RecordedContext context={context}/>}
      <div className="cultivation-fields">
        <label>Study state (optional)<input maxLength={80} readOnly={!!scope?.state} value={setup.state}
          onChange={event=>setting('state',event.target.value)}/></label>
        {scope&&cycle&&<Choice label="Budget to use" value={budgetSource}
          options={{manual:'Enter an assumed amount',remaining_cycle:'Use the current cycle’s remaining budget'}}
          change={value=>setBudgetSource(value as typeof budgetSource)}/>}
        {budgetSource==='manual'&&<Numeric label="Available investment budget (₹)" value={setup.budget} change={value=>setting('budget',value)}/>}
      </div>
      <Resources legend="Resources available for this plan" values={limits} change={setLimits}/>
      <p>Leave a value blank if you do not know it. Enter 0 explicitly when none is needed or available.</p>
    </>
  }

  return <dialog ref={dialog} className="cultivation-dialog selling-planner" aria-labelledby="cultivation-title" onClose={close}>
    <header className="planner-header"><h2 id="cultivation-title">{t('Crop and budget planner')}</h2>
      <button type="button" onClick={()=>dialog.current?.close()}>Close crop and budget planner</button></header>
    <p>{scope?'Uses only the farm context you select.':'Manual mode uses the land, costs and resources you enter.'} Planning results are unsaved.</p>
    <div className="planner-actions" aria-label="Planning workflow">
      <button type="button" aria-pressed={mode==='crops'} disabled={busy} onClick={()=>{setError('');setMode('crops')}}>Compare crops</button>
      <button type="button" aria-pressed={mode==='question'} disabled={busy} onClick={()=>{setError('');setMode('question')}}>Ask a budget question</button>
    </div>
    <div className="cultivation-enter" key={mode+'-'+step}>
      <h3 ref={heading} tabIndex={-1}>{mode==='crops'?steps[step]:answer?'Review budget and evidence':'Ask about a crop activity'}</h3>
      {mode==='crops'&&<>
        <ol className="farm-steps" aria-label="Crop planning steps">{steps.map((label,index)=><li key={label}
          aria-current={step===index?'step':undefined}>{label}</li>)}</ol>
        {step<2?<form onSubmit={event=>void calculate(event)}>
          <fieldset disabled={busy} className="cultivation-unframed">
            <legend className="sr-only">{steps[step]}</legend>
            {step===0?<><div className="cultivation-fields">
              <Choice label="Cultivation season" value={setup.season} options={seasonNames} change={value=>setting('season',value)}/>
              <label>Season starts<input type="date" required value={setup.starts} onChange={event=>setting('starts',event.target.value)}/></label>
              <label>Season ends<input type="date" required min={setup.starts} value={setup.ends} onChange={event=>setting('ends',event.target.value)}/></label>
              <Numeric label={scope?'Set a lower land limit (optional)':'Available land'} value={setup.land} change={value=>setting('land',value)}/>
              <Choice label="Available land unit" value={setup.areaUnit} options={areaUnits} change={value=>setting('areaUnit',value)}/>
            </div>{scopeFields()}</>:<>
              <p>Each crop option uses its own land and costs. Enter expected quantities for that entire area.</p>
              {rows.map((row,index)=><CandidateFields key={row.id} row={row} index={index}
                change={patch=>setRows(old=>old.map(item=>item.id===row.id?{...item,...patch}:item))}
                remove={rows.length>1?()=>setRows(old=>old.filter(item=>item.id!==row.id)):undefined}/>)}
              {rows.length<5&&<button type="button" onClick={()=>{const key=counter.current++;setRows(old=>[...old,newCandidate(key)])}}>Add another crop option</button>}
              <details><summary>Adjust changes to compare</summary>
                <div className="cultivation-fields">{Object.entries(sensitivities).map(([key,[label]])=>
                  <Numeric key={key} label={label} value={risk[key]} required max="100"
                    change={value=>setRisk(old=>({...old,[key]:value}))}/>)}</div>
              </details>
            </>}
          </fieldset>
          <div className="planner-actions">
            {step>0&&<button type="button" disabled={busy} onClick={()=>{setError('');setStep(0)}}>Back to season and limits</button>}
            <button type="submit" disabled={busy}>{step===0?'Continue to crop assumptions':'Calculate crop comparison'}</button>
          </div>
        </form>:comparison&&<>
          <button type="button" onClick={()=>setStep(1)}>Edit crop assumptions</button>
          <ComparisonResults result={comparison}/>
          {comparisonDraft&&<FarmReviewHandoff scope={reviewScope} draft={comparisonDraft}/>}
        </>}
      </>}
      {mode==='question'&&<form onSubmit={event=>void ask(event)}>
        <fieldset disabled={busy} className="cultivation-unframed"><legend className="sr-only">Budget question inputs</legend>
          <div className="cultivation-fields">
            <label>Question about cultivation or resources<textarea required maxLength={360} minLength={5} value={question}
              onChange={event=>setQuestion(event.target.value)}/></label>
            <Choice label="Question crop" value={questionCrop} options={crops} change={value=>setQuestionCrop(value as Crop)}/>
          </div>
          {scopeFields()}
          <Choice label="Research comparison to check (optional)" value={activity} options={activities}
            placeholder="Look for reviewed references" change={value=>{setActivity(value as Activity|'');setActivityValues(blankActivity())}}/>
          {activity!==''&&<>
            <Numeric label="Assumed total activity cost (₹)" value={activityValues.cost}
              change={cost=>setActivityValues(old=>({...old,cost}))}/>
            <Resources legend="Resources needed by this activity" values={activityValues.resources}
              change={resources=>setActivityValues(old=>({...old,resources}))}/>
          </>}
        </fieldset>
        <button type="submit" disabled={busy}>Check budget and evidence</button>
      </form>}
      {busy&&<Loading message="Checking the entered assumptions and reviewed sources…"/>}
      {error&&<p role="alert">{error}</p>}
      {mode==='question'&&answer&&<>
        <BudgetResults result={answer}/>
        {answerDraft&&<FarmReviewHandoff scope={reviewScope} draft={answerDraft}/>}
      </>}
    </div>
  </dialog>
}
