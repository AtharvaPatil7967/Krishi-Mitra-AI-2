import '../workspace.css'
import { useEffect, useRef, useState, type FormEvent } from 'react'
import { ApiError, requestJson } from '../services/request'
import SourceLink from './SourceLink'
import EnvironmentEntry from './EnvironmentEntry'
import VoiceInput from './VoiceInput'
import { useLocale } from '../locales'
import { useFarmExperience } from '../services/farmExperience'
import FarmReviewHandoff from './FarmReviewHandoff'

type Citation = { title: string; url: string; verified_at: string; published_on?: string; passage_id?: string; section?: string; publisher?: string; page?: number | null; authors?: string[]; license?: string; rights?: string[] }
type Source = { source_url: string; observed_on?: string; collected_at: string; freshness: string }
type Evidence = { title: string; text: string; kind: string; citations: Citation[]; sources: Source[] }
type Trace = { tool: string; status: string; detail: string; cards: Evidence[] }
type FarmContext = { crop: string; state?: string }
type Reply = { composition_origin?: 'local_tools' | 'mock_transport' | 'hosted_selection'; answer: string; status: string; mode: string; conversation_id: string; session_token: string; tools: Trace[]; warnings: string[] }
type Entry = { id: number; question: string; farmContext?: FarmContext; reply?: Reply; error?: string }
const examples = ['Show me the tomato price in Pune', 'Tell me about potato irrigation', 'Which government schemes can I apply for?']
const labels: Record<string,string> = {market:'Mandi prices',forecast:'Historical replay',risk:'Crop exposure',knowledge:'Crop research',selling:'Selling simulator',weather:'Weather',schemes:'Scheme directory',disease:'Leaf screening'}
const states: Record<string,string> = {ok:'Evidence found',no_evidence:'Insufficient evidence',clarification:'Details needed',unavailable:'Unavailable',error:'Service error'}
function ToolCard({tool}:{tool:Trace}) {
  return <div className="chat-tool"><p><strong>{labels[tool.tool]}</strong> · {states[tool.status]}</p>
    {tool.cards.map((c,i)=><div className="chat-evidence" key={i}><small>{c.kind}</small><h4>{c.title}</h4><p>{c.text}</p>
      {c.citations.map((s,j)=><div key={j}>
        <p><SourceLink url={s.url}>{s.title}</SourceLink>{s.publisher && ` · ${s.publisher}`}{s.published_on && ` · ${s.published_on}`}</p>
        <details><summary>Citation details</summary>
          <p>{s.section && `${s.section} · `}{s.page != null && `Page ${s.page} · `}Reviewed {s.verified_at.slice(0,10)}</p>
          {s.authors && <p>{s.authors.join(', ')}. {s.rights?.filter(r=>!r.startsWith('http')).join(' ')} {s.license && <SourceLink url={s.license}>Source license</SourceLink>}</p>}
        </details>
      </div>)}
      {c.sources.map((s,j)=><p key={j}><SourceLink url={s.source_url}>Data source</SourceLink> · Retrieved {s.collected_at.slice(0,10)} · {s.freshness} at lookup</p>)}
      {tool.tool==='disease' && <a href="#disease">Open leaf image screening</a>}
    </div>)}</div>
}
export default function AssistantPanel({screening,clearScreening}:{screening:import('./DiseasePanel').SharedScreening | null;clearScreening:()=>void}) {
  const {t,locale}=useLocale()
  const farm=useFarmExperience()
  const [entries,setEntries]=useState<Entry[]>([]), [message,setMessage]=useState(''), [busy,setBusy]=useState(false)
  const [contextCrop, setContextCrop] = useState('')
  const [contextState, setContextState] = useState('')
  const log=useRef<HTMLDivElement>(null)
  useEffect(()=>{if(log.current)log.current.scrollTop=log.current.scrollHeight},[entries,busy])
  const session=useRef<{conversation_id:string;session_token:string} | null>(null)
  const input=useRef<HTMLInputElement>(null), active=useRef<AbortController | null>(null), next=useRef(0)
  useEffect(()=>()=>active.current?.abort(),[])
  useEffect(()=>{if(screening){setMessage('Explain my shared screening result.');input.current?.focus()}},[screening])
  async function send(question:string, retry?:number) {
    if(active.current || busy || !question.trim())return
    const id=retry ?? ++next.current
    const farmContext = screening ? undefined : retry
      ? entries.find(entry => entry.id === retry)?.farmContext
      : contextCrop ? { crop: contextCrop, ...(contextState ? { state: contextState } : {}) } : undefined
    const control=new AbortController();active.current=control
    setBusy(true);setMessage('')
    if (farmContext) { setContextCrop(''); setContextState('') }
    setEntries(old=>[...old.filter(e=>e.id!==id),{id,question,farmContext}].slice(-12))
    try {
      const reply = await requestJson<Reply>('/api/v1/assistant/chat', {
        signal: control.signal, timeout: 65000, label: 'Assistant',
        body: { message: question, ...session.current, ...(screening ? { screening } : {}), ...(farmContext ? { farm_context: farmContext } : {}) },
      })
      if(!Array.isArray(reply.tools)||!reply.conversation_id||!reply.session_token||typeof reply.answer!=='string')throw new Error('Unexpected assistant response.')
      if(active.current!==control)return
      session.current={conversation_id:reply.conversation_id,session_token:reply.session_token}
      if(screening)clearScreening()
      setEntries(old=>old.map(e=>e.id===id?{...e,reply}:e))
    } catch(err) {
      if(active.current===control && !control.signal.aborted)setEntries(old=>old.map(e=>e.id===id?{...e,error: err instanceof ApiError && err.status === 404 ? 'This conversation expired. Start a new conversation.' : err instanceof Error ? err.message : 'Assistant unavailable.'}:e))
    } finally {
      if(active.current===control && !control.signal.aborted){active.current=null;setBusy(false)}
    }
  }
  function cancelTurn() {
    const control = active.current
    if (!control) return
    active.current = null
    control.abort()
    setBusy(false)
    setEntries(old => old.map((entry, index) => index === old.length - 1 && !entry.reply
      ? { ...entry, error: 'Request cancelled.' } : entry))
  }
  async function reset() {
    if (active.current) return
    const previous=session.current
    session.current=null;clearScreening();setEntries([]);setMessage('');setContextCrop('');setContextState('');input.current?.focus()
    if(previous){
      const controller = new AbortController()
      active.current = controller
      setBusy(true)
      // Discard the local capability immediately. Server expiration also covers offline resets.
      const refreshed = await requestJson<Reply>('/api/v1/assistant/chat', {
        signal: controller.signal, timeout: 5000, label: 'Assistant', body: { ...previous, message: 'New conversation', reset: true },
      }).catch(() => null)
      if (controller.signal.aborted) return
      active.current = null
      if(refreshed?.session_token)session.current={conversation_id:refreshed.conversation_id,session_token:refreshed.session_token}
      setBusy(false)
    }
  }
  function submit(e:FormEvent){e.preventDefault();void send(message.trim())}
  return <section id="assistant" className="weather-panel assistant-panel" aria-labelledby="assistant-title">
    <div className="chat-header"><div><h2 id="assistant-title">{t('Conversation')}</h2><p>Ask in English about a crop, mandi, forecast or scheme. The assistant checks connected local tools. Hindi, Marathi and mixed-language answers have yet to be verified.</p>{locale!=='en-IN'&&<p>{t('Regional-language agricultural answers are unavailable. Questions and evidence are supported in English.')}</p>}</div>
      <button type="button" className="retry" disabled={busy || !entries.length} onClick={()=>void reset()}>{t('New conversation')}</button></div>
    <div className="workspace-actions">
      <FarmReviewHandoff draft={{}} label="Open Farm Action Center"/>
      {farm.selection?.cycleId&&farm.overview&&<button type="button" onClick={()=>farm.open('review')}>{t('Review selected crop cycle')}</button>}
    </div>
    <EnvironmentEntry label="Open Environmental Action Center" start="review"/>
    <VoiceInput/>
    {!entries.length && <div className="chat-examples">{examples.map(q=><button type="button" key={q} onClick={()=>{setMessage(q);input.current?.focus()}}>{q}</button>)}</div>}
    <div ref={log} className="chat-log" role="log" tabIndex={entries.length ? 0 : undefined} aria-label="Assistant conversation" aria-live="polite">{entries.map(e=><div key={e.id}>
      <div className="chat-question"><small>You</small><p>{e.question}</p></div>
      {e.reply && <div className="chat-reply"><small>{e.reply.composition_origin==='mock_transport'?'Test fixture · selected evidence':e.reply.mode==='hosted_extractive'?'Hosted model · selected evidence':'Tool-assisted response'}</small>
        {e.reply.status!=='answered' && <strong className="chat-outcome">{t(e.reply.status==='clarification'?'Details needed':'Insufficient evidence')}</strong>}
        <p lang="en-IN">{e.reply.answer}</p>{e.reply.tools.map((t,i)=><ToolCard tool={t} key={i}/>)}{e.reply.warnings.map(w=><p key={w}>{w}</p>)}</div>}
      {e.error && <div role="alert"><p>{e.error}</p><button disabled={busy} onClick={()=>void send(e.question,e.id)}>{t('Retry question')}</button></div>}
    </div>)}{busy && <p role="status">{t('Checking agricultural services…')}</p>}</div>
    {screening && <p>Screening result attached without the image. <button type="button" onClick={clearScreening}>Remove result</button></p>}
    {!screening && <details>
      <summary>Crop research context</summary>
      <p>Use your crop and optional state for this question. These choices are used locally.</p>
      <label>Research crop <select value={contextCrop} disabled={busy} onChange={event => setContextCrop(event.target.value)}>
        <option value="">Choose a crop</option>
        {['tomato','potato','onion','cabbage','brinjal'].map(crop => <option key={crop} value={crop}>{crop}</option>)}
      </select></label>
      <label>Research state <select value={contextState} disabled={busy || !contextCrop} onChange={event => setContextState(event.target.value)}>
        <option value="">Any reviewed study location</option>
        {['Chhattisgarh','Maharashtra','Meghalaya','Punjab','Rajasthan'].map(state => <option key={state}>{state}</option>)}
      </select></label>
    </details>}
    <form className="chat-form" onSubmit={submit}><label htmlFor="assistant-message">{t('Your question')}</label><div><input ref={input} id="assistant-message" value={message} maxLength={4000}
      onChange={e=>setMessage(e.target.value)} autoComplete="off" placeholder={t('Ask about your crop or mandi')}/><button type="submit" disabled={busy||!message.trim()}>{t('Send')}</button>{busy && entries.length > 0 && <button type="button" onClick={cancelTurn}>{t('Cancel request')}</button>}</div></form>
  </section>
}
