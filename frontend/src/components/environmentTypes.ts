import { requestJson } from '../services/request'

export type Scope={farm_id:string;plot_id:string;cycle_id:string;crop:string;stage:string;title:string}
export const envPath=(scope:Scope,leaf:string)=>'/api/v1/farm/environment/'+[scope.farm_id,scope.plot_id,scope.cycle_id].join('/')+'/'+leaf
export const ownedHeaders={'X-KM-Farm':'1'}
export function owned<T>(scope:Scope,leaf:string,signal:AbortSignal,body?:unknown,method?:'POST'|'PUT') {
  return requestJson<T>(envPath(scope,leaf),{credentials:'include',signal,body,method,headers:ownedHeaders,label:'Private environmental records'})
}
export type Weather={availability:string;data_type:string|null;provider:string|null;location_reference:string|null;retrieved_at:string|null;
  model_issued_at:string|null;reference_et_mm:string|null;note:string;snapshot:null|{
    snapshot_id:string;points:{valid_at:string;temperature_c:number;humidity_percent:number;rainfall_mm:number;wind_kmh:number}[]
    sources:{source_url:string;license:string}[]}}
export type Outcome={label:string;etc_mm:string|null;crop_water_l:string|null;net_required_l:string|null;gross_required_l:string|null;
  available_l:string|null;shortfall_l:string|null;estimated_cost_inr:string|null;budget_inr:string|null;budget_shortfall_inr:string|null;
  water_status:string;budget_status:string;missing:string[];balance:{final_water_mm:string;overflow_mm:string}|null}
export type Water={area_m2:string|null;area_source:string;budget_source:string;scenarios:Outcome[];limitations:string[]}
export type Irrigation={id:string;revision:number;occurred_on:string;applied:{amount:string;unit:string};litres:string;method:string;
  duration_minutes:number|null;observed_rainfall_mm:string|null;cost_inr:string|null;notes:string|null}
export type Observation={id:string;revision:number;observed_on:string;condition:string;symptoms:string|null;notes:string|null;
  follows_id:string|null;follow_up_on:string|null;plant_tag:string|null;has_photo:boolean}
export type FarmContext={farm_name:string;plot_name:string;crop:string;stage:string;cultivated_area_m2:string;soil:string|null;irrigation:string|null}
export const methods={drip:'Drip',sprinkler:'Sprinkler',surface:'Surface',manual:'Manual',other:'Other'}
export const conditions={no_visible_concern:'No visible concern',visible_change:'Visible change',uncertain:'Uncertain'}
export const units={litre:'Litres',m3:'Cubic metres'}
export const areaUnits={m2:'Square metres',ha:'Hectares',acre:'Acres'}
export const cropLabels={tomato:'Tomato',potato:'Potato',onion:'Onion',cabbage:'Cabbage',brinjal:'Brinjal'}
export const stageLabels={unknown:'Unknown',sown:'Sown',seedling:'Seedling',vegetative:'Vegetative',flowering:'Flowering',fruiting:'Fruiting',harvest:'Harvest'}
