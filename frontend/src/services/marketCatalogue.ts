import { requestJson } from './request'
export type Entity = { id: string; name: string; parent_id: string | null }
type Discovery = { items: Entity[]; next_offset: number | null }
const base='/api/v1/'
async function discover(path: string, signal: AbortSignal) {
  const items: Entity[] = []
  let offset: number | null = 0
  while (offset !== null) {
    const page: Discovery = await requestJson(base + path + '?limit=100&offset=' + offset, { signal, label: 'Market catalogue' })
    items.push(...page.items)
    offset = page.next_offset
  }
  return items.sort((a, b) => a.name.localeCompare(b.name))
}


function load(signal:AbortSignal){
  return Promise.all(['commodities','markets','varieties'].map(path=>discover(path,signal)))
}

// Only public identifiers are prefetched. A failed or abandoned navigation expires quickly.
let pending:{request:ReturnType<typeof load>;control:AbortController}|undefined
export function prepareCatalogue(){
  if(pending)return
  const control=new AbortController()
  const request=load(control.signal)
  pending={request,control}
  void request.catch(()=>{if(pending?.request===request)pending=undefined})
  window.setTimeout(()=>{
    if(pending?.request===request){control.abort();pending=undefined}
  },5000)
}

export function marketCatalogue(signal:AbortSignal){
  const prepared=pending
  pending=undefined
  if(!prepared)return load(signal)
  signal.addEventListener('abort',()=>prepared.control.abort(),{once:true})
  return prepared.request
}
