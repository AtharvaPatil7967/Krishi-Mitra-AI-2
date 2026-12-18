import { API_BASE_URL } from './api'

export type FarmSelection={farm_id:string;cycle_id?:string;historical_cycle_ids?:string[]}
export type ReviewScope={selection:FarmSelection;plot_id?:string;title?:string;crop?:string;stage?:string}
export type ReviewDraft={selling?:unknown;cultivation?:unknown;budget?:unknown;cultivation_budget_source?:'manual'|'remaining_cycle';budget_question_source?:'manual'|'remaining_cycle'}
export type ReviewTool='farm'|'finance'|'market'|'selling'|'cultivation'|'budget'|'knowledge'|'schemes'|'health'|'weather'|'irrigation'
export type ToolFinding={tool:ReviewTool;status:string;detail:string;result?:unknown}
export type Activity={title:string;reason:string;category:string;priority:string;source_tool:ReviewTool;
  prerequisites:string[];review_by:string|null;review_timing:string;financial_amount_inr:string|null;limitation:string}
export type ReviewResult={status:string;explanation:string;activities:Activity[];tools:ToolFinding[]}
type Event={event:'started';cancellation_token:string}
  | {event:'tool_started'|'tool_finished';tool:ReviewTool;status?:string}
  | {event:'finished';result:ReviewResult}

export async function streamFarmReview(body:unknown,scope:ReviewScope|undefined,signal:AbortSignal,receive:(event:Event)=>void,environmental=false) {
  const path=environmental?(scope?'/api/v1/farm/environment/review':'/api/v1/environment/review'):scope?'/api/v1/farm/manager/review':'/api/v1/decisions/farm-manager'
  const response=await fetch(API_BASE_URL+path+'?stream=true',{
    method:'POST',cache:'no-store',signal,
    headers:{'Content-Type':'application/json',...(scope?{'X-KM-Farm':'1'}:{})},
    ...(scope?{credentials:'include' as const}:{}),body:JSON.stringify(body),
  })
  if(!response.ok) {
    const payload=await response.json().catch(()=>null)
    throw new Error(payload?.error?.message??'The farm review service could not open.')
  }
  if(!response.body||!response.headers.get('content-type')?.startsWith('application/x-ndjson')) {
    throw new Error('The farm review returned an unexpected stream.')
  }
  const reader=response.body.pipeThrough(new TextDecoderStream()).getReader()
  let buffer='',complete=false
  try {
    for(;;) {
      const {done,value}=await reader.read()
      if(done) break
      buffer+=value
      if(buffer.length>1024*1024) throw new Error('The review data exceeded its size limit.')
      const lines=buffer.split('\n')
      buffer=lines.pop()??''
      for(const line of lines) {
        if(!line) continue
        const event=JSON.parse(line) as Event
        if(event.event==='finished')complete=true
        receive(event)
      }
    }
    if(!complete) throw new Error('The review ended before the final result arrived.')
  } finally {
    await reader.cancel().catch(()=>undefined)
  }
}
