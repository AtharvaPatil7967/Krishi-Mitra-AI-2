"""Offline interval sidecar for a baseline issue. No collection or issuance scheduler."""
from datetime import timedelta
from decimal import Decimal
import sqlite3
import sys
from k2_common import ROOT,experiment
from mandi_prospective import digest


def attach(ledger,key,version,forecast,lower,upper):
    with ledger.db:
        ledger.db.execute('BEGIN IMMEDIATE')
        now=ledger.now()
        at,row=next((t,r) for k,t,r in ledger.records('forecast') if k==key)
        values=[Decimal(str(v)) for v in (lower,forecast,upper)]
        if (at!=now or not version.strip() or not all(v.is_finite() for v in values)
                or not 0<=values[0]<=values[1]<=values[2]):
            raise ValueError('Invalid bounds or issue cutoff')
        ledger.append('research_interval',digest(['research_interval',key]),
            dict(issue=key,model=version,point=str(forecast),interval=[str(lower),str(upper)],
                 baseline=row['predictions'],target=row['target'],exact=row['exact']),now)


def inspect(ledger,key):
    _,issued,row=next(x for x in ledger.records('research_interval') if x[2]['issue']==key)
    actual=next((v['actual'] for _,_,v in ledger.records('settlement') if v['forecast_id']==key),None)
    cohort=[(t,r) for _,t,r in ledger.records('forecast') if r['exact']==row['exact'] and
            r['horizon']==next(i['horizon'] for k,_,i in ledger.records('forecast') if k==key)]
    return dict(**row,issued=issued.isoformat(),matched=actual is not None,actual=actual,
                paired=actual is not None,minimum_days_elapsed=(ledger.now()-min(t for t,_ in cohort)).days>=90)


def run():
    sys.path.insert(0,str(ROOT/'backend/tests'))
    from test_mandi_prospective import run as fixture,quote,SERIES
    context=fixture.__wrapped__()
    ledger,clock=next(context)
    try:
        ledger.ingest([quote(i) for i in range(1,8)])
        key,_=ledger.issue(SERIES,1)
        for bounds in [(130,120,110),('NaN',110,130)]:
            try: attach(ledger,key,'fixture',*bounds)
            except ValueError: continue
            raise AssertionError('Invalid interval')
        attach(ledger,key,'fixture',120,110,130)
        assert not inspect(ledger,key)['matched']
        try: attach(ledger,key,'fixture',120,110,130)
        except sqlite3.IntegrityError: pass
        else: raise AssertionError('Duplicate issuance')
        clock[0]+=timedelta(days=1)
        ledger.ingest([quote(8)])
        ledger.settle(key)
        state=inspect(ledger,key)
        assert Decimal(state['actual'])==120 and state['paired'] and not state['minimum_days_elapsed']
        return dict(synthetic=True,exact_match=True,interval_frozen=True,release_eligible=False)
    finally:
        context.close()


if __name__=='__main__':
    experiment('ledger',run)

