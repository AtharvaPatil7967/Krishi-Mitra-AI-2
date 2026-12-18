import React, { useState } from 'react'
import { createRoot } from 'react-dom/client'

type Cell = string | number | null
type Grid = { title: string; columns: string[]; rows: Cell[][]; source: string }
type Metric = { metric_id: string; name: string; scope: string; context: string; value: number | null; unit: string; status: string; n: number | null; numerator: number | null; denominator: number | null; source: string }
type Source = { identifier: string; date: string; dataset: string; category: string; model: string; sha256: string }
type Section = { name: string; notes: string; failure: string | null; metrics: Metric[]; tables: Grid[]; evidence: Record<string,Source> }
type Snapshot = { run_id: string; captured_at: string; git_revision: string | null; versions: Record<string,string>; generated_with?: Record<string,string> | null; inherited_from?: string | null; readiness: Record<string,string>; sections: Section[] }
const snap: Snapshot = JSON.parse(document.getElementById('evidence')!.textContent!)
const fmt = (v: Cell) => typeof v === 'number' ? v.toLocaleString('en-IN', {maximumFractionDigits: 4}) : v ?? 'Unavailable'
const display = (m: Metric) => m.value === null ? m.status.toUpperCase() : m.unit === 'fraction' ? (100*m.value).toFixed(2)+'%' : fmt(m.value)+(m.unit==='count'?'':' '+m.unit)
function Table({grid, limit=12}: {grid: Grid; limit?: number}) {
  const [page,setPage]=useState(0)
  const pages=Math.max(1,Math.ceil(grid.rows.length/limit))
  return <article className="table-card"><h3>{grid.title}</h3><div className="scroll"><table><thead><tr>{grid.columns.map((v,i)=><th key={i}>{v}</th>)}</tr></thead><tbody>{grid.rows.slice(page*limit,(page+1)*limit).map((r,i)=><tr key={i}>{r.map((v,j)=><td key={j}>{typeof v==='string' && /^https:\/\//.test(v) ? <a href={v} target="_blank" rel="noopener noreferrer">{new URL(v).hostname}</a>:fmt(v)}</td>)}</tr>)}</tbody></table></div><footer><span>{grid.rows.length} rows · {grid.source}</span>{pages>1&&<div><button disabled={!page} aria-label={'Previous '+grid.title} onClick={()=>setPage(page-1)}>‹</button> {page+1} / {pages} <button disabled={page+1>=pages} aria-label={'Next '+grid.title} onClick={()=>setPage(page+1)}>›</button></div>}</footer></article>
}
function Cards({items}:{items:Metric[]}) {
  return <div className="cards">{items.map(m=><div className="card" key={m.metric_id}><small>{m.scope}</small><strong>{display(m)}</strong><b>{m.name}</b><span>{m.context} {m.denominator ? m.numerator+' / '+m.denominator : m.n ? 'n = '+m.n : ''}</span></div>)}</div>
}
function Bars({title,values,unit}:{title:string;values:[string,number][];unit:string}) {
  const max=Math.max(...values.map(r=>r[1]),1)
  return <article className="chart"><h3>{title}</h3>{values.map(([label,value])=><div className="bar" key={label}><span>{label}</span><svg viewBox="0 0 100 8" preserveAspectRatio="none" aria-hidden="true"><rect width={100*value/max} height="8" rx="1" fill="currentColor"/></svg><b>{fmt(value)} {unit}</b></div>)}</article>
}
function Forecast({s}:{s:Section}) {
  const table=(name:string)=>s.tables.find(t=>t.title===name)!
  const gates=table('Replay eligibility').rows
  const names=Array.from(new Set(gates.map(r=>String(r[0]))))
  const [series,setSeries]=useState(names[0]);const [h,setH]=useState(1)
  const match=(r:Cell[])=>r[0]===series && r[1]===h
  const points=table('Dated predictions').rows.filter(match)
  const methods=table('Method comparison').rows
  const values=points.flatMap(r=>[Number(r[4]),Number(r[5])])
  const min=Math.min(...values),max=Math.max(...values)
  const dateX=(v:Cell)=>Date.parse(String(v))
  const start=dateX(points[0][3]),end=dateX(points[points.length-1][3])
  const coords=(col:number)=>points.map(r=>[(dateX(r[3])-start)*600/Math.max(1,end-start),105-(Number(r[col])-min)*100/Math.max(1,max-min)].join(',')).join(' ')
  const gate=gates.find(match)!
  return <><div className="filters"><label>Exact series<select value={series} onChange={e=>setSeries(e.target.value)}>{names.map(n=><option key={n}>{n}</option>)}</select></label>
    <label>Calendar horizon<select value={h} onChange={e=>setH(Number(e.target.value))}>{[1,3,7,14].map(n=><option value={n} key={n}>{n} days</option>)}</select></label></div>
    <article className="chart"><h3>Actual and predicted modal price</h3><p>{String(gate[2])} · {String(gate[3])} · {points.length} dated targets · INR/quintal</p><div className="legend">● Actual <b>● Predicted</b></div><div className="axis">{fmt(max)}</div>
    <svg role="img" aria-label="Historical price comparison" viewBox="-3 0 606 112" preserveAspectRatio="none" className="trace">
    <path d="M0 5H600M0 55H600M0 105H600" stroke="#dce4df" fill="none"/>{[4,5].map(col=><polyline key={col} data-series={col===4?'actual':'predicted'} fill="none" stroke={col===4?'#186954':'#b46c21'} strokeWidth="2" vectorEffect="non-scaling-stroke" points={coords(col)}/>)}</svg>
    <div className="axis">{fmt(min)}</div><div className="ends"><span>{points[0][3]}</span><span>{points[points.length-1][3]}</span></div></article>
    <Bars title="Method comparison · held-out MAE" unit="₹/q" values={methods.filter(match).map(r=>[String(r[2]),Number(r[4])])}/>
    <Bars title="Selected method error by horizon" unit="₹/q" values={gates.filter(g=>g[0]===series).map(g=>{
      const row=methods.find(r=>r[0]===series && r[1]===g[1] && r[2]===g[2])!
      return [g[1]+' days',Number(row[4])]
    })}/><Table grid={{...table('Method comparison'),rows:methods.filter(match)}}/><Table key={series+h} grid={{...table('Dated predictions'),rows:points}}/><Table grid={table('Replay eligibility')}/></>
}
function HistoricalRange({grid}:{grid:Grid}) {
  if (grid.rows.length<2) return null
  const rows=grid.rows
  const start=Date.parse(String(rows[0][2])), end=Date.parse(String(rows.at(-1)![2]))
  const low=Math.min(...rows.flatMap(row=>[Number(row[3]),Number(row[5])]))
  const high=Math.max(...rows.flatMap(row=>[Number(row[3]),Number(row[6])]))
  const coords=(column:number,entries:Cell[][]=rows)=>entries.map(row=>{
    const x=(Date.parse(String(row[2]))-start)*600/Math.max(1,end-start)
    const y=105-(Number(row[column])-low)*100/Math.max(1,high-low)
    return x+','+y
  }).join(' ')
  return <article className="chart"><h3>Historical prediction range</h3>
    <p>{rows[0][0]} · {rows.length} archived targets · INR per quintal</p>
    <p>Shaded range · Solid recorded price · Dashed prediction</p>
    <svg role="img" aria-label="Recorded prices and historical predictions within a shaded research interval. Exact values follow in the table." viewBox="-3 0 606 112" className="trace">
      <polygon points={coords(6)+' '+coords(5,[...rows].reverse())} fill="#dce8dc" stroke="#849d86"/>
      <polyline points={coords(3)} stroke="#186954" strokeWidth="2" fill="none"/>
      <polyline points={coords(4)} stroke="#a86527" strokeWidth="2" fill="none" strokeDasharray="4 3"/>
    </svg>
    <p>{rows[0][2]} to {rows.at(-1)![2]} · {fmt(low)} to {fmt(high)} INR per quintal</p>
  </article>
}
function Overview(){
  const metrics=snap.sections.flatMap(s=>s.metrics)
  const picks=['observations','accuracy','routing']
  return <><div className="status">{Object.entries(snap.readiness).map(([k,v])=><div key={k}><small>{k}</small><b>{v}</b></div>)}</div><h2>Measured evidence</h2><Cards items={metrics.filter(m=>picks.includes(m.name))}/>
    <article className="table-card"><h3>Snapshot coverage</h3><div className="scroll" tabIndex={0} role="region" aria-label="Snapshot coverage"><table><thead><tr><th>Module</th><th>Verification</th><th>Typed metrics</th><th>Tables</th><th>Table rows</th></tr></thead><tbody>{snap.sections.map(s=><tr key={s.name}><td>{s.name}</td><td>{s.failure ?? (s.metrics.length || s.tables.length ? 'Evidence captured' : 'No metrics or tables')}</td><td>{s.metrics.length}</td><td>{s.tables.length}</td><td>{s.tables.reduce((count, table) => count + table.rows.length, 0)}</td></tr>)}</tbody></table></div></article>
    <p className="note">Research screening only. Historical price replay, curated retrieval and deterministic rule checks each use different evidence. Hosted assistant evaluation remains outstanding.</p></>
}
function ReleaseComparison({grid}:{grid:Grid}){
  const [metric,choose]=useState(0)
  const [label,prior,current,target]=grid.rows[metric]
  return <div className="release-view">
    <div className="decision"><strong>Local research only</strong><span>Supervised synthetic demo · External release blocked</span></div>
    <div className="switch" role="group" aria-label="Readiness timing">
      {grid.rows.map(([name],i)=><button type="button" key={i} aria-pressed={i===metric} onClick={()=>choose(i)}>{name}</button>)}
    </div>
    <div aria-live="polite" aria-atomic="true">
      <Bars key={metric} title={String(label)+' · median time'} unit="ms" values={[
        ['K.5C rerun',Number(prior)],['K.6',Number(current)],['Target',Number(target)]
      ]}/>
    </div>
  </div>
}
function ResourceSummary({s}:{s:Section}){
  const [used,setUsed]=useState(false)
  const disks=s.tables.find(t=>t.title==='Drive capacity')!.rows
  const highlights=s.tables.find(t=>t.title==='Workstation summary')!.rows
  const metric=used?'Used':'Free'
  return <section className="resources" aria-label="Recorded local capacities">
    <div className="resource-highlights">
      {highlights.map(([label,value,note])=><article key={String(label)}>
        <span>{label}</span><strong>{value}</strong><small>{note}</small>
      </article>)}
    </div>
    <div className="switch" role="group" aria-label="Capacity comparison">
      <button type="button" aria-pressed={!used} onClick={()=>setUsed(false)}>Free space</button>
      <button type="button" aria-pressed={used} onClick={()=>setUsed(true)}>Used space</button>
    </div>
    <div aria-live="polite" aria-atomic="true">
      <Bars key={metric} title={metric+' space by drive'} unit="GiB"
        values={disks.map(row=>[String(row[0]),Number(row[used?1:2])])}/>
    </div>
  </section>
}
function priority(name:string){
  return name==='Resources'?2:name==='Release review'?1:0
}
function Detail({s}:{s:Section}){
  if(s.failure) return <p role="alert">Failed verification · {s.failure}</p>
  return <><p className="note">{s.notes}</p>{s.name==='Forecasting'?<Forecast s={s}/>:<>
    {s.name==='Disease screening'&&<Bars title="Forced-classifier accuracy by test population" unit="%" values={s.metrics.filter(m=>m.name==='accuracy').map(m=>[m.scope,Number(m.value)*100])}/>}
    {s.name==='Reliability'&&<Bars title="Historical warm median latency" unit="ms" values={s.metrics.filter(m=>m.name==='median latency').map(m=>[m.context,Number(m.value)])}/>}
    {s.name==='Resources'&&<ResourceSummary s={s}/>}
    {s.name==='Release review'&&<ReleaseComparison grid={s.tables.find(t=>t.title==='Matched mobile medians')!}/>}
    <Cards items={s.metrics}/>{s.tables.map(t=>t.title==='Private historical range demonstration'
      ? <React.Fragment key={t.title}><HistoricalRange grid={t}/><Table grid={t}/></React.Fragment>
      : <Table key={t.title} grid={t}/>)}</>}
    <details><summary>Sources and reproducibility</summary>{Object.values(s.evidence).map(e=><p key={e.identifier}><b>{e.dataset}</b><br/>{e.identifier} · {e.date} · {e.model}<br/><code>SHA-256 {e.sha256}</code></p>)}</details></>
}
function App(){
  const [active,setActive]=useState('Overview')
  const section=snap.sections.find(s=>s.name===active)
  return <><header><div className="brand">Krishi Mitra <span>AI</span></div><span>Operator workspace</span></header><div className="shell"><aside><small>Evaluation report</small><nav aria-label="Report sections">{['Overview',...snap.sections.map(s=>s.name).sort((a,b)=>priority(b)-priority(a))].map(name=><button key={name} aria-current={name===active?'page':undefined} onClick={()=>{setActive(name);window.scrollTo(0,0)}}>{name}</button>)}</nav></aside><main><div className="date">Recorded snapshot · {snap.captured_at.slice(0,19).replace('T',' ')} UTC</div><h1>{active==='Overview'?'System evaluation':active}</h1>{section?<Detail key={active} s={section}/>:<Overview/>}<footer className="identity">Run {snap.run_id} · Revision {snap.git_revision??'unavailable'}<br/>Recorded evidence environment{snap.inherited_from ? ' (inherited from run '+snap.inherited_from+')' : ''} · {Object.entries(snap.versions).map(([k,v])=>k+' '+v).join(' · ')}<br/>Snapshot generation environment · {snap.generated_with ? Object.entries(snap.generated_with).map(([k,v])=>k+' '+v).join(' · ') : 'Not separately recorded'}<br/>Deployment candidate runtime is verified separately in the release rehearsal.</footer></main></div></>
}
createRoot(document.getElementById('root')!).render(<App/>)
