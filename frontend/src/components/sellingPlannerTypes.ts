export type PlannerReference = { kind:'archive'|'published'; id:string }
export type PlannerFarm = { farmId:string; plotId:string; cycleId:string }
export type Produce = { commodity:string; variety:string|null; grade:string|null }
export type Quote = {
  source:'manual_assumption'|'archived_what_if'|'published_confirmed'
  market:string; market_id:string|null; state:string|null; district:string|null; produce:Produce; amount_inr:string
  unit:'INR_PER_KG'|'INR_PER_QUINTAL'; observed_on:string|null
  source_url:string|null; reference_id:string|null; retrieved_at:string|null; published_at:string|null
}
export type Context = {
  farm_name:string; plot_name:string; crop:string; variety:string|null; available_kg:string
  harvested_kg:string; saleable_harvest_kg:string; sold_kg:string
  cultivation_expenses_inr:string; selling_expenses_inr:string; recorded_sales_inr:string
  allocated_budget_inr:string|null;received_payments_inr:string; outstanding_inr:string; remaining_budget_inr:string|null
  unrecovered_inr:string; recorded_profit_inr:string
}
export type Costs = Record<string,string>
export type Allocation = {
  option:number;label:string;price:Quote;allocated_kg:string;saleable_kg:string;lost_kg:string;distance_km:string|null
  sale_on:string;payment_on:string;costs:Costs;gross_inr:string;net_inr:string;cash_by_deadline_inr:string
  difference_vs_immediate_net_inr:string|null
  net_per_saleable_kg_inr:string|null;break_even_inr_per_price_unit:string|null;match_immediate_inr_per_price_unit:string|null
}
export type Plan = {
  allocations:Allocation[]
  totals:{
    allocated_kg:string;retained_kg:string;lost_kg:string;saleable_kg:string;stored_kg:string;gross_inr:string
    costs_inr:string;net_inr:string;received_by_deadline_inr:string;cash_by_deadline_inr:string
    estimated_crop_profit_inr:string|null;unrecovered_after_plan_inr:string|null
  }
  constraints:{label:string;actual:string;limit:string;unit:string;relation:'at_most'|'at_least';satisfied:boolean}[]
  explanation:string
}
export type PlannerResult = {
  status:'optimal'|'infeasible'|'timed_out';plan:Plan|null
  comparisons:{option:number;label:string;quote:Quote;ranked_plan:Plan|null;reason:string|null}[]
  sensitivity:{scenario:string;change:string;net_inr:string;cash_by_deadline_inr:string;saleable_kg:string;still_feasible:boolean}[]
  available_kg:string;lot_kg:string;cash_deadline:string;explanation:string;limitations:string[]
}
export type OptionDraft = {
  id:number;label:string;destination:string;value:string;unit:Quote['unit'];quote?:Quote;confirmed:boolean
  days:string;payment:string;loss:string;distance:string;marketLimit:string;tripLimit:string;costs:Costs
}
export const feeLabels:Record<string,string>={
  fixed_transport_inr:'Fixed trip charge',transport_per_kg_inr:'Transport per kg',
  loading_inr:'Loading',unloading_inr:'Unloading',commission_pct:'Market commission',
  other_selling_inr:'Other selling costs',fixed_storage_inr:'Fixed storage',
  storage_per_kg_day_inr:'Storage per kg per day',extra_handling_inr:'Extra handling',financing_inr:'Financing',
}
export const storageFees=new Set(['fixed_storage_inr','storage_per_kg_day_inr','extra_handling_inr','financing_inr'])
export const newOption=(id:number):OptionDraft=>({
  id,label:'',destination:'',value:'',unit:'INR_PER_QUINTAL',confirmed:false,
  days:'0',payment:'',loss:'0',distance:'',marketLimit:'',tripLimit:'',
  costs:Object.fromEntries(Object.keys(feeLabels).map(key=>[key,'0'])),
})

export function optionPayload(row:OptionDraft) {
  return {
    label:row.label,storage_days:Number(row.days),payment_delay_days:Number(row.payment),
    loss_pct:row.days==='0'?'0':row.loss,distance_km:row.distance||null,
    market_limit_kg:row.marketLimit||null,trip_capacity_kg:row.tripLimit||null,
    costs:Object.fromEntries(Object.entries(row.costs).map(([key,value])=>[key,row.days==='0'&&storageFees.has(key)?'0':value||'0'])),
    price:row.quote
      ? {kind:row.quote.source==='archived_what_if'?'archive':'published',reference_id:row.quote.reference_id,confirmed:row.confirmed}
      : {kind:'manual',destination:row.destination,amount_inr:row.value,unit:row.unit},
  }
}
