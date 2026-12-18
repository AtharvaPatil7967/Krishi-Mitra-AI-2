import { useLocale } from '../locales'
import { useEffect,useRef,useState } from 'react'
import { ApiError,requestJson } from '../services/request'
import { BudgetEditor,ExpenseEditor,SaleEditor,StockEditor,type BudgetVersion } from './financeEntries'
import { cash,categories,Form,kilos,kinds,Loading,Metric,money,pct,quantity,unit,useLedger,type Field,type Ledger } from './financeForms'
import './FinancePanel.css'
import SellingPlanner from './SellingPlanner'
import CultivationPlanner from './CultivationPlanner'
import type { PlotScope } from './cultivationTypes'
import type { PlannerFarm } from './sellingPlannerTypes'

type Totals={
  gross_sales_inr:string;net_sales_inr:string;recorded_expenses_inr:string;cultivation_expenses_inr:string;
  selling_expenses_inr:string;paid_expenses_inr:string;recorded_profit_inr:string;payments_received_inr:string;
  outstanding_inr:string;recorded_cash_flow_inr:string
}
type Summary={
  budget:{current:BudgetVersion|null;original:BudgetVersion|null;remaining_inr:string|null;utilization_percent:string|null}
  totals:Totals
  inventory:{harvested_kg:string;damaged_kg:string;saleable_harvest_kg:string;sold_kg:string;opening_kg:string;loss_kg:string;available_kg:string}
  category_totals:{category:string;recorded_inr:string;paid_inr:string}[]
  roi_percent:string|null;cost_per_saleable_kg_inr:string|null;break_even_inr_per_kg:string|null
  break_even_remaining_inr_per_kg:string|null;alerts:string[]
}
type Transaction={id:string;kind:string;occurred_on:string;amount_inr:string|null;quantity_kg:string|null;category:string|null;reversed:boolean}
type Estimate={revenue_inr:string;cost_inr:string;profit_inr:string;roi_percent:string|null;break_even_inr_per_price_unit:string|null}
type Scenario={
  estimate:Estimate;assumptions:{price_unit:string};sensitivity:{factor:string;change_percent:number;result:Estimate}[]
  recovery_required_inr:string;recovery_inventory_kg:string;recovery_price_inr_per_price_unit:string|null
}
const alerts:Record<string,string>={
  no_budget:'Set a budget to compare spending with your plan.',
  no_expenses:'Add your expenses for a more complete picture of this season.',
  budget_near:'Recorded spending reached your budget alert level.',
  budget_exceeded:'Recorded spending is above the approved budget.',
  payment_pending:'Some recorded sale payments are still outstanding.',
}
const tabs={budget:'Budget',expenses:'Expenses',stock:'Harvest and stock',sales:'Sales and payments',scenario:'Check profitability'}

function Cards({view}:{view:Summary}) {
  const {t}=useLocale()
  const {budget,totals,inventory}=view
  const utilization=budget.utilization_percent===null?null:Number(budget.utilization_percent)
  return <>
    <dl className="finance-metrics">
      <Metric name="Seasonal budget" value={money(budget.current?.allocated_inr??null)}/>
      <Metric name="Recorded expenses" value={money(totals.recorded_expenses_inr)}/>
      <Metric name="Remaining budget" value={money(budget.remaining_inr)}/>
      <Metric name="Budget used" value={pct(budget.utilization_percent)}/>
      <Metric name="Recorded revenue" value={money(totals.gross_sales_inr)}/>
      <Metric name="Payments received" value={money(totals.payments_received_inr)}/>
      <Metric name="Outstanding payments" value={money(totals.outstanding_inr)}/>
      <Metric name="Recorded profit or loss" value={money(totals.recorded_profit_inr)}/>
      <Metric name="Return on recorded expenses" value={pct(view.roi_percent)}/>
      <Metric name="Recorded cash flow" value={money(totals.recorded_cash_flow_inr)}/>
      <Metric name="Harvested" value={kilos(inventory.harvested_kg)}/>
      <Metric name="Available saleable inventory" value={kilos(inventory.available_kg)}/>
      <Metric name="Break-even per kg" value={money(view.break_even_inr_per_kg)}/>
      <Metric name="Recovery price for remaining stock per kg" value={money(view.break_even_remaining_inr_per_kg)}/>
    </dl>
    {utilization!==null && <progress className="finance-meter" aria-label="Recorded budget use" max={100} value={Math.min(utilization,100)}/>}
    <p>{t('Remaining budget shows how much of your plan is unused. Outstanding payments are still owed to you. Cash flow counts payments received minus expenses paid.')}</p>
    {view.alerts.length>0 && <ul className="finance-alerts">{view.alerts.map(code=><li key={code}>{alerts[code]}</li>)}</ul>}
    <details><summary>Expense and inventory breakdown</summary>
      <p>Cultivation costs {money(totals.cultivation_expenses_inr)} · Selling costs {money(totals.selling_expenses_inr)}</p>
      <p>Net sales proceeds {money(totals.net_sales_inr)} · Paid expenses {money(totals.paid_expenses_inr)}</p>
      <p>Production cost per saleable kg {money(view.cost_per_saleable_kg_inr)}</p>
      <p>Original budget {money(budget.original?.allocated_inr??null)} · Estimated future expenses {money(budget.current?.estimated_future_inr??null)}</p>
      <p>Saleable harvest {kilos(inventory.saleable_harvest_kg)} · Damaged {kilos(inventory.damaged_kg)} · Opening stock {kilos(inventory.opening_kg)} · Lost stock {kilos(inventory.loss_kg)} · Sold {kilos(inventory.sold_kg)}</p>
      {view.category_totals.length?<ul className="finance-chart">{view.category_totals.map(row=><li key={row.category}>
        <span>{categories[row.category]} · {money(row.recorded_inr)} recorded · {money(row.paid_inr)} paid</span>
        <meter aria-label={categories[row.category]+' share of expenses'} min={0} max={1}
          value={Number(row.recorded_inr)/Number(totals.recorded_expenses_inr)}/>
      </li>)}</ul>:<p>No expense categories recorded.</p>}
    </details>
  </>
}
function Profitability({ledger}:{ledger:Ledger}) {
  const [scenario,setScenario]=useState<Scenario>()
  const [builtAt,setBuiltAt]=useState<number>()
  const fields:Field[]=[
    cash('cultivation_inr','Expected cultivation cost (₹)',true),
    quantity('expected_quantity','Expected produce before loss',true),unit('quantity_unit','Expected quantity unit'),
    cash('assumed_price_inr','Assumed selling price (₹)',true),unit('price_unit','Assumed price is per'),
    cash('selling_inr','Expected selling costs (₹)',true),cash('storage_inr','Expected storage costs (₹)',true),
    {key:'quantity_loss_percent',label:'Expected quantity loss (%)',type:'number',min:'0',max:'100',step:'0.01',required:true,defaultValue:'0'},
    cash('recovery_additional_inr','Extra cost for selling remaining recorded inventory (₹)',true),
  ]
  return <section aria-label="Profitability scenario">
    <p>Enter your own prices, costs and quantities. These assumptions are separate from your ledger.</p>
    <Form fields={fields} label="Calculate profitability" response="Scenario calculated." reset={false} onSave={async(draft)=>{
      setScenario(await ledger.send('/scenario',draft) as Scenario)
      setBuiltAt(ledger.revision)
    }}/>
    {scenario && builtAt===ledger.revision && <div className="finance-update">
      <h4>Estimated results from your assumptions</h4>
      <dl className="finance-metrics">
        <Metric name="Estimated revenue" value={money(scenario.estimate.revenue_inr)}/>
        <Metric name="Estimated cost" value={money(scenario.estimate.cost_inr)}/>
        <Metric name="Estimated profit or loss" value={money(scenario.estimate.profit_inr)}/>
        <Metric name="Estimated return" value={pct(scenario.estimate.roi_percent)}/>
        <Metric name={'Break-even per '+scenario.assumptions.price_unit} value={money(scenario.estimate.break_even_inr_per_price_unit)}/>
      </dl>
      <h4>Recover costs with remaining recorded inventory</h4>
      <p>Required revenue {money(scenario.recovery_required_inr)} · Available {kilos(scenario.recovery_inventory_kg)}</p>
      <p>Required price per {scenario.assumptions.price_unit} · {money(scenario.recovery_price_inr_per_price_unit)}</p>
      <details><summary>Price, yield and cost sensitivity</summary>
        <ul>{scenario.sensitivity.map(point=><li key={point.factor+point.change_percent}>
          {point.factor} {point.change_percent>0?'+':''}{point.change_percent}% · Estimated profit or loss {money(point.result.profit_inr)}
        </li>)}</ul>
      </details>
    </div>}
  </section>
}
export default function FinancePanel({cycleId,crop,archived,close,expired,parent,cultivationScope,focusTask}:{
  cycleId:string;crop:string;archived:boolean;close:()=>void;expired:()=>void;parent:PlannerFarm;cultivationScope:PlotScope;focusTask?:'expenses'|'stock'
}) {
  const {t}=useLocale()
  const root='/api/v1/farm/cycles/'+cycleId+'/finance'
  const [planner,setPlanner]=useState(false)
  const [cultivation,setCultivation]=useState(false)
  const [revision,setRevision]=useState(0)
  const [tab,setTab]=useState<keyof typeof tabs|undefined>(focusTask)
  useEffect(()=>{if(focusTask)setTab(focusTask)},[focusTask])
  const [confirmed,setConfirmed]=useState(false)
  const title=useRef<HTMLHeadingElement>(null)
  const request=useRef<AbortController|undefined>(undefined)
  useEffect(()=>{title.current?.focus();return ()=>request.current?.abort()},[])
  const summary=useLedger<Summary>(root+'/summary',revision)
  const recent=useLedger<Transaction[]>(root+'/transactions?limit=8',revision)
  const ledger:Ledger={root,revision,archived,send:async(path,body,method='POST')=>{
    if(request.current) throw new Error('Another finance request is in progress. Try again shortly.')
    const control=new AbortController()
    request.current=control
    setConfirmed(false)
    try {
      const result=await requestJson(root+path,{method,body,credentials:'include',signal:control.signal,
        headers:{'X-KM-Farm':'1'},label:'Farm finances'})
      if(path!=='/scenario') {
        setRevision(value=>value+1)
        setConfirmed(true)
      }
      return result
    } catch(cause) {
      if(cause instanceof ApiError && cause.status===401) expired()
      throw cause
    } finally {request.current=undefined}
  }}
  return <section className="finance-panel" aria-labelledby="cycle-finance-heading">
    <h3 id="cycle-finance-heading" ref={title} tabIndex={-1}>Farm finances for {crop}</h3>
    <button type="button" onClick={close}>Close farm finances</button>
    {archived && <p>Review records and check scenarios for this archived season.</p>}
    {confirmed && <p className="finance-update" role="status">{t('Ledger change saved.')}</p>}
    {summary.data?<>
      <Cards view={summary.data}/>
      <button type="button" onClick={()=>setPlanner(true)}>Plan selling from this crop cycle</button>
      {planner && <SellingPlanner farm={parent} close={()=>setPlanner(false)}/> }
      <button type="button" onClick={()=>setCultivation(true)}>Open crop and budget planner from finances</button>
      {cultivation&&<CultivationPlanner scope={cultivationScope} close={()=>setCultivation(false)}/>}
      <div className="finance-actions" aria-label="Financial tasks">
        {Object.entries(tabs).map(([key,label])=><button type="button" key={key} aria-pressed={tab===key}
          onClick={()=>setTab(tab===key?undefined:key as keyof typeof tabs)}>{t(label)}</button>)}
      </div>
      {tab==='budget' && <BudgetEditor ledger={ledger} current={summary.data.budget.current} refreshing={!summary.fresh}/>}
      {tab==='expenses' && <ExpenseEditor ledger={ledger}/>}
      {tab==='stock' && <StockEditor ledger={ledger}/>}
      {tab==='sales' && <SaleEditor ledger={ledger}/>}
      {tab==='scenario' && <Profitability ledger={ledger}/>}
    </>:<Loading message="Loading seasonal finances…" error={summary.error}/>}
    {(summary.error||recent.error) && <button type="button" onClick={()=>setRevision(value=>value+1)}>Retry loading finances</button>}
    <h4>Recent financial transactions</h4>
    {recent.data?recent.data.length?<ul>{recent.data.map(row=><li key={row.kind+row.id}>
      {row.occurred_on} · {row.category?categories[row.category]:kinds[row.kind]}
      {row.amount_inr!==null && ' · '+money(row.amount_inr)}{row.quantity_kg!==null && ' · '+kilos(row.quantity_kg)}
      {row.reversed && ' · Reversed'}
    </li>)}</ul>:<p>No transactions recorded for this season.</p>:<Loading message="Loading transactions…" error={recent.error}/>}
  </section>
}
export function FarmFinanceTotals({farmId}:{farmId:string}) {
  const result=useLedger<{cycle_count:number;totals:Totals}>('/api/v1/farm/farms/'+farmId+'/finance/summary',0)
  return result.data?<section aria-label="Farm financial totals">
    <p>Recorded across {result.data.cycle_count} crop cycles, including completed and archived cycles.</p>
    <dl className="finance-metrics">
      <Metric name="Farm recorded expenses" value={money(result.data.totals.recorded_expenses_inr)}/>
      <Metric name="Farm recorded revenue" value={money(result.data.totals.gross_sales_inr)}/>
      <Metric name="Farm recorded profit or loss" value={money(result.data.totals.recorded_profit_inr)}/>
      <Metric name="Farm outstanding payments" value={money(result.data.totals.outstanding_inr)}/>
    </dl>
  </section>:<Loading message="Loading farm totals…" error={result.error}/>
}
