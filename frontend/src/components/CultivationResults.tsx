import { Metric,kilos,money,number,pct } from './financeForms'
import SourceLink from './SourceLink'
import { PriceSource } from './SellingPlannerResults'
import { crops,expenseLabels,resources,type BudgetAnswer,type Check,type Comparison,type Evidence,type Feasibility,
  type PlotContext,type Recorded } from './cultivationTypes'

const statusLabels:Record<Feasibility,string>={feasible:'Fits the entered limit',infeasible:'Exceeds the entered limit',
  insufficient_information:'More information needed'}
const checkLabels:Record<string,string>={...resources,land_m2:'Land (m²)',budget_inr:'Budget (₹)'}
const formatted=(value:string|null)=>value===null?'Unknown':number(value)
const productQty=(value:string|null)=>value===null?'Unavailable':kilos(value)
const scenarioLabels:Record<string,string>={base:'Base',lower_price:'Lower price',higher_price:'Higher price',lower_yield:'Lower yield',
  higher_yield:'Higher yield',higher_cultivation:'Higher cultivation costs',higher_transport:'Higher transport cost',
  higher_storage_loss:'More storage loss',combined_adverse:'Combined adverse case'}

function CitedStudies({items}:{items:Evidence[]}) {
  if(!items.length) return null
  return <details><summary>Read reviewed study excerpts and citations</summary>
    {items.map(item=><article key={item.citation.passage_id}>
      <h4>{item.citation.title}</h4>
      <p>{item.citation.publisher} · {item.citation.published_on??'Publication date unavailable'} · {item.geography}</p>
      <blockquote>{item.text}</blockquote>
      <p>{item.citation.section}{item.citation.page===null?'':' · Page '+item.citation.page} ·
        {' '}<SourceLink url={item.citation.url}>Publication</SourceLink> · <SourceLink url={item.citation.license}>License</SourceLink></p>
      <p>Source ID <code>{item.citation.source_id}</code></p>
    </article>)}
  </details>
}
function Constraints({items}:{items:Check[]}) {
  return <ul className="cultivation-constraints">{items.map(check=><li key={check.resource}>
    <strong>{checkLabels[check.resource]} · {statusLabels[check.status]}</strong>
    <span>Needs {formatted(check.required)} · Available {formatted(check.available)}</span>
  </li>)}</ul>
}
function ProfitChart({base,adverse}:{base:string|null;adverse:string|null|undefined}) {
  if(base===null||adverse==null) return null
  const values=[['Base',base],['Combined adverse case',adverse]]
  const scale=Math.max(1,...values.map(([,value])=>Math.abs(Number(value))))
  return <figure className="cultivation-profit-chart">
    <figcaption>Base and combined stress profit or loss</figcaption>
    {values.map(([label,value])=>{
      const positive=Number(value)>=0
      const width=100*Math.abs(Number(value))/scale
      return <div key={label}><span>{label} · {money(value)}</span>
        <svg aria-hidden="true" viewBox="0 0 200 10" preserveAspectRatio="none">
          <line x1="100" x2="100" y1="0" y2="10"/>
          <rect className={positive?'cultivation-positive':'cultivation-negative'}
            x={positive?100:100-width} y="2" width={width} height="6"/>
        </svg>
      </div>
    })}
  </figure>
}
function HistoricalLedger({entry}:{entry:Recorded}) {
  return <article>
    <h4>{crops[entry.crop]} · {entry.status} · Sown {entry.sowing_date}</h4>
    <dl className="replay-metrics">
      <Metric name="Recorded budget" value={money(entry.budget_inr)}/>
      <Metric name="Recorded spending" value={money(entry.expenditure_inr)}/>
      <Metric name="Remaining budget" value={money(entry.remaining_budget_inr)}/>
      <Metric name="Cultivation expenses" value={money(entry.cultivation_cost_inr)}/>
      <Metric name="Selling expenses" value={money(entry.selling_cost_inr)}/>
      <Metric name="Harvested" value={kilos(entry.harvested_kg)}/>
      <Metric name="Sold" value={kilos(entry.sold_kg)}/>
      <Metric name="Recorded gross sales" value={money(entry.gross_sales_inr)}/>
      <Metric name="Outstanding buyer payments" value={money(entry.outstanding_payments_inr)}/>
    </dl>
  </article>
}
export function RecordedContext({context}:{context:PlotContext}) {
  return <details><summary>Recorded plot and crop economics</summary>
    <p>{context.farm_name} · {context.plot_name} · {number(context.land_m2)} m² recorded,
      {' '}{number(context.uncommitted_land_m2)} m² available after recorded commitments.</p>
    <p>Overlapping crop cycles {context.overlapping_cycles} · {context.state??'State unavailable'}.</p>
    {context.soil&&<p>Recorded soil notes {context.soil}</p>}
    {context.irrigation&&<p>Recorded irrigation {context.irrigation}</p>}
    {context.current&&<HistoricalLedger entry={context.current}/>}
    {context.history.map(entry=><HistoricalLedger key={entry.cycle_id} entry={entry}/>)}
    <p>Prior earnings and outstanding buyer payments stay in the recorded context. Your scenario has its own estimates.</p>
  </details>
}
export function ComparisonResults({result}:{result:Comparison}) {
  return <div className="cultivation-result" aria-label="Crop profitability results">
    <p role="status">Comparison calculated. This scenario is unsaved.</p>
    <p>Financial rank uses estimated profit. Check the budget, resources and evidence separately.</p>
    {result.evidence_status==='unavailable'&&<p>Reviewed knowledge is unavailable. Financial calculations still use your assumptions.</p>}
    {result.context&&<RecordedContext context={result.context}/>}
    <div className="cultivation-comparison">{result.candidates.map(item=>{
      const info=item.economics
      const budget=info.budget.available!==null&&Number(info.budget.available)>0&&info.investment_inr!==null?
        Math.min(100,Number(info.investment_inr)/Number(info.budget.available)*100):null
      return <article key={item.option} className="cultivation-card">
        <h3>{crops[item.assumptions.crop]} · Option {item.option}</h3>
        <p>{item.financial_rank===null?'Financial rank unavailable':'Financial rank '+item.financial_rank}</p>
        <p><strong>Budget</strong> {statusLabels[info.budget.status]} · <strong>Resources</strong> {statusLabels[item.resource_status]}</p>
        <p><strong>Agronomic suitability</strong> {item.agronomy==='review_required'?'Local review required':'Insufficient applicable evidence'}</p>
        {budget!==null&&<div>
          <progress aria-label={crops[item.assumptions.crop]+' option '+item.option+' share of entered budget, capped at 100 percent'} max={100} value={budget}/>
          <p>{money(info.investment_inr)} needed from {money(info.budget.available)} available.</p>
        </div>}
        <dl className="replay-metrics">
          <Metric name="Cultivation" value={money(info.cultivation_inr)}/>
          <Metric name="Selling cost" value={money(info.selling_inr)}/>
          <Metric name="Investment" value={money(info.investment_inr)}/>
          <Metric name="Saleable quantity after storage loss" value={productQty(info.saleable_kg)}/>
          <Metric name="Gross revenue" value={money(info.gross_inr)}/>
          <Metric name="Net selling proceeds" value={money(info.selling_proceeds_inr)}/>
          <Metric name="Estimated profit or loss" value={money(info.profit_inr)}/>
          <Metric name="Return on investment" value={pct(info.roi_pct)}/>
          <Metric name={'Break-even per '+info.break_even_unit} value={money(info.break_even_inr)}/>
          <Metric name="Cultivation cost per kg harvested" value={money(info.production_cost_per_kg)}/>
          <Metric name="Investment shortfall" value={money(info.shortfall_inr)}/>
          <Metric name="Unspent budget" value={money(info.remaining_budget_inr)}/>
        </dl>
        {item.price&&<PriceSource quote={item.price}/>}
        {!!item.missing.length&&<p>Missing information: {item.missing.map(key=>checkLabels[key]??key).join(', ')}.</p>}
        <details><summary>Check constraints for option {item.option}</summary><Constraints items={[info.budget,...item.constraints]}/></details>
        {item.assumptions.costs_inr&&<details><summary>Review itemized costs for option {item.option}</summary>
          <ul>{Object.entries(item.assumptions.costs_inr).map(([name,value])=>
            <li key={name}>{expenseLabels[name]} · {money(value)}</li>)}</ul>
          {Object.keys(item.assumptions.costs_inr).length===0&&<p>The complete cost estimate was entered as ₹0.</p>}
        </details>}
        <details><summary>Review sensitivity for option {item.option}</summary>
          <ProfitChart base={info.profit_inr} adverse={item.sensitivity.find(row=>row.case==='combined_adverse')?.result.profit_inr}/>
          <div className="weather-table cultivation-sensitivity" role="region" aria-label={'Sensitivity for crop option '+item.option} tabIndex={0}>
            <table><caption>Financial effects of changing assumptions for {crops[item.assumptions.crop]}</caption>
              <thead><tr>{['Scenario','Revenue','Profit or loss','Profit change','ROI','Break-even','Budget'].map(field=><th scope="col" key={field}>{field}</th>)}</tr></thead>
              <tbody>{item.sensitivity.map(row=><tr key={row.case}>
                <th scope="row">{scenarioLabels[row.case]}</th><td>{money(row.result.gross_inr)}</td>
                <td>{money(row.result.profit_inr)}</td><td>{money(row.profit_change_inr)}</td><td>{pct(row.result.roi_pct)}</td>
                <td>{money(row.result.break_even_inr)} / {row.result.break_even_unit}</td><td>{statusLabels[row.result.budget.status]}</td>
              </tr>)}</tbody>
            </table>
          </div>
        </details>
        <CitedStudies items={item.evidence}/>
      </article>
    })}</div>
    <details><summary>Review calculation limits</summary><ul>{result.limitations.map(item=><li key={item}>{item}</li>)}</ul></details>
  </div>
}

export function BudgetResults({result}:{result:BudgetAnswer}) {
  return <section className="cultivation-result" aria-label="Budget-aware research result">
    <h3>Budget and evidence check</h3>
    <p role="status">{result.explanation}</p>
    {!!result.missing.length&&<p>Still needed: {result.missing.map(name=>checkLabels[name]??name).join(', ')}.</p>}
    {result.options.map(option=><article key={option.activity} className="cultivation-card">
      <h4>{option.label}</h4>
      <p>Assumed cost {money(option.cost_inr)} · Budget {statusLabels[option.budget_feasibility]} · Resources {statusLabels[option.resource_feasibility]}.</p>
      <Constraints items={option.checks}/><CitedStudies items={option.evidence}/>
    </article>)}
    <CitedStudies items={result.evidence}/>
    {result.schemes.map(scheme=><article key={scheme.code} className="cultivation-card">
      <h4>{scheme.title}</h4><p>{scheme.department} · {scheme.geography} · Verified {scheme.verified_on} · {scheme.section}.</p>
      <p>{scheme.purpose} {scheme.review_due?'Source review is due.':''}</p>
      <SourceLink url={scheme.url}>Official scheme source</SourceLink>
    </article>)}
    <details><summary>What to review before acting</summary><ul>{result.review_steps.map(step=><li key={step}>{step}</li>)}</ul></details>
  </section>
}
