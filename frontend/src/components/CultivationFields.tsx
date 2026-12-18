import { useLocale } from '../locales'
import type { ReactNode } from 'react'
import { units } from './financeForms'
import CultivationPrice from './CultivationPrice'
import { areaUnits,crops,expenseLabels,resources,type CandidateDraft,type Crop,type ResourceDraft } from './cultivationTypes'
import type { Quote } from './sellingPlannerTypes'

type InputProps={label:string;value:string;change:(value:string)=>void;required?:boolean;disabled?:boolean}
export function Numeric({label,value,change,required,disabled,min='0',max}:InputProps&{min?:string;max?:string}) {
  const {t}=useLocale()
  return <label>{t(label)}<input type="number" step="any" min={min} max={max} required={required} disabled={disabled}
    value={value} onChange={event=>change(event.target.value)}/></label>
}
export function Choice({label,value,change,options,disabled,placeholder}:InputProps&{
  options:Record<string,string>;placeholder?:string
}) {
  const {t}=useLocale()
  return <label>{t(label)}<select value={value} disabled={disabled} onChange={event=>change(event.target.value)}>
    {placeholder&&<option value="">{t(placeholder)}</option>}
    {Object.entries(options).map(([key,text])=><option key={key} value={key}>{t(text)}</option>)}
  </select></label>
}
export function Resources({legend,values,change}:{legend:string;values:ResourceDraft;change:(values:ResourceDraft)=>void}) {
  return <fieldset className="cultivation-fields"><legend>{legend}</legend>
    {Object.entries(resources).map(([key,label])=>{
      const resource=key as keyof ResourceDraft
      return <Numeric key={key} label={label} value={values[resource]} change={value=>change({...values,[resource]:value})}/>
    })}
  </fieldset>
}
function Group({name,children}:{name:string;children:ReactNode}) {
  return <div className="cultivation-details"><strong>{name}</strong><div className="cultivation-fields">{children}</div></div>
}
export function CandidateFields({row,index,change,remove}:{row:CandidateDraft;index:number;
  change:(next:Partial<CandidateDraft>)=>void;remove?:()=>void}) {
  return <fieldset className="cultivation-card"><legend>Crop option {index+1}</legend>
    <div className="cultivation-fields">
      <Choice label="Candidate crop" value={row.crop} options={crops}
        change={crop=>change({crop:crop as Crop,quote:undefined,variety:'',grade:'',confirmed:false})}/>
      <Numeric label="Land needed" value={row.land} min="0.000001" required change={land=>change({land})}/>
      <Choice label="Land unit" value={row.areaUnit} options={areaUnits} change={areaUnit=>change({areaUnit})}/>
      <Numeric label="Expected whole harvest" value={row.yieldTotal} change={yieldTotal=>change({yieldTotal})}/>
      <Choice label="Harvest unit" value={row.yieldUnit} options={units} change={yieldUnit=>change({yieldUnit})}/>
      <Numeric label="Saleable quantity before storage loss" value={row.saleable} change={saleable=>change({saleable})}/>
      <Choice label="Saleable quantity unit" value={row.saleableUnit} options={units} change={saleableUnit=>change({saleableUnit})}/>
      <Numeric label="Expected storage loss (%)" value={row.loss} max="100" change={loss=>change({loss})}/>
    </div>
    <Resources legend="Resources this crop would need" values={row.resources} change={resources=>change({resources})}/>
    <details><summary>Itemize cultivation and selling costs</summary>
      <p>Enter expected costs for the full crop option. Confirm this list to use it. Unfilled items in a confirmed list count as ₹0.</p>
      <div className="cultivation-fields">
        {Object.entries(expenseLabels).map(([key,label])=><Numeric key={key} label={label+' (₹)'} value={row.costs[key]??''}
          change={value=>change({costs:{...row.costs,[key]:value},costsReviewed:false})}/>)}
      </div>
      <label><input type="checkbox" checked={row.costsReviewed} onChange={event=>change({costsReviewed:event.target.checked})}/>
        Use this list as the complete estimate for cultivation and selling costs</label>
    </details>
    {!row.quote&&<Group name="Manual price assumption">
      <Numeric label="Assumed selling price (₹)" value={row.price} change={price=>change({price})}/>
      <Choice label="Price unit" value={row.priceUnit} options={{INR_PER_QUINTAL:'Per quintal',INR_PER_KG:'Per kilogram'}}
        change={priceUnit=>change({priceUnit:priceUnit as Quote['unit']})}/>
    </Group>}
    <CultivationPrice key={row.crop} row={row} change={change}/>
    {remove&&<button type="button" onClick={remove}>Remove crop option {index+1}</button>}
  </fieldset>
}
