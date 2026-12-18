import hashlib,json,re
from datetime import datetime,date,timezone
from decimal import Decimal,InvalidOperation
from zoneinfo import ZoneInfo

def canonical(*parts):
    return hashlib.sha256(json.dumps([re.sub(r"\s+"," ",str(x).strip().casefold()) for x in parts]).encode()).hexdigest()[:32]

def clean_records(rows,unit):
    accepted=[];rejected=[];duplicates=0;seen=set();warnings=[]
    for i,row in enumerate(rows):
        try:
            required=['state','district','market','commodity','arrival_date','min_price','max_price','modal_price']
            if any(row.get(k) is None or not str(row[k]).strip() for k in required): raise ValueError('missing_required_field')
            observed=datetime.strptime(row['arrival_date'],'%d/%m/%Y').date()
            if observed>datetime.now(ZoneInfo('Asia/Kolkata')).date(): raise ValueError('future_observation')
            if unit not in ('INR_PER_QUINTAL','INR_PER_KG'): raise ValueError('unknown_unit')
            lo,mid,hi=[Decimal(str(row[k]))*(100 if unit=='INR_PER_KG' else 1) for k in ['min_price','modal_price','max_price']]
            if any(not v.is_finite() or v>=Decimal('1e14') or v.as_tuple().exponent < -4 for v in [lo,mid,hi]): raise ValueError('invalid_numeric')
            if not 0<=lo<=mid<=hi: raise ValueError('invalid_price_order')
            if lo==0 or mid==0 or hi==0:raise ValueError('zero_price_review')
            if hi>1000000:raise ValueError('extreme_price_review')
            r={'market_id':canonical(row['state'],row['district'],row['market']),'commodity_id':canonical(row['commodity']),'variety_id':canonical(row['commodity'],row['variety']) if row.get('variety') else None,'observed_on':observed.isoformat(),'minimum':str(lo),'modal':str(mid),'maximum':str(hi),'grade':row.get('grade'),'original_unit':unit}
            r['source_record_key']=canonical(row['state'],row['district'],row['market'],row['commodity'],row.get('variety'),row.get('grade'),observed)
            digest=hashlib.sha256(json.dumps(r,sort_keys=True).encode()).hexdigest()
            if digest in seen: duplicates+=1;continue
            seen.add(digest);r['record_hash']=digest;r['raw']=row;accepted.append(r)
            if mid==0: warnings.append({'row':i,'reason':'zero_price_review'})
        except (ValueError,TypeError,InvalidOperation) as e: rejected.append({'row':i,'reason':str(e),'raw':row})
    series={}
    for r in accepted:
        key='|'.join([r['commodity_id'],r['market_id'],r['variety_id'] or 'unknown']);series.setdefault(key,[]).append(r['observed_on'])
    summaries={}
    for key,dates in series.items():
        dates=sorted(set(dates));gaps=[{'from':a,'to':b,'unobserved_calendar_days':(date.fromisoformat(b)-date.fromisoformat(a)).days-1} for a,b in zip(dates,dates[1:]) if (date.fromisoformat(b)-date.fromisoformat(a)).days>1]
        summaries[key]={'unique_dates':len(dates),'earliest':dates[0],'latest':dates[-1],'gaps':gaps,'gap_classification':'unexplained; trading calendar unverified','forecast_ready':False}
    return accepted,{'raw_count':len(rows),'accepted_count':len(accepted),'rejected_count':len(rejected),'duplicates':duplicates,'quarantine':rejected,'warnings':warnings,'series':summaries}
