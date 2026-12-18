"""Private Phase C ledger. No network, scheduling, PostgreSQL writes or public routes."""
import argparse
import json
import sqlite3
from contextlib import closing
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal, InvalidOperation, localcontext
from hashlib import sha256
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

IST = ZoneInfo('Asia/Kolkata')
HORIZONS = (1, 3, 7, 14)
DIGEST = re.compile('[a-f0-9]{64}')
FIELDS = ('state','district','market','commodity','variety','grade')


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'))


def digest(value):
    return sha256(encoded(value).encode()).hexdigest()


def instant(value):
    result = datetime.fromisoformat(value)
    if result.utcoffset() is None:
        raise ValueError('An offset-aware timestamp is required')
    return result.astimezone(UTC)


def stamp(value):
    return value.astimezone(UTC).isoformat(timespec='microseconds')


def price(value):
    if not isinstance(value, str):
        raise ValueError('Prices must be decimal strings')
    try:
        number = Decimal(value)
    except InvalidOperation:
        raise ValueError('Invalid price') from None
    if not number.is_finite() or not 0 < number < Decimal('1e12') or number.as_tuple().exponent < -4:
        raise ValueError('Price outside allowed decimal precision or range')
    return number


def exact(series):
    if set(series) != set(FIELDS) or any(not isinstance(v,str) or not v.strip() for v in series.values()):
        raise ValueError('Complete exact identity required, including verified grade and variety')
    return [series[name] for name in FIELDS]


def https(value):
    url = urlsplit(value)
    return url.scheme == 'https' and url.hostname and not (url.username or url.password or url.query or url.fragment)


def verified_observations(policy, approved_series, receipts):
    from app.integrations.mandi import RESOURCE_ID, URL, review_pages, verify_receipt
    if (policy['source_id'] != RESOURCE_ID or policy['source_url'] != URL
            or not policy.get('policy_version') or not policy.get('access_evidence')
            or policy.get('retain_raw') is not True):
        raise ValueError('Approved OGD resource, collection access and raw retention required')
    pages = [(receipt, verify_receipt(receipt, raw, policy['policy_version'])) for receipt,raw in receipts]
    groups = {}
    for receipt, _ in pages:
        params = receipt['parameters']
        scope = tuple(sorted((k,v) for k,v in params.items() if k != 'offset'))
        groups.setdefault(scope, []).append(receipt)
    if not groups:
        raise ValueError('No receipts supplied')
    for group in groups.values():
        group.sort(key=lambda item:item['parameters']['offset'])
        total = group[0]['reported_total']
        version = group[0]['provider_version']
        offset = 0
        for receipt in group:
            if (receipt['parameters']['offset'] != offset or receipt['reported_total'] != total
                    or receipt['provider_version'] != version
                    or (receipt['returned_count'] == 0 and (offset or total))):
                raise ValueError('Incomplete or overlapping receipt pages')
            offset += receipt['returned_count']
        if offset != total:
            raise ValueError('Incomplete receipt collection')
    reviews = review_pages(pages)
    eligible, pending = [], 0
    for (receipt,_),rows in zip(pages,reviews):
        counts = {name:sum(row['status']==status for row in rows) for name,status in (
            ('accepted_count','diagnostic_observation'),('rejected_count','quarantined_observation'),
            ('duplicate_count','duplicate'))}
        if any(receipt.get(name) != count for name,count in counts.items()):
            raise ValueError('Receipt review counts do not match retained rows')
        for row in rows:
            if row['status'] != 'diagnostic_observation':
                continue
            if tuple(exact(row['series'])) not in approved_series:
                pending += 1
                continue
            minimum,modal,maximum = row['prices']
            eligible.append(dict(series=row['series'],observed_on=row['observed_on'],
                retrieved_at=receipt['retrieved_at'],unit=policy['unit'],source_url=URL,
                raw_sha256=receipt['sha256'],minimum=minimum,modal=modal,maximum=maximum,
                approval_status='approved_staged_observation'))
    return eligible, dict(pending_review=pending,
        quarantined=sum(row['status']=='quarantined_observation' for rows in reviews for row in rows),
        receipt_duplicates=sum(row['status']=='duplicate' for rows in reviews for row in rows))


class Ledger:
    def __init__(self, db, policy, clock=lambda:datetime.now(UTC)):
        self.db, self.policy, self.clock = db, policy, clock
        if (policy.get('status') != 'approved' or policy.get('unit_verification','resource_confirmed') != 'resource_confirmed' or not policy.get('rights_evidence')
                or not policy.get('unit_evidence') or not policy.get('reviewer')
                or not isinstance(policy.get('source_id'),str) or not policy['source_id'].strip()
                or not https(policy['source_url'])
                or policy['unit'] not in ('INR_PER_KG','INR_PER_QUINTAL')):
            raise ValueError('Approved source, exact units and documented rights are required')
        self.eligible = {tuple(exact(series)) for series in policy.get('eligible_series', [])}
        if not self.eligible:
            raise ValueError('No approved exact series in source policy')
        self.policy_hash = digest(policy)
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS events (
                seq INTEGER PRIMARY KEY, kind TEXT NOT NULL, event_id TEXT UNIQUE NOT NULL,
                recorded_at TEXT NOT NULL, data TEXT NOT NULL);
            CREATE TRIGGER IF NOT EXISTS immutable_event_update BEFORE UPDATE ON events
                BEGIN SELECT RAISE(ABORT,'Events are append-only'); END;
            CREATE TRIGGER IF NOT EXISTS immutable_event_delete BEFORE DELETE ON events
                BEGIN SELECT RAISE(ABORT,'Events are append-only'); END;
        """)
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            row = self.db.execute("SELECT event_id FROM events WHERE kind='protocol'").fetchone()
            if row and row[0] != self.policy_hash:
                raise ValueError('Source policy is frozen for this ledger')
            if not row:
                self.append('protocol',self.policy_hash,policy,self.now())

    def now(self):
        now = self.clock()
        if now.utcoffset() is None:
            raise ValueError('A trusted offset-aware clock is required')
        now = now.astimezone(UTC)
        last = self.db.execute('SELECT recorded_at FROM events ORDER BY seq DESC LIMIT 1').fetchone()
        if last and instant(last[0]) > now:
            raise ValueError('Clock moved backwards')
        return now

    def append(self, kind, event_id, data, now):
        self.db.execute('INSERT INTO events(kind,event_id,recorded_at,data) VALUES(?,?,?,?)',
                        (kind,event_id,stamp(now),encoded(data)))

    def records(self, kind):
        return [(key,instant(at),json.loads(data)) for key,at,data in self.db.execute(
            'SELECT event_id,recorded_at,data FROM events WHERE kind=? ORDER BY seq',(kind,))]

    def reviewed_identity(self, series):
        key = exact(series)
        if tuple(key) not in self.eligible:
            raise ValueError('Unapproved exact market, commodity, variety or grade')
        return key

    def ingest(self, rows):
        """Accept reviewed extracts from legacy policies. Official OGD requires retained receipts."""
        from app.integrations.mandi import RESOURCE_ID, URL
        if self.policy['source_id'] == RESOURCE_ID or self.policy['source_url'] == URL:
            raise ValueError('Official OGD staging requires verified retained receipt bytes')
        return self._ingest(rows)

    def ingest_receipts(self, receipts):
        rows, counts = verified_observations(self.policy,self.eligible,receipts)
        result = self._ingest(rows) if rows else dict(accepted=0,duplicates=0,revised=0)
        return {**result, **counts}

    def _ingest(self, rows):
        if not 1 <= len(rows) <= 1000:
            raise ValueError('Expected 1 to 1000 observation rows')
        summary = dict(accepted=0,duplicates=0,revised=0)
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            now = self.now()
            existing = self.records('observation')
            previous = {(tuple(r['exact']),r['observed_on']):(key,r) for key,_,r in existing}
            seen = {(tuple(r['exact']),r['observed_on'],r['retrieved_at'],r['raw_sha256']):r
                    for _,_,r in existing}
            batch = {}
            for row in rows:
                key = self.reviewed_identity(row['series'])
                observed = date.fromisoformat(row['observed_on'])
                fetched = instant(row['retrieved_at'])
                if (observed > fetched.astimezone(IST).date() or fetched > now
                        or row['unit'] != self.policy['unit'] or row['source_url'] != self.policy['source_url']
                        or not DIGEST.fullmatch(row['raw_sha256'])):
                    raise ValueError('Invalid observation date, provenance or unit')
                published = instant(row['published_at']) if row.get('published_at') else None
                if published is not None and (published > fetched or published.astimezone(IST).date() < observed):
                    raise ValueError('Invalid publication vintage')
                values = [price(row[k]) for k in ('minimum','modal','maximum')]
                if values != sorted(values):
                    raise ValueError('Invalid price ordering')
                # Require review rather than discarding suspicious source data silently.
                factor = 100 if row['unit']=='INR_PER_KG' else 1
                if values[-1]*factor > 1_000_000:
                    raise ValueError('Price requires outlier review')
                normalized = [format(x.normalize(),'f') for x in values]
                identity = (tuple(key),observed.isoformat())
                version = row.get('provider_revision')
                signature = [normalized,version]
                if identity in batch and batch[identity] != signature:
                    raise ValueError('Conflicting observations in one retrieval batch')
                batch[identity] = signature
                receipt = (*identity,stamp(fetched),row['raw_sha256'])
                prior = previous.get(identity)
                if receipt in seen:
                    old = seen[receipt]
                    if [old['source_values'],old.get('provider_revision')]!=signature:
                        raise ValueError('An existing receipt cannot be assigned different prices')
                    summary['duplicates'] += 1
                    continue
                if prior and prior[1]['source_values'] == normalized and prior[1].get('provider_revision') == version:
                    summary['duplicates'] += 1
                    continue
                if prior and published and prior[1].get('published_at') and published < instant(prior[1]['published_at']):
                    raise ValueError('Correction cannot precede the prior publication')
                if prior and fetched <= instant(prior[1]['retrieved_at']):
                    raise ValueError('Correction requires a later retrieval vintage')
                item = {**row,'exact':key,'observed_on':observed.isoformat(),'retrieved_at':stamp(fetched),
                        'source_values':normalized,'modal_inr_per_quintal':str(values[1]*factor),
                        'predecessor':prior[0] if prior else None}
                event_id = digest(item)
                self.append('observation',event_id,item,now)
                previous[identity]=(event_id,item)
                seen[receipt]=item
                summary['accepted'] += 1
                summary['revised'] += bool(prior)
        return summary

    def issue(self, series, horizon):
        key = self.reviewed_identity(series)
        if type(horizon) is not int or horizon not in HORIZONS:
            raise ValueError('Unsupported horizon')
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            now = self.now()
            local_day = now.astimezone(IST).date()
            target = (local_day+timedelta(days=horizon)).isoformat()
            inputs = {}
            for event_id,received,r in self.records('observation'):
                if (r['exact'] == key and received <= now and instant(r['retrieved_at']) <= now
                        and r['observed_on'] <= local_day.isoformat()):
                    inputs[r['observed_on']] = (event_id,r)
            selected = [inputs[d] for d in sorted(inputs)[-7:]]
            if len(selected) < 7:
                raise ValueError('Seven distinct available observations are needed for paired baselines')
            modal = [Decimal(r['modal_inr_per_quintal']) for _,r in selected]
            with localcontext() as context:
                context.prec = 28
                moving_average = (sum(modal)/7).quantize(Decimal('0.0001'))
            row = dict(exact=key, issue_date=local_day.isoformat(),horizon=horizon,target=target,
                       origin_observation=selected[-1][1]['observed_on'],input_revision_ids=[i for i,_ in selected],
                       input_cutoff=stamp(now),protocol='phase-c-v1',source_policy=self.policy_hash,
                       engine_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                       unit='INR_PER_QUINTAL',interval=None,
                       predictions={'last-price:v1':str(modal[-1]),'mean-7-observed:v1':str(moving_average)})
            event_id = digest([key,local_day.isoformat(),horizon])
            if self.db.execute('SELECT 1 FROM events WHERE event_id=?',(event_id,)).fetchone():
                raise ValueError('Forecast for this issue day and horizon is already frozen')
            self.append('forecast',event_id,row,now)
        return event_id,row

    def settle(self, forecast_id):
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            now = self.now()
            forecasts = {key:(at,r) for key,at,r in self.records('forecast')}
            if forecast_id not in forecasts:
                raise ValueError('Unknown forecast ID')
            settlement_id = digest(['settlement',forecast_id])
            existing = {key:r for key,_,r in self.records('settlement')}
            if settlement_id in existing:
                return existing[settlement_id]
            issued, forecast = forecasts[forecast_id]
            for key,available,row in self.records('observation'):
                if (issued < available <= now and instant(row['retrieved_at']) > issued
                        and row['exact']==forecast['exact'] and row['observed_on']==forecast['target']):
                    actual = Decimal(row['modal_inr_per_quintal'])
                    result = dict(forecast_id=forecast_id,target_revision=key,actual=str(actual),
                                  absolute_errors={name:str(abs(Decimal(v)-actual))
                                                   for name,v in forecast['predictions'].items()})
                    self.append('settlement',settlement_id,result,now)
                    return result
        return None

    def evaluate(self, series):
        """Report paired aggregates by exact series and horizon, with gaps retained."""
        key = self.reviewed_identity(series)
        day = self.now().astimezone(IST).date()
        resolved = {r['forecast_id']:r for _,_,r in self.records('settlement')}
        forecasts = [(fid,r) for fid,_,r in self.records('forecast') if r['exact']==key]
        groups = {}
        for horizon in HORIZONS:
            cohort = [(fid,r) for fid,r in forecasts if r['horizon']==horizon]
            due = [(fid,r) for fid,r in cohort if date.fromisoformat(r['target']) < day or fid in resolved]
            scored = [(r,Decimal(resolved[fid]['actual'])) for fid,r in due if fid in resolved]
            metrics = {}
            for name in ('last-price:v1','mean-7-observed:v1'):
                if not scored:
                    continue
                errors = [(Decimal(r['predictions'][name]),actual) for r,actual in scored]
                n = len(errors)
                with localcontext() as context:
                    context.prec = 28
                    metrics[name] = dict(
                        MAE=str(sum(abs(p-a) for p,a in errors)/n),
                        RMSE=str((sum((p-a)**2 for p,a in errors)/n).sqrt()),
                        sMAPE_percent=str(sum(200*abs(p-a)/(p+a) for p,a in errors)/n),
                    )
            groups[horizon] = dict(issued=len(cohort),evaluated=len(scored),
                                  awaiting_target_day=len(cohort)-len(due),
                                  past_target_unsettled=len(due)-len(scored),metrics=metrics,
                                  status='descriptive_only' if scored else 'not_evaluated',
                                  interval_status='unavailable')
        return groups


    def health(self, series, max_age_days=None):
        key = exact(series)
        as_of = self.now()
        rows = [r for _,_,r in self.records('observation') if r['exact']==key]
        if not rows:
            return {'status':'no_matching_observation'}
        latest = max(rows,key=lambda r:r['observed_on'])['observed_on']
        fetched = max(instant(r['retrieved_at']) for r in rows)
        age = (as_of.astimezone(IST).date()-date.fromisoformat(latest)).days
        if max_age_days is not None and (type(max_age_days) is not int or max_age_days<0):
            raise ValueError('Use a reviewed nonnegative source age policy')
        return dict(status='cadence_unverified' if max_age_days is None else
                    'recently_reported' if age<=max_age_days else 'delayed',
                    observation_date=latest,retrieved_at=stamp(fetched),observation_age_days=age,
                    observation_state='reported_today' if age==0 else 'previously_reported',
                    distinct_reporting_dates=len({r['observed_on'] for r in rows}),
                    retrieval_age_seconds=int((as_of-fetched).total_seconds()),source_verified=False,
                    revisions=sum(r['predecessor'] is not None for r in rows))


def main():
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ledger',type=Path)
    parser.add_argument('policy',type=Path)
    parser.add_argument('action',choices=['ingest','issue','settle','health','evaluate'])
    parser.add_argument('input',type=Path)
    parser.add_argument('--horizon',type=int,choices=HORIZONS)
    args = parser.parse_args()
    root = (Path(__file__).resolve().parents[1]/'.local/mandi-phase-c').resolve()
    if not args.ledger.resolve().is_relative_to(root):
        parser.error('Ledger must be stored beneath .local/mandi-phase-c')
    policy, value = [json.loads(p.read_bytes()) for p in (args.policy,args.input)]
    with closing(sqlite3.connect(args.ledger)) as connection:
        ledger = Ledger(connection,policy)
        if args.action=='issue':
            result=ledger.issue(value,args.horizon)
        else:
            result=getattr(ledger,args.action)(value)
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
