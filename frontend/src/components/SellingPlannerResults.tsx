import { kilos,money,number } from './financeForms'
import SourceLink from './SourceLink'
import type { Allocation, Plan, PlannerResult, Quote } from './sellingPlannerTypes'

const costLabels:Record<string,string>={
  fixed_transport_inr:'Fixed trip charge',variable_transport_inr:'Variable transport',loading_inr:'Loading',
  unloading_inr:'Unloading',commission_inr:'Commission',other_selling_inr:'Other selling',
  storage_inr:'Storage',extra_handling_inr:'Extra handling',financing_inr:'Financing',total_inr:'Total costs',
}
const sensitivityNames:Record<string,string>={
  lower_price:'Lower price',base:'Base',higher_price:'Higher price',increased_transport:'Higher transport',
  increased_storage:'Higher storage',increased_loss:'More loss',delayed_payment:'Later payment',
}
const perUnit=(quote:Quote)=>quote.unit==='INR_PER_KG'?'kg':'quintal'

export function PriceSource({quote}:{quote:Quote}) {
  const label=quote.source==='archived_what_if'?'Archived what-if price':quote.source==='published_confirmed'?'Confirmed published reference':'Manual assumption'
  return <p>{label} · {money(quote.amount_inr)} per {perUnit(quote)} · {quote.market}
    {quote.district?' · '+quote.district:''}{quote.state?' · '+quote.state:''}
    {' · '}{quote.produce.commodity}{quote.produce.variety?' · '+quote.produce.variety:''}{quote.produce.grade?' · Grade '+quote.produce.grade:''}
    {quote.observed_on?' · Observed '+quote.observed_on:''}
    {quote.retrieved_at?' · Retrieved '+quote.retrieved_at.slice(0,10):''}
    {quote.published_at?' · Published '+quote.published_at.slice(0,10):''}
    {quote.source_url && <> · <SourceLink url={quote.source_url}>Price source</SourceLink></>}
  </p>
}
function Value({name,value}:{name:string;value:string}) {
  return <div><dt>{name}</dt><dd>{value}</dd></div>
}
function Breakdown({item}:{item:Allocation}) {
  return <article className="planner-option">
    <h4>{item.label} · {item.price.market}</h4>
    <PriceSource quote={item.price}/>
    <p>Sale {item.sale_on} · Payment due {item.payment_on}{item.distance_km?' · Distance '+item.distance_km+' km':''}</p>
    <p>{kilos(item.allocated_kg)} allocated · {kilos(item.saleable_kg)} saleable · {kilos(item.lost_kg)} expected loss</p>
    <dl className="replay-metrics">
      <Value name="Gross revenue" value={money(item.gross_inr)}/>
      <Value name="Net proceeds" value={money(item.net_inr)}/>
      <Value name="Net per saleable kg" value={money(item.net_per_saleable_kg_inr)}/>
      <Value name={'Trip break-even per '+perUnit(item.price)} value={money(item.break_even_inr_per_price_unit)}/>
      {item.difference_vs_immediate_net_inr!==null && <Value name="Net difference versus best immediate load"
        value={money(item.difference_vs_immediate_net_inr)}/>}
      {item.match_immediate_inr_per_price_unit!==null && <Value name={'Match best immediate option per '+perUnit(item.price)}
        value={money(item.match_immediate_inr_per_price_unit)}/>}
    </dl>
    <details><summary>Itemized costs for {item.label}</summary>
      <dl>{Object.entries(item.costs).map(([key,value])=><Value name={costLabels[key]} value={money(value)} key={key}/>)}</dl>
    </details>
  </article>
}
function AllocationSummary({plan,available}:{plan:Plan;available:string}) {
  const t=plan.totals
  return <div className="planner-result">
    <dl className="replay-metrics">
      <Value name="Estimated net proceeds" value={money(t.net_inr)}/>
      <Value name="Gross revenue" value={money(t.gross_inr)}/>
      <Value name="Total quoted costs" value={money(t.costs_inr)}/>
      <Value name="Buyer receipts by deadline" value={money(t.received_by_deadline_inr)}/>
      <Value name="Net cash by deadline" value={money(t.cash_by_deadline_inr)}/>
      <Value name="Estimated crop-cycle profit or loss" value={money(t.estimated_crop_profit_inr)}/>
      <Value name="Unrecovered costs after plan" value={money(t.unrecovered_after_plan_inr)}/>
      <Value name="Retained inventory" value={kilos(t.retained_kg)}/>
    </dl>
    <p>{plan.explanation}</p>
    <h3>Quantity allocation</h3>
    <p>{kilos(t.allocated_kg)} allocated, {kilos(t.saleable_kg)} saleable after loss, {kilos(t.stored_kg)} placed in planned storage, and {kilos(t.retained_kg)} retained.</p>
    {plan.allocations.map(item=><div className="planner-bar" key={item.option}>
      <span>{item.label} · {kilos(item.allocated_kg)}</span>
      <progress aria-label={item.label+' share of available produce'} max={Number(available)||1} value={Number(item.allocated_kg)}/>
      <Breakdown item={item}/>
    </div>)}
    <details><summary>Checked constraints</summary>
      <ul>{plan.constraints.map(test=><li key={test.label}>{test.label} · {number(test.actual)} {test.unit} ·
        {' '}{test.relation==='at_most'?'maximum':'minimum'} {number(test.limit)} {test.unit} · {test.satisfied?'met':'missed'}</li>)}</ul>
    </details>
  </div>
}

export default function SellingPlannerResults({result}:{result:PlannerResult}) {
  const plan=result.plan
  const heading=result.status==='optimal'?'Highest net proceeds on the selected lot grid':
    result.status==='infeasible'?'No feasible allocation':'Search time limit reached'
  return <section aria-label="Selling planner results" className="planner-arrive">
    <h3>{heading}</h3>
    <p role="status">{result.explanation} This calculation is unsaved.</p>
    <p>Cash deadline {result.cash_deadline} · Available {kilos(result.available_kg)} · Lot size {kilos(result.lot_kg)}</p>
    {plan && <AllocationSummary plan={plan} available={result.available_kg}/>}
    <h3>Single-destination comparisons</h3>
    <p>Ranks use estimated net proceeds for each destination’s largest feasible load. Quantities can differ.</p>
    <ol>{result.comparisons.map(item=><li key={item.option}>
      <strong>{item.label} · {item.quote.market}</strong>
      {item.ranked_plan?<>
        {' · '}{money(item.ranked_plan.totals.net_inr)} for {kilos(item.ranked_plan.totals.allocated_kg)}
        <details><summary>Review {item.label}</summary>
          {item.ranked_plan.allocations.map(allocation=><Breakdown key={allocation.option} item={allocation}/>)}
        </details>
      </>:<><PriceSource quote={item.quote}/><p>{item.reason}</p></>}
    </li>)}</ol>
    {result.sensitivity.length>0 && <>
      <h3>What changes under different assumptions?</h3>
      <p>The quantities assigned to each destination stay fixed for this comparison.</p>
      <div className="weather-table" role="region" aria-label="Selling sensitivity results" tabIndex={0}>
        <table><caption>Proceeds and cash under different price, cost, loss and payment assumptions</caption>
          <thead><tr>{['Assumption','Change','Net proceeds','Cash by deadline','Saleable quantity','Constraints'].map(title=><th key={title} scope="col">{title}</th>)}</tr></thead>
          <tbody>{result.sensitivity.map(row=><tr key={row.scenario}>
            <th scope="row">{sensitivityNames[row.scenario]}</th>
            <td>{row.scenario==='base'?'Entered values':number(row.change)+(row.scenario==='increased_loss'?' percentage points':row.scenario==='delayed_payment'?' days':'%')}</td>
            <td>{money(row.net_inr)}</td><td>{money(row.cash_by_deadline_inr)}</td><td>{kilos(row.saleable_kg)}</td>
            <td>{row.still_feasible?'Met':'Missed'}</td>
          </tr>)}</tbody>
        </table>
      </div>
    </>}
    <details><summary>Calculation limits</summary><ul>{result.limitations.map(note=><li key={note}>{note}</li>)}</ul></details>
  </section>
}
