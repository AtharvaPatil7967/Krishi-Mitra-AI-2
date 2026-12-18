import '../workspace.css'
import { useEffect, useRef, useState, type FormEvent } from 'react'
import { requestJson } from '../services/request'
import Link from './SourceLink'

type Citation = {
  title: string; url: string; section: string; passage_id: string; authors: string[]
  published_on: string | null; publisher: string; verified_at: string; license: string; rights: string[]
}
type Passage = { text: string; crop: string; topic: string; geography: string; citation: Citation }
type Scheme = {
  code: string; title: string; geography: string; purpose: string; department: string
  benefits: string | null; documents: string | null; eligibility: string | null
  application: string | null; url: string; application_url: string; verified_on: string; review_due: boolean
}
type Results<T> = { items: T[]; warnings: string[] }
function useLookup<T>(key: 'passages' | 'schemes') {
  const [results, setResults] = useState<Results<T> | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const active = useRef<AbortController | null>(null)
  useEffect(() => () => active.current?.abort(), [])

  function clear() {
    active.current?.abort()
    active.current = null
    setLoading(false)
    setResults(null)
    setError('')
  }

  async function run(path: string, params: URLSearchParams) {
    if (active.current) return
    const controller = new AbortController()
    active.current = controller
    const { signal } = controller
    setLoading(true); setError(''); setResults(null)
    try {
      const body = await requestJson<Partial<Record<typeof key, T[]>> & { warnings: string[] }>('/api/v1/' + path + '?' + params, { signal, label: 'Search' })
      if (!Array.isArray(body[key]) || !Array.isArray(body.warnings)) throw new Error('Unexpected search response. Please retry.')
      if (!signal.aborted) setResults({ items: body[key], warnings: body.warnings })
    } catch (err) {
      if (!signal.aborted) setError(err instanceof Error ? err.message : 'Search unavailable. Please retry.')
    } finally {
      if (active.current === controller) { active.current = null; setLoading(false) }
    }
  }
  return { results, loading, error, run, clear }
}
export default function KnowledgePanel() {
  const knowledge = useLookup<Passage>('passages'), schemes = useLookup<Scheme>('schemes')
  const [question, setQuestion] = useState(''), [crop, setCrop] = useState(''), [topic, setTopic] = useState('')
  const [scheme, setScheme] = useState(''), [state, setState] = useState('')
  function lookup(e: FormEvent) {
    e.preventDefault()
    const params = new URLSearchParams({ q: question.trim(), limit: '3' })
    if (crop) params.set('crop', crop)
    if (topic) params.set('topic', topic)
    void knowledge.run('knowledge/search', params)
  }
  return <section id="knowledge" className="weather-panel selling-panel" aria-labelledby="knowledge-title">
    <h2 id="knowledge-title">Agricultural knowledge and government schemes</h2>
    <h3>Search crop research</h3><p>Read English passages from published Indian horticulture studies. Each result shows where the study took place and links to its source. A passage may be related to your question without answering it directly.</p>
    <form className="weather-form" onSubmit={lookup} onChange={knowledge.clear}>
      <label>Agricultural question<input value={question} onChange={e => setQuestion(e.target.value)} maxLength={1000} required placeholder="How did straw mulch affect potato irrigation?" /></label>
      <label>Research crop<select value={crop} onChange={e=>setCrop(e.target.value)}><option value="">All crops</option>{['tomato','potato','onion','cabbage','brinjal'].map(c=><option key={c}>{c}</option>)}</select></label>
      <label>Research topic<select value={topic} onChange={e=>setTopic(e.target.value)}><option value="">All topics</option>{['irrigation','soil nutrition','disease resistance','protected cultivation'].map(t=><option key={t}>{t}</option>)}</select></label>
      <button disabled={knowledge.loading || !question.trim()}>{knowledge.loading?'Searching research…':knowledge.error?'Retry research search':'Search research'}</button>
    </form>
    {knowledge.loading && <p role="status">Searching reviewed research…</p>}
    {knowledge.error && <p role="alert">{knowledge.error}</p>}
    <div aria-live="polite">{knowledge.results?.warnings.map(w=><p key={w}>{w}</p>)}</div>
    {knowledge.results?.items.map(({citation:c,...p})=><div className="selling-card knowledge-result" key={c.passage_id}>
      <h4><Link url={c.url}>{c.title}</Link></h4><p>{p.crop} · {p.geography} · {p.topic}</p>
      <blockquote>{p.text}</blockquote><p>{c.authors.join(', ')} · {c.publisher} · {c.published_on || 'Publication date unknown'}</p>
      <small>{c.section} excerpt · Checked {c.verified_at.slice(0,10)} · {c.rights.filter(r=>!r.startsWith('http')).join(' ')} · <Link url={c.license}>CC BY-SA 4.0</Link></small>
    </div>)}
    <h3>Government scheme directory</h3><p>Look up central and Maharashtra references. Check application windows and requirements on the official portal.</p>
    <form className="weather-form" onChange={schemes.clear} onSubmit={e=>{e.preventDefault();const params = new URLSearchParams({q:scheme.trim()}); if (state) params.set('state_id',state); void schemes.run('schemes',params)}}>
      <label>Scheme name or purpose<input value={scheme} onChange={e=>setScheme(e.target.value)} maxLength={1000} placeholder="PM-KISAN or micro-irrigation" /></label>
      <label>Scheme geography<select value={state} onChange={e=>setState(e.target.value)}><option value="">All reviewed locations</option><option value="Maharashtra">Maharashtra</option></select></label>
      <button disabled={schemes.loading}>{schemes.loading?'Searching schemes…':schemes.error?'Retry scheme search':'Find schemes'}</button>
    </form>
    {schemes.loading && <p role="status">Searching reviewed schemes…</p>}
    {schemes.error && <p role="alert">{schemes.error}</p>}
    <div aria-live="polite">{schemes.results?.warnings.map(w=><p key={w}>{w}</p>)}{schemes.results?.items.length===0 && <p>No matching reviewed scheme.</p>}</div>
    {schemes.results?.items.map(s=><details className="selling-card knowledge-result" key={s.code}>
      <summary>{s.title}</summary><p>{s.department} · {s.geography} · Verified {s.verified_on}</p>
      <p>{s.purpose}</p><dl>{Object.entries({Benefits:s.benefits,Eligibility:s.eligibility,'Required documents':s.documents,'How to apply':s.application}).map(([label,value])=><div key={label}><dt>{label}</dt><dd>{value || 'Check the official portal for current details.'}</dd></div>)}</dl>
      <p>Application window unverified.{s.review_due && ' Source review is due.'}</p>
      <Link url={s.url}>Official scheme information</Link> · <Link url={s.application_url}>Application portal</Link>
    </details>)}
  </section>
}
