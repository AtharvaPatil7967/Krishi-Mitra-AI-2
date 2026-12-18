"""Manual PostgreSQL approval, retained-receipt intake and publication."""
import argparse
import json
import os
from pathlib import Path
from uuid import UUID, uuid4

import psycopg
from psycopg.types.json import Jsonb

from mandi_collect import load_approval, load_run_receipts
from mandi_prospective import digest, exact, instant, verified_observations
from app.integrations.http import SourceError
from app.integrations.mandi import RESOURCE_ID, TITLE, URL

LICENSE = 'https://www.data.gov.in/Godl'
ATTRIBUTION = ('Directorate of Marketing and Inspection, Department of Agriculture and Farmers Welfare, '
               'Ministry of Agriculture and Farmers Welfare · Current Daily Price of Various Commodities '
               'from Various Markets (Mandi) · Open Government Data Platform India')
LOCK = 'SELECT pg_advisory_xact_lock(730001)'


def approved_id(policy):
    fields = ('policy_version','reviewer','rights_evidence','unit_evidence','access_evidence')
    if (policy.get('status') != 'approved' or policy.get('unit_verification','resource_confirmed') != 'resource_confirmed' or policy.get('source_id') != RESOURCE_ID
            or policy.get('source_url') != URL or policy.get('retain_raw') is not True
            or policy.get('unit') not in ('INR_PER_QUINTAL','INR_PER_KG')
            or any(not isinstance(policy.get(key),str) or not policy[key].strip() for key in fields)):
        raise ValueError('Reviewed source policy required')
    return digest(policy)


def approve(db, policy):
    policy_id = approved_id(policy)
    identities = {tuple(exact(series)) for series in policy['eligible_series']}
    if not 1 <= len(identities) <= 1000:
        raise ValueError('Approve 1 to 1000 exact series')
    db.execute(LOCK)
    db.execute("""INSERT INTO public.sources(id,name,url,license,access_status,verified_at,freshness_policy)
        VALUES (%s,%s,%s,%s,'approved',now(),%s) ON CONFLICT(url) DO NOTHING""",
        (uuid4(),TITLE,URL,'Government Open Data License – India',Jsonb({'official_publication':'separate'})))
    source = db.execute('SELECT id FROM public.sources WHERE url=%s',(URL,)).fetchone()[0]
    db.execute("""INSERT INTO official_mandi.policies(id,source_id,resource_id,version,unit,source_url,
               attribution,license_url,evidence,freshness_days)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (id) DO NOTHING""",
        (policy_id,source,RESOURCE_ID,policy['policy_version'],policy['unit'],URL,
         ATTRIBUTION,LICENSE,Jsonb(policy),policy.get('freshness_days')))
    if db.execute('SELECT revoked_at FROM official_mandi.policies WHERE id=%s',(policy_id,)).fetchone()[0]:
        raise ValueError('Policy was revoked')
    for series in sorted(identities):
        db.execute("""INSERT INTO official_mandi.series(id,policy_id,state,district,market,commodity,variety,grade)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING""",(uuid4(),policy_id,*series))
    return {'policy_id':policy_id,'reviewed_series':len(identities)}


def stage(db, policy, bundles):
    policy_id = approved_id(policy)
    if not 1 <= len(bundles) <= 50:
        raise ValueError('Use a bounded complete receipt collection')
    db.execute(LOCK)
    if not db.execute('SELECT id FROM official_mandi.policies WHERE id=%s AND revoked_at IS NULL',
                      (policy_id,)).fetchone():
        raise ValueError('Policy is absent or revoked in PostgreSQL')
    series = {tuple(row[1:]):row[0] for row in db.execute("""SELECT id,state,district,market,commodity,variety,grade
        FROM official_mandi.series WHERE policy_id=%s AND revoked_at IS NULL""",(policy_id,))}
    observations, counts = verified_observations(policy,series,bundles)
    if len(observations)>1000:
        raise ValueError('Stage no more than 1000 observations')
    receipts = {(receipt['sha256'],receipt['retrieved_at']):digest([policy_id,receipt]) for receipt,_ in bundles}
    collection_id = digest([policy_id,sorted(receipts.values())])
    db.execute("""INSERT INTO official_mandi.collections(id,policy_id,status) VALUES (%s,%s,'complete')
        ON CONFLICT DO NOTHING""",(collection_id,policy_id))
    for receipt,_ in bundles:
        receipt_id = receipts[receipt['sha256'],receipt['retrieved_at']]
        db.execute("""INSERT INTO official_mandi.receipts
            (id,collection_id,policy_id,response_sha256,byte_length,retrieved_at,metadata)
            VALUES (%s,%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING""",
            (receipt_id,collection_id,policy_id,receipt['sha256'],receipt['byte_length'],
             instant(receipt['retrieved_at']),Jsonb(receipt)))
    inserted=[]
    duplicates=0
    revisions=0
    for observation in observations:
        series_id = series[tuple(exact(observation['series']))]
        observed = observation['observed_on']
        received = instant(observation['retrieved_at'])
        receipt_id = receipts[observation['raw_sha256'],observation['retrieved_at']]
        if db.execute("""SELECT id FROM official_mandi.revisions
            WHERE series_id=%s AND observed_on=%s AND receipt_id=%s""",
            (series_id,observed,receipt_id)).fetchone():
            duplicates += 1
            continue
        head = db.execute("""SELECT revision.id,receipt.retrieved_at,
                revision.minimum=%s AND revision.modal=%s AND revision.maximum=%s
            FROM official_mandi.revisions revision
            JOIN official_mandi.receipts receipt ON receipt.id=revision.receipt_id
            WHERE revision.series_id=%s AND revision.observed_on=%s
            ORDER BY receipt.retrieved_at DESC LIMIT 1""",
            (observation['minimum'],observation['modal'],observation['maximum'],series_id,observed)).fetchone()
        if head and head[2]:
            duplicates += 1
            continue
        if head and received <= head[1]:
            raise ValueError('Correction requires a later receipt')
        revision_id = uuid4()
        db.execute("""INSERT INTO official_mandi.revisions
            (id,policy_id,series_id,receipt_id,observed_on,unit,minimum,modal,maximum,predecessor)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
            (revision_id,policy_id,series_id,receipt_id,observed,policy['unit'],observation['minimum'],
             observation['modal'],observation['maximum'],head[0] if head else None))
        inserted.append(str(revision_id))
        revisions += bool(head)
    return {'collection_id':collection_id,'accepted':len(inserted),'duplicate_rows':duplicates,
            'revisions':revisions,'revision_ids':inserted,**counts}


def publish(db, revision_ids):
    return db.execute('SELECT official_mandi.publish_batch(%s::uuid[])',(revision_ids,)).fetchone()[0]


def revoke(db, policy_id, series_id):
    db.execute(LOCK)
    if series_id:
        result = db.execute("""UPDATE official_mandi.series SET revoked_at=now()
            WHERE id=%s AND policy_id=%s AND revoked_at IS NULL""",(series_id,policy_id))
    else:
        result = db.execute('UPDATE official_mandi.policies SET revoked_at=now() WHERE id=%s AND revoked_at IS NULL',
                            (policy_id,))
    return result.rowcount


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action',required=True)
    for action in ('approve','stage'):
        cmd = commands.add_parser(action)
        cmd.add_argument('--policy',type=Path,required=True)
        if action=='stage':
            cmd.add_argument('--run',type=Path,required=True)
    cmd = commands.add_parser('publish')
    cmd.add_argument('revision',nargs='+',type=UUID)
    cmd = commands.add_parser('revoke')
    cmd.add_argument('policy_id')
    cmd.add_argument('--series',type=UUID)
    commands.add_parser('verify')
    args = parser.parse_args()
    try:
        policy = load_approval(args.policy) if args.action in ('approve','stage') else None
        bundles = load_run_receipts(args.run,policy) if args.action=='stage' else None
        dsn = os.environ.get('KM_MANDI_DATABASE_URL')
        if not dsn:
            raise ValueError('An explicit operator DSN is required')
        with psycopg.connect(dsn,connect_timeout=5,options='-c statement_timeout=15000 -c lock_timeout=4000') as db:
            if args.action=='approve':
                result = approve(db,policy)
            elif args.action=='stage':
                result = stage(db,policy,bundles)
            elif args.action=='publish':
                result = {'published':publish(db,args.revision)}
            elif args.action=='revoke':
                result = {'revoked':revoke(db,args.policy_id,args.series)}
            else:
                count, day = db.execute('SELECT count(*),max(observed_on) FROM official_mandi.latest_reported').fetchone()
                result = {'visible_series':count,'latest_observation':str(day) if day else None}
        print(json.dumps(result))
    except (OSError,ValueError,KeyError,TypeError,psycopg.Error,SourceError) as error:
        print(json.dumps({'status':'unavailable','code':type(error).__name__}))
        raise SystemExit(1) from None


if __name__=='__main__':
    main()
