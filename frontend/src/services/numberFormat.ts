const indian=new Intl.NumberFormat('en-IN')
const calendar=new Intl.DateTimeFormat('en-IN',{timeZone:'Asia/Kolkata',year:'numeric',month:'2-digit',day:'2-digit'})

export function today() {
  const parts=Object.fromEntries(calendar.formatToParts().map(part=>[part.type,part.value]))
  return [parts.year,parts.month,parts.day].join('-')
}
export function number(value:string,minimum=0) {
  const [base,exponent]=value.toLowerCase().split('e')
  const [whole,fraction='']=base.replace(/^-/, '').split('.')
  const digits=whole+fraction
  const split=whole.length+Number(exponent??0)
  const integer=split<=0?'0':digits.slice(0,split).padEnd(split,'0')
  const decimals=(split<0?'0'.repeat(-split)+digits:digits.slice(split)).replace(/0+$/,'').padEnd(minimum,'0')
  return (value.startsWith('-')?'−':'')+indian.format(BigInt(integer||'0'))+(decimals?'.'+decimals:'')
}
export const money=(value:string|null)=>value===null?'Unavailable':'₹'+number(value,2)
export const kilos=(value:string)=>number(value)+' kg'
export const pct=(value:string|null)=>value===null?'Unavailable':number(value)+'%'
