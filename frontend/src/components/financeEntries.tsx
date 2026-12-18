import { useState } from 'react'
import { cash,categories,Form,kilos,kinds,Loading,money,notes,number,onDate,Pager,post,quantity,reason,unit,useLedger,
  type Draft,type Field,type Ledger } from './financeForms'

export type BudgetVersion={id:string;revision:number;allocated_inr:string;estimated_future_inr:string|null;alert_percent:number;reason:string|null}
type Expense={id:string;revision:number;category:string;amount_inr:string;occurred_on:string;paid_on:string|null;
  notes:string|null;reason:string|null;sale_id:string|null;action:'created'|'corrected'|'reversed'}
type Stock={id:string;kind:string;occurred_on:string;quantity:string;unit:string;damaged_kg:string;saleable_kg:string|null}
type Sale={id:string;occurred_on:string;quantity:string;unit:string;unit_price_inr:string;price_unit:string;gross_inr:string;
  selling_costs_inr:string;paid_inr:string;outstanding_inr:string;payment_status:'pending'|'partial'|'paid';buyer:string|null}
type Payment={id:string;occurred_on:string;amount_inr:string;reversed_at:string|null;reversal_reason:string|null}
const sellingCategories=new Set(['storage','transportation','market_charges','selling_other'])
const expenseFields=():Field[]=>[
  {key:'category',label:'Expense category',choices:categories,required:true},cash('amount_inr','Expense amount (₹)'),
  onDate('occurred_on','Expense date'),{key:'paid_on',label:'Fully paid on (optional)',type:'date'},notes,
]

export function BudgetEditor({ledger,current,refreshing}:{ledger:Ledger;current:BudgetVersion|null;refreshing:boolean}) {
  const [page,setPage]=useState(0)
  const history=useLedger<BudgetVersion[]>(ledger.root+'/budget?offset='+page*30,ledger.revision)
  const fields:Field[]=[cash('allocated_inr','Approved budget (₹)',true),
    {...cash('estimated_future_inr','Estimated future expenses (optional ₹)',true),required:false,defaultValue:undefined},
    {key:'alert_percent',label:'Alert at (%)',type:'number',min:'1',max:'100',step:'1',defaultValue:'80',required:true},
    {...reason,required:false,label:'Reason (optional)'}]
  return <section aria-label="Seasonal budget">
    {!ledger.archived && <Form key={current?.revision} fields={fields} label="Save budget" disabled={refreshing}
      values={current?{allocated_inr:current.allocated_inr,estimated_future_inr:current.estimated_future_inr,alert_percent:String(current.alert_percent)}:undefined}
      onSave={async(draft,id)=>{await ledger.send('/budget',{...draft,alert_percent:Number(draft.alert_percent),
        expected_revision:current?.revision??0,request_id:id})}}/>}
    <h4>Budget history</h4>
    {history.data?<>
      {history.data.length?<ul>{history.data.map(row=><li key={row.id}>
        Revision {row.revision} · {money(row.allocated_inr)} · Alert at {row.alert_percent}%{row.reason && ' · '+row.reason}
      </li>)}</ul>:<p>No budget has been recorded.</p>}
      <Pager page={page} count={history.data.length} go={setPage}/>
    </>:<Loading message="Loading budgets…" error={history.error}/>}
  </section>
}

function ExpenseHistory({ledger,row}:{ledger:Ledger;row:Expense}) {
  const [page,setPage]=useState(0)
  const history=useLedger<Expense[]>(ledger.root+'/expenses/'+row.id+'/history?offset='+page*30,ledger.revision)
  return history.data?<><ul>{history.data.map(item=><li key={item.revision}>
    Revision {item.revision} · {item.action} · {money(item.amount_inr)}{item.reason && ' · '+item.reason}
  </li>)}</ul><Pager page={page} count={history.data.length} go={setPage}/></>:<Loading message="Loading history…" error={history.error}/>
}
function ExpenseEntry({ledger,row}:{ledger:Ledger;row:Expense}) {
  const [history,setHistory]=useState(false)
  const path='/expenses/'+row.id
  return <article className="finance-entry">
    <strong>{categories[row.category]} · {money(row.amount_inr)}</strong>
    <p>{row.occurred_on} · {row.action==='reversed'?'Reversed':row.paid_on?'Paid on '+row.paid_on:'Unpaid'}
      {row.sale_id && ' · Linked sale cost'}</p>
    {row.notes && <p>{row.notes}</p>}
    {!ledger.archived && row.action!=='reversed' && <>
      <details><summary>Correct expense</summary><Form fields={[...expenseFields(),reason]} label="Save expense correction"
        values={{category:row.category,amount_inr:row.amount_inr,occurred_on:row.occurred_on,paid_on:row.paid_on,notes:row.notes}}
        onSave={async(draft,id)=>{await ledger.send(path,{...draft,expected_revision:row.revision,request_id:id},'PUT')}}/></details>
      <details><summary>Reverse expense</summary><Form fields={[reason]} label="Confirm expense reversal"
        onSave={async(draft,id)=>{await ledger.send(path+'/reverse',{...draft,expected_revision:row.revision,request_id:id})}}/></details>
    </>}
    <button type="button" aria-expanded={history} onClick={()=>setHistory(!history)}>{history?'Hide history':'Show expense history'}</button>
    {history && <ExpenseHistory ledger={ledger} row={row}/>}
  </article>
}
export function ExpenseEditor({ledger}:{ledger:Ledger}) {
  const [page,setPage]=useState(0)
  const [filter,setFilter]=useState('')
  const expenses=useLedger<Expense[]>(ledger.root+'/expenses?offset='+page*30+filter,ledger.revision)
  async function apply(draft:Draft) {
    if (draft.from_on && draft.to_on && draft.from_on>draft.to_on) throw new Error('The end date must be on or after the start date.')
    const params=new URLSearchParams()
    for(const [key,value] of Object.entries(draft)) if(value) params.set(key,value)
    setPage(0)
    setFilter(params.size?'&'+params:'')
  }
  return <section aria-label="Expense ledger">
    {!ledger.archived && <details open><summary>Add expense</summary>
      <Form fields={expenseFields()} label="Save expense" onSave={post(ledger,'/expenses')}/></details>}
    <details><summary>Filter expenses</summary><Form reset={false} response="Filters applied." fields={[
      {key:'category',label:'Category filter',choices:categories},{key:'from_on',label:'From date',type:'date'},
      {key:'to_on',label:'To date',type:'date'}]} label="Apply expense filters" onSave={apply}/></details>
    {expenses.data?<>
      {!expenses.data.length && <p>No expenses match this page.</p>}
      {expenses.data.map(row=><ExpenseEntry key={row.id+row.revision} ledger={ledger} row={row}/>)}
      <Pager page={page} count={expenses.data.length} go={setPage}/>
    </>:<Loading message="Loading expenses…" error={expenses.error}/>}
  </section>
}
export function StockEditor({ledger}:{ledger:Ledger}) {
  const [page,setPage]=useState(0)
  const stock=useLedger<Stock[]>(ledger.root+'/harvests?offset='+page*30,ledger.revision)
  return <section aria-label="Harvest and inventory">
    {!ledger.archived && <details open><summary>Record harvest or stock</summary>
      <p>Use opening inventory for produce already on hand before entering any other stock or sales for this cycle.</p>
      <Form fields={[
        {key:'kind',label:'Record type',choices:{harvest:'Harvest',opening:'Opening inventory',loss:'Stock loss'},defaultValue:'harvest'},
        onDate('occurred_on','Stock date'),quantity('quantity','Recorded quantity'),unit('unit','Quantity unit'),
        quantity('damaged','Damaged quantity from harvest',true),notes,
      ]} label="Save stock record" onSave={post(ledger,'/harvests')}/>
    </details>}
    {stock.data?<>
      {stock.data.length?<ul>{stock.data.map(row=><li key={row.id}>{kinds[row.kind]} · {row.occurred_on} · {number(row.quantity)} {row.unit}
        {row.saleable_kg!==null && ' · Saleable '+kilos(row.saleable_kg)+' · Damaged '+kilos(row.damaged_kg)}</li>)}</ul>
      :<p>No stock recorded.</p>}
      <Pager page={page} count={stock.data.length} go={setPage}/>
    </>:<Loading message="Loading stock records…" error={stock.error}/>}
  </section>
}
function PaymentEditor({ledger,sale}:{ledger:Ledger;sale:Sale}) {
  const [page,setPage]=useState(0)
  const path='/sales/'+sale.id+'/payments'
  const payments=useLedger<Payment[]>(ledger.root+path+'?offset='+page*30,ledger.revision)
  return <section aria-label="Payments">
    {!ledger.archived && sale.payment_status!=='paid' && <Form fields={[
      onDate('occurred_on','Payment date'),cash('amount_inr','Amount received (₹)'),notes,
    ]} label="Save payment" onSave={post(ledger,path)}/>}
    {payments.data?<>
      {!payments.data.length && <p>No payments recorded.</p>}
      {payments.data.map(payment=><div key={payment.id}><p>{payment.occurred_on} · {money(payment.amount_inr)}
        {payment.reversed_at && ' · Reversed · '+payment.reversal_reason}</p>
        {!ledger.archived && !payment.reversed_at && <details><summary>Reverse payment</summary>
          <Form fields={[reason]} label="Confirm payment reversal" onSave={post(ledger,'/payments/'+payment.id+'/reverse')}/>
        </details>}
      </div>)}
      <Pager page={page} count={payments.data.length} go={setPage}/>
    </>:<Loading message="Loading payments…" error={payments.error}/>}
  </section>
}
function SaleEntry({ledger,sale}:{ledger:Ledger;sale:Sale}) {
  const [payments,setPayments]=useState(false)
  return <article className="finance-entry">
    <strong>{money(sale.gross_inr)} · {sale.payment_status}</strong>
    <p>{sale.occurred_on} · {number(sale.quantity)} {sale.unit} at {money(sale.unit_price_inr)} per {sale.price_unit}
      {sale.buyer && ' · '+sale.buyer}</p>
    <p>Recorded charges {money(sale.selling_costs_inr)} · Received {money(sale.paid_inr)} · Outstanding {money(sale.outstanding_inr)}</p>
    <button type="button" aria-expanded={payments} onClick={()=>setPayments(!payments)}>{payments?'Hide payments':'Manage payments'}</button>
    {payments && <PaymentEditor ledger={ledger} sale={sale}/>}
  </article>
}
function RecordSale({ledger}:{ledger:Ledger}) {
  const available=useLedger<Expense[]>(ledger.root+'/expenses?limit=100',ledger.revision)
  const fields:Field[]=[
    onDate('occurred_on','Sale date'),quantity('quantity','Sold quantity'),unit('unit','Sold quantity unit'),
    cash('unit_price_inr','Selling price (₹)'),unit('price_unit','Price is per'),
    {key:'buyer',label:'Mandi or buyer (optional)',length:120},
    cash('transport_inr','New transport cost (₹)',true),cash('market_fees_inr','New market fees (₹)',true),
    cash('other_selling_inr','New other selling cost (₹)',true),
    {key:'costs_paid_on',label:'New charges fully paid on (optional)',type:'date'},
    cash('initial_amount','Payment already received (₹)',true),
    {...onDate('initial_day','Date of first payment'),required:false},notes,
  ]
  const eligible=available.data?.filter(row=>row.action!=='reversed' && !row.sale_id && sellingCategories.has(row.category))
  return <Form fields={fields} label="Save sale" onSave={async(draft,id,form)=>{
    const {initial_amount,initial_day,...sale}=draft
    const paid=Number(initial_amount)>0
    if(paid && !initial_day) throw new Error('Enter the date you received the first payment.')
    await ledger.send('/sales',{...sale,request_id:id,linked_expense_ids:form.getAll('linked_expense'),
      initial_payment:paid?{amount_inr:initial_amount,occurred_on:initial_day}:null})
  }}>
    <details className="finance-links"><summary>Link existing selling expenses</summary>
      <p>Link an existing expense or enter a new charge for that category.</p>
      {available.error && <p role="alert">{available.error}</p>}
      {eligible?.length===0 && <p>No eligible unlinked costs among the latest 100 expenses.</p>}
      {eligible?.map(row=><label key={row.id} className="finance-check"><input type="checkbox" name="linked_expense" value={row.id}/>
        <span>{categories[row.category]} · {money(row.amount_inr)} · {row.occurred_on}</span></label>)}
    </details>
  </Form>
}
export function SaleEditor({ledger}:{ledger:Ledger}) {
  const [page,setPage]=useState(0)
  const sales=useLedger<Sale[]>(ledger.root+'/sales?offset='+page*30,ledger.revision)
  return <section aria-label="Sales and payments">
    {!ledger.archived && <details open><summary>Record sale</summary><RecordSale ledger={ledger}/></details>}
    {sales.data?<>
      {!sales.data.length && <p>No sales recorded.</p>}
      {sales.data.map(sale=><SaleEntry key={sale.id} ledger={ledger} sale={sale}/>)}
      <Pager page={page} count={sales.data.length} go={setPage}/>
    </>:<Loading message="Loading sales…" error={sales.error}/>}
  </section>
}
