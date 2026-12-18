import { categories } from './financeForms'
import type { Quote } from './sellingPlannerTypes'

export const crops={tomato:'Tomato',potato:'Potato',onion:'Onion',cabbage:'Cabbage',brinjal:'Brinjal'}
export type Crop = keyof typeof crops
export const areaUnits={ha:'Hectares',acre:'Acres',m2:'Square metres'}
export const seasonNames={kharif:'Kharif',rabi:'Rabi',summer:'Summer',other:'Other'}
export const expenseLabels:Record<string,string>={...categories,land_preparation:'Land preparation',harvesting:'Harvesting'}
export const resources={water_litres:'Water (litres)',labour_hours:'Labour (hours)',storage_kg:'Storage (kg)'}
export type ResourceDraft=Record<keyof typeof resources,string>
export const emptyResources=():ResourceDraft=>({water_litres:'',labour_hours:'',storage_kg:''})
export const resourcePayload=(values:ResourceDraft)=>Object.fromEntries(Object.entries(values).map(([key,value])=>[key,value||null]))
export const sensitivities={
  price_down_pct:['Lower price (%)','10'],price_up_pct:['Higher price (%)','10'],
  yield_down_pct:['Lower yield (%)','10'],yield_up_pct:['Higher yield (%)','10'],
  cultivation_up_pct:['Higher cultivation cost (%)','10'],transportation_up_pct:['Higher transport cost (%)','10'],
  additional_loss_points:['More storage loss (percentage points)','5'],
}
export const activities={
  compare_mulch_materials:'Tomato mulch research comparison in Chhattisgarh',
  compare_irrigation_regimes:'Potato irrigation research comparison in Rajasthan',
}
export type Activity=keyof typeof activities
export type CycleOption={id:string;crop:string;status:string;sowing_date:string}
export type PlotScope={
  farmId:string;plotId:string;state:string|null;cycles:CycleOption[];initialCycle?:CycleOption
}
export type Scope=PlotScope | undefined
export type Recorded={
  cycle_id:string;crop:Crop;status:string;sowing_date:string;budget_inr:string|null;expenditure_inr:string
  remaining_budget_inr:string|null;cultivation_cost_inr:string;selling_cost_inr:string;harvested_kg:string
  sold_kg:string;gross_sales_inr:string;outstanding_payments_inr:string
}
export type PlotContext={
  farm_name:string;plot_name:string;land_m2:string;uncommitted_land_m2:string;overlapping_cycles:number
  state:string|null;soil:string|null;irrigation:string|null;current:Recorded|null;history:Recorded[]
}
export type CandidateDraft={
  id:number;crop:Crop;land:string;areaUnit:string;yieldTotal:string;yieldUnit:string;saleable:string;saleableUnit:string
  loss:string;resources:ResourceDraft;costs:Record<string,string>;costsReviewed:boolean
  variety:string;grade:string;price:string;priceUnit:Quote['unit'];quote?:Quote;confirmed:boolean
}
export const newCandidate=(id:number,crop:Crop='tomato'):CandidateDraft=>({
  id,crop,land:'',areaUnit:'ha',yieldTotal:'',yieldUnit:'kg',saleable:'',saleableUnit:'kg',loss:'',resources:emptyResources(),
  costs:{},costsReviewed:false,variety:'',grade:'',price:'',priceUnit:'INR_PER_QUINTAL',confirmed:false,
})
export function toCandidate(row:CandidateDraft) {
  const price=row.quote?(row.confirmed?{
    kind:row.quote.source==='archived_what_if'?'archive':'published',reference_id:row.quote.reference_id,confirmed:true,
  }:null):row.price?{kind:'manual',destination:'Farmer-entered estimate',amount_inr:row.price,unit:row.priceUnit}:null
  return {
    crop:row.crop,variety:row.variety||null,grade:row.grade||null,land:{amount:row.land,unit:row.areaUnit},
    yield_total:row.yieldTotal?{amount:row.yieldTotal,unit:row.yieldUnit}:null,
    saleable_before_storage:row.saleable?{amount:row.saleable,unit:row.saleableUnit}:null,
    storage_loss_pct:row.loss||null,resources:resourcePayload(row.resources),
    costs_inr:row.costsReviewed?Object.fromEntries(Object.entries(row.costs).filter(([,value])=>value!=='')):null,price,
  }
}
export type Feasibility='feasible'|'infeasible'|'insufficient_information'
export type Check={resource:string;required:string|null;available:string|null;status:Feasibility}
export type Economics={
  harvested_kg:string|null;saleable_kg:string|null;cultivation_inr:string|null;selling_inr:string|null;investment_inr:string|null
  gross_inr:string|null;selling_proceeds_inr:string|null;profit_inr:string|null;roi_pct:string|null;break_even_inr:string|null
  break_even_unit:'kg'|'quintal';production_cost_per_kg:string|null;shortfall_inr:string|null;remaining_budget_inr:string|null;budget:Check
}
export type Evidence={
  geography:string;text:string;citation:{title:string;url:string;publisher:string;published_on:string|null;source_id:string
    license:string;section:string;page:number|null;passage_id:string;version_id:string;start:number;end:number}
}
export type Comparison={
  context:PlotContext|null;evidence_status:string;limitations:string[]
  candidates:{option:number;assumptions:{crop:Crop;costs_inr:Record<string,string>|null};price:Quote|null;economics:Economics
    resource_status:Feasibility;constraints:Check[];agronomy:'review_required'|'insufficient_information';missing:string[]
    financial_rank:number|null;evidence:Evidence[];explanation:string
    sensitivity:{case:string;result:Economics;profit_change_inr:string|null}[]}[]
}
export type BudgetAnswer={
  status:string;explanation:string;missing:string[];review_steps:string[];evidence:Evidence[]
  options:{activity:Activity;label:string;cost_inr:string|null;budget_feasibility:Feasibility;resource_feasibility:Feasibility
    checks:Check[];evidence:Evidence[]}[]
  schemes:{code:string;title:string;department:string;geography:string;purpose:string;verified_on:string;section:string
    url:string;review_due:boolean}[]
}
