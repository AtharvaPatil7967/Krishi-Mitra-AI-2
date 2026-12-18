import { useLocale } from '../locales'
import { Metric,kilos,money,number } from './financeForms'
import { BudgetResults,ComparisonResults } from './CultivationResults'
import SellingPlannerResults from './SellingPlannerResults'
import SourceLink from './SourceLink'
import type { Context,PlannerResult } from './sellingPlannerTypes'
import type { BudgetAnswer,Comparison } from './cultivationTypes'
import type { ReviewResult,ReviewTool,ToolFinding } from '../services/farmReview'

export const toolNames:Record<ReviewTool,string>={weather:'Weather',irrigation:'Irrigation',
  farm:'Farm records',finance:'Budget, stock and payments',market:'Archived mandi prices',selling:'Selling scenarios',
  cultivation:'Crop profitability',budget:'Budget-aware research',knowledge:'Agricultural evidence',schemes:'Scheme references',
  health:'Recorded crop stage',
}
const labels:Record<string,string>={
  ok:'Checked',input_needed:'More information needed',no_evidence:'Insufficient evidence',
  unavailable:'Unavailable',timed_out:'Time limit reached',conflict:'Review required',cancelled:'Cancelled',
}
const statuses:Record<string,string>={
  complete:'Review ready',partial:'Partial review ready',needs_information:'More information needed',
  unavailable:'Services unavailable',timed_out:'Review time limit reached',cancelled:'Review cancelled',
  abstained:'Review could not answer this request',review_required:'Some checks need review',
}
const priorities:Record<string,string>={before_decision:'Before deciding',review:'Review',information:'For reference'}
const categories:Record<string,string>={information:'Information',financial:'Financial review',evidence_gap:'Evidence gap',expert_review:'Expert review'}

type Citation={title:string;url:string;publisher?:string;published_on?:string|null;section?:string;page?:number|null;
  license?:string;source_id?:string}
type Evidence={text:string;geography?:string;citation:Citation}
function Sources({items}:{items:Evidence[]}) {
  return <ul className="farm-review-sources">{items.map((item,index)=><li key={item.citation.source_id+'-'+index}>
    <p><SourceLink url={item.citation.url}>{item.citation.title}</SourceLink>{item.citation.publisher?' · '+item.citation.publisher:''}
      {item.citation.published_on?' · '+item.citation.published_on:''}{item.geography?' · '+item.geography:''}</p>
    <p>{item.text}</p>
    <details><summary>Source details</summary>
      <p>{item.citation.section??'Source entry'}{item.citation.page!=null?' · Page '+item.citation.page:''}</p>
      {item.citation.source_id&&<p>Source ID <code>{item.citation.source_id}</code></p>}
      {item.citation.license&&<SourceLink url={item.citation.license}>Source license</SourceLink>}
    </details>
  </li>)}</ul>
}
type MarketRecord={observed_on:string;modal:string;grade:string;provenance:{source_url:string;freshness:string}}
type Pair={first:MarketRecord|null;second:MarketRecord|null;second_minus_first_modal:string|null}
type ArchiveTrace={cards:{title:string;text:string;sources:{source_url:string;freshness:string}[]}[]}
function ArchivedPrice({record,label}:{record:MarketRecord|null;label:string}) {
  return record?<p>{label} · {record.observed_on} · {money(record.modal)} per quintal · Grade {record.grade}
    {' · '}<SourceLink url={record.provenance.source_url}>Historical source</SourceLink></p>:<p>{label} has no exact observation.</p>
}
function MarketDetails({data}:{data:Pair|ArchiveTrace}) {
  return 'cards' in data?<>{data.cards.map(card=><article key={card.title}>
    <h4>{card.title}</h4><p>{card.text}</p>
    {card.sources.map((source,index)=><p key={source.source_url+index}><SourceLink url={source.source_url}>Historical source</SourceLink>
      {' · '}{source.freshness}</p>)}
  </article>)}</>:<>
    <ArchivedPrice record={data.first} label="First mandi"/>
    <ArchivedPrice record={data.second} label="Second mandi"/>
    <p>Second minus first {money(data.second_minus_first_modal)} per quintal.</p>
  </>
}
function FinanceDetails({value}:{value:Context}) {
  return <dl className="replay-metrics">
    <Metric name="Recorded budget" value={money(value.allocated_budget_inr)}/>
    <Metric name="Remaining budget" value={money(value.remaining_budget_inr)}/>
    <Metric name="Recorded cultivation costs" value={money(value.cultivation_expenses_inr)}/>
    <Metric name="Recorded selling costs" value={money(value.selling_expenses_inr)}/>
    <Metric name="Available stock" value={kilos(value.available_kg)}/>
    <Metric name="Recorded gross sales" value={money(value.recorded_sales_inr)}/>
    <Metric name="Payments received" value={money(value.received_payments_inr)}/>
    <Metric name="Outstanding buyer payments" value={money(value.outstanding_inr)}/>
  </dl>
}
type FarmFact={farm_name:string;plot_name:string|null;farm_area_m2:string;plot_area_m2:string|null;crop:string|null;
  stage:string|null;expected_harvest_date:string|null}
function Details({finding}:{finding:ToolFinding}) {
  const value=finding.result
  if(!value) return null
  switch(finding.tool) {
    case 'farm': {
      const farm=value as FarmFact
      return <p>{farm.farm_name}{farm.plot_name?' · '+farm.plot_name:''} · {number(farm.plot_area_m2??farm.farm_area_m2)} m²
        {farm.crop?' · '+farm.crop+' · Stage '+(farm.stage??'unknown'):''}
        {farm.expected_harvest_date?' · Recorded expected harvest '+farm.expected_harvest_date:''}</p>
    }
    case 'finance': return <FinanceDetails value={value as Context}/>
    case 'selling': return <SellingPlannerResults result={value as PlannerResult}/>
    case 'cultivation': return <ComparisonResults result={value as Comparison}/>
    case 'budget': return <BudgetResults result={value as BudgetAnswer}/>
    case 'knowledge': return <Sources items={(value as {passages:Evidence[]}).passages}/>
    case 'schemes': {
      const directory=value as {schemes:{code:string;title:string;department:string;verified_on:string;review_due:boolean;url:string}[]}
      return <ul>{directory.schemes.map(item=><li key={item.code}><SourceLink url={item.url}>{item.title}</SourceLink>
        {' · '}{item.department} · Reviewed {item.verified_on}{item.review_due?' · Recheck the current requirements':''}</li>)}</ul>
    }
    case 'market': return <MarketDetails data={value as Pair|ArchiveTrace}/>
    case 'health': {
      const health=value as {crop:string;recorded_stage:string}
      return <p>Farmer-reported {health.crop} stage: {health.recorded_stage}. Leaf screening is research only.</p>
    }
  }
}
export default function FarmReviewResults({result}:{result:ReviewResult}) {
  const {t}=useLocale()
  const groups=new Map<string,ReviewResult['activities']>()
  for(const activity of result.activities){
    const same=groups.get(activity.category)??[]
    same.push(activity)
    groups.set(activity.category,same)
  }
  return <section className="farm-review-enter" aria-label="Proposed review activities">
    <h3>{t(statuses[result.status]??'Farm review result')}</h3>
    <p role="status">{result.explanation} This preview is unsaved.</p>
    {[...groups].map(([category,activities])=><div key={category} className="review-category">
      <h4>{t(categories[category]??category)}</h4>
      <div className="farm-review-grid">{activities.map((item,index)=><article className="farm-review-card" key={item.source_tool+'-'+index}>
      <h5>{item.title}</h5>
      <p><strong>{priorities[item.priority]}</strong> · {categories[item.category]}</p>
      <p>{item.reason}</p>
      {item.financial_amount_inr!==null&&<p>Amount for review {money(item.financial_amount_inr)}</p>}
      <details><summary>Why this appears</summary>
        <p>From {toolNames[item.source_tool]}. {item.review_timing}</p>
        {item.review_by&&<p>Recorded review date {item.review_by}</p>}
        {item.prerequisites.length>0&&<ul>{item.prerequisites.map(value=><li key={value}>{value}</li>)}</ul>}
        <p>{item.limitation}</p>
      </details>
    </article>)}</div></div>)}
    {result.tools.length>0&&<details className="farm-review-checks"><summary>Which checks contributed?</summary>
      {result.tools.map(item=><section key={item.tool} aria-label={toolNames[item.tool]}>
        <h4>{toolNames[item.tool]}</h4><p><strong>{t(labels[item.status])}</strong> · {item.detail}</p>
        <Details finding={item}/>
      </section>)}
    </details>}
  </section>
}
