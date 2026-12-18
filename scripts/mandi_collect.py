"""Operator-only Pune collection and independently verified receipt staging."""
import argparse
from contextlib import closing
from datetime import UTC, date, datetime
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import time
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / '.local/mandi-phase-c'
sys.path.insert(0,str(ROOT/'backend'))

from app.integrations.http import SourceError
from app.integrations.mandi import CROPS, IST, MAX_BODY, RESOURCE_ID, URL, acquire
from mandi_prospective import DIGEST, Ledger, digest, exact, verified_observations


def save(path, value):
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False),encoding='utf-8')
    temporary.replace(path)


def private_path(path):
    candidate = path.resolve()
    if not candidate.is_relative_to(PRIVATE.resolve()):
        raise ValueError('Approved operator inputs and output must stay inside the private directory')
    return candidate


UNIT_STATES = {'resource_confirmed','upstream_documented_resource_pending','unknown','conflicting'}
DMI_SOP = 'https://www.agmarknet.gov.in/DailyDataEntry/Docs/SOP_DEO.pdf'


def load_approval(path, *, research=False):
    policy = json.loads(private_path(path).read_bytes())
    return validate_approval(policy, research=research)


def validate_approval(policy, *, research=False):
    required = ('policy_version','reviewer','rights_evidence','unit_evidence','access_evidence')
    state = policy.get('unit_verification','resource_confirmed')
    allowed = UNIT_STATES - {'resource_confirmed'} if research else {'resource_confirmed'}
    if (policy.get('status') != ('research_approved' if research else 'approved') or state not in allowed
            or policy.get('source_id') != RESOURCE_ID
            or policy.get('source_url') != URL or policy.get('retain_raw') is not True
            or 'unit' not in policy or policy['unit'] not in ((None,) if research else ('INR_PER_QUINTAL','INR_PER_KG'))
            or any(not isinstance(policy.get(field),str) or not policy[field].strip() for field in required)
            or not policy.get('eligible_series')):
        raise ValueError('Source approval, reviewed terms and receipt retention are required')
    series = policy['eligible_series']
    if not isinstance(series, list) or len(series) > 1000:
        raise ValueError('Approve 1 to 1000 exact series')
    for identity in series:
        exact(identity)
    if research:
        date.fromisoformat(policy['evidence_date'])
        if not isinstance(policy.get('reviewer_decision'), str) or not policy['reviewer_decision'].strip():
            raise ValueError('Research requires a dated reviewer decision')
    return policy


def report_collection(reports, staged=None, approved=False):
    rows = [row for report in reports for row in report['observations']]
    receipts = [receipt for report in reports for receipt in report['receipts']]
    candidates = {}
    by_crop = {r['crop']:r for r in reports}
    as_of = datetime.now(IST).date()
    for row in rows:
        key = tuple(row['series'].values())
        item = candidates.setdefault(key,dict(series=row['series'],status='pending_review', dates=set(), retrieved_at=None))
        item['dates'].add(row['observed_on'])
        if row.get('retrieved_at') and (item['retrieved_at'] is None or row['retrieved_at'] > item['retrieved_at']):
            item['retrieved_at'] = row['retrieved_at']
    for item in candidates.values():
        item['dates'] = sorted(item['dates'])
        age = (as_of - date.fromisoformat(item['dates'][-1])).days
        scope = by_crop[item['series']['commodity'].strip().title()]
        item.update(observation_age_days=age, observation_state='reported_today' if age==0 else 'previously_reported',
                    reporting_dates=len(item['dates']),collection_status=scope['collection_status'],
                    provider_available=bool(scope['receipts']), cadence='unverified', revision_state='not_staged')
    return dict(resource_id=RESOURCE_ID, source=URL,
                authentication='verified' if receipts else 'unverified',
                latest_successful_retrieval=max((r['retrieved_at'] for r in receipts),default=None),
                latest_actual_observation=max((row['observed_on'] for row in rows),default=None),
                crop_coverage=sorted({row['series']['commodity'] for row in rows}),
                district_coverage=sorted({row['series']['district'] for row in rows}),
                market_coverage=sorted({row['series']['market'] for row in rows}),
                diagnostic_observations=len(rows),
                quarantined_observations=sum(r['rejected_count'] for r in reports),
                diagnostic_duplicates=sum(r['duplicates'] for r in reports),
                source_approval='approved' if approved else 'pending_review',
                staged=staged, published_observations=0, prospective_forecasts_issued=0,
                market_cadence='unverified',
                collection_history=[{k:r[k] for k in ('crop','collection_status','failure','raw_count','accepted_count','rejected_count','duplicates','checked_at')} for r in reports],
                candidate_series=list(candidates.values()))


def load_run_receipts(run, policy):
    run = private_path(run)
    manifest = json.loads((run/'collection.json').read_bytes())
    reports = manifest['reports']
    if (manifest.get('policy_version') != policy['policy_version'] or manifest.get('policy_sha256') != digest(policy) or not reports
            or any(report['collection_status'] != 'complete' for report in reports)):
        raise ValueError('Complete collection captured under the same approved policy required')
    receipts = []
    for report in reports:
        for receipt in report['receipts']:
            if not DIGEST.fullmatch(receipt['sha256']):
                raise ValueError('Invalid receipt digest')
            with private_path(run / ('body-' + receipt['sha256'] + '.bin')).open('rb') as stream:
                receipts.append((receipt,stream.read(MAX_BODY+1)))
    return receipts


def ingest_run(run, policy, ledger_path):
    receipts = load_run_receipts(run, policy)
    with closing(sqlite3.connect(private_path(ledger_path))) as db:
        return Ledger(db,policy).ingest_receipts(receipts)


def store_research(run, policy):
    validate_approval(policy, research=True)
    receipts = load_run_receipts(run,policy)
    rows, counts = verified_observations(policy,{tuple(exact(s)) for s in policy['eligible_series']},receipts)
    unit_review = dict(resource_id=RESOURCE_ID, upstream_standard='INR_PER_QUINTAL', dmi_reference=DMI_SOP,
                       unit_verification=policy['unit_verification'], evidence_date=policy['evidence_date'],
                       reviewer=policy['reviewer'], reviewer_decision=policy['reviewer_decision'])
    destination = private_path(run)/'research-observations.json'
    save(destination,dict(unit_review=unit_review, counts=counts,
         observations=[{**row,'approval_status':'private_research_only'} for row in rows]))
    return len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--dry-run',action='store_true')
    mode.add_argument('--approved',action='store_true')
    mode.add_argument('--capture-approved',action='store_true')
    mode.add_argument('--capture-research',action='store_true')
    mode.add_argument('--import-run',type=Path)
    parser.add_argument('--policy',type=Path)
    parser.add_argument('--ledger',type=Path)
    parser.add_argument('--crop',action='append',choices=CROPS)
    parser.add_argument('--pages',type=int,choices=range(1,6),default=1)
    parser.add_argument('--limit',type=int,choices=range(1,101),default=100)
    args = parser.parse_args()
    if not args.dry_run and (args.policy is None or (not (args.capture_approved or args.capture_research) and args.ledger is None)):
        parser.error('Approved collection or import requires a private policy and ledger')
    try:
        policy = None if args.dry_run else load_approval(args.policy,research=args.capture_research)
        if args.ledger:
            private_path(args.ledger)
        subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass',
                        '-File',str(ROOT/'scripts/evaluation/protect_report.ps1'),'-Mandi'],check=True)
        if args.import_run:
            print(json.dumps(ingest_run(args.import_run,policy,args.ledger)))
            return
        run = PRIVATE / ('collection-' + uuid4().hex)
        run.mkdir(mode=0o700)
        reports = []
        policy_version = policy['policy_version'] if policy else 'pending-v1'

        def retain(receipt, raw):
            with (run / ('body-' + receipt['sha256'] + '.bin')).open('wb') as file:
                file.write(raw)

        for crop in dict.fromkeys(args.crop or CROPS):
            if reports:
                time.sleep(6)
            report = acquire(crop,district='Pune',pages=args.pages,page_size=args.limit,dry_run=True,
                             receipt_sink=retain if policy else None,
                             policy_version=policy_version,allow_incomplete=True)
            reports.append(dict(crop=crop,**report))
            save(run/'collection.json',dict(policy_version=policy_version,policy_sha256=digest(policy) if policy else None,reports=reports))
            save(run/'monitoring.json',report_collection(reports,approved=bool(policy) and not args.capture_research))
            if report['failure'] in ('AUTHENTICATION_FAILED','RATE_LIMITED'):
                break
        complete = all(report['collection_status'] == 'complete' for report in reports)
        result = ingest_run(run,policy,args.ledger) if args.approved and complete else None
        research_count = store_research(run,policy) if args.capture_research and complete else 0
        monitoring = report_collection(reports,result,approved=bool(policy) and not args.capture_research)
        monitoring['provisional_observations'] = research_count
        save(run/'monitoring.json',monitoring)
        print(json.dumps(dict(run=run.name, complete=complete, staged=result,
                              counts=monitoring['collection_history']),ensure_ascii=True))
        if not complete:
            raise SystemExit(1)
    except (SourceError, ValueError, KeyError, TypeError, OSError, sqlite3.Error, subprocess.CalledProcessError) as exc:
        print(json.dumps({'status':'unavailable','code':exc.code if isinstance(exc,SourceError) else type(exc).__name__}))
        raise SystemExit(1) from None


if __name__ == '__main__':
    main()
