"""Render private collection monitoring beside a verified historical snapshot."""
import argparse
from datetime import UTC, datetime
import json
from pathlib import Path
import platform
import subprocess
from uuid import UUID, uuid4

from evaluate_system import BASE, render, verified
from evaluation.evidence import derived, digest
from evaluation.schema import Section, Snapshot
from mandi_collect import DMI_SOP, ROOT, private_path, report_collection, save


def capture(base_id, diagnostic, migration=None):
    path = private_path(diagnostic)
    reports = json.loads(path.read_bytes())
    if isinstance(reports,dict):
        reports = reports['reports']
    if not reports or any(receipt['source_policy_version'] != 'pending-v1' for item in reports for receipt in item['receipts']):
        raise ValueError('Monitoring snapshot expects pending-policy diagnostic receipts')
    report = report_collection(reports)
    now = datetime.now(UTC)
    migration_evidence = json.loads(private_path(migration).read_bytes()) if migration else None
    if migration_evidence:
        report.update(
            unit_review=dict(state='upstream_documented_resource_pending', api_unit=None,
                             upstream_unit='INR_PER_QUINTAL', evidence_date=now.date().isoformat(),
                             reference=DMI_SOP, reviewer_decision='pending operator sign-off'),
            provisional_observations=0,
            database_migration=migration_evidence,
            prospective_readiness='blocked_no_approved_observations',
        )
    original = verified(BASE/str(base_id))
    subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass',
                    '-File',str(ROOT/'scripts/evaluation/protect_report.ps1')],check=True)
    section = Section(name='Official mandi collection',
                      notes='Private diagnostics from the authenticated OGD resource. Approval pending. Diagnostic observations are separate from staged and published observations. Prospective forecasts have not been issued.')
    evidence = derived(section,'official-mandi-diagnostic',report,now.date(),
                       'Operator-controlled OGD collector',report['resource_id'],'data coverage')
    section.table('Collection health',['Measure','Value'],[
        ['Authentication',report['authentication']],
        ['Latest receipt (UTC)',report['latest_successful_retrieval']],
        ['Latest observation date',report['latest_actual_observation']],
        ['Crop coverage',', '.join(report['crop_coverage'])],
        ['District coverage',', '.join(report['district_coverage'])],
        ['Market coverage',', '.join(report['market_coverage'])],
        ['Diagnostic observations',report['diagnostic_observations']],
        ['Quarantined observations',report['quarantined_observations']],
        ['Duplicates',report['diagnostic_duplicates']],
        ['Source approval',report['source_approval']],
        ['Approved staged observations',0],
        ['Approved revisions',0],
        ['Published observations',report['published_observations']],
        ['Prospective forecasts issued',report['prospective_forecasts_issued']],
    ], evidence)
    section.table('Collection history',['Crop','Result','Failure','Returned','Valid','Rejected','Duplicates','Checked (UTC)'],
                  [[r[k] for k in ('crop','collection_status','failure','raw_count','accepted_count','rejected_count','duplicates','checked_at')]
                   for r in report['collection_history']], evidence)
    section.table('Exact series awaiting review',['State','District','Market','Crop','Variety','Grade','Observed date','Age (India days)'],
                  [[*row['series'].values(),row['dates'][-1],row['observation_age_days']]
                   for row in report['candidate_series']], evidence)
    if migration_evidence:
        review = report['unit_review']
        section.table('Source review and prospective readiness',['Measure','Value'],[
            ['Unit verification',review['state']],
            ['Upstream DMI standard',review['upstream_unit']],
            ['DMI reference',review['reference']],
            ['Evidence date',review['evidence_date']],
            ['Reviewer decision',review['reviewer_decision']],
            ['Provisional research observations',report['provisional_observations']],
            ['Prospective readiness',report['prospective_readiness']],
            ['Required distinct observations before issuance',7],
            ['Minimum evaluation window (calendar days)',90],
            ['Minimum paired exact targets per series and horizon',30],
        ], evidence)
        section.table('Development database',['Measure','Value'],[
            ['Alembic revision',migration_evidence['migration']],
            ['Historical observations',migration_evidence['archive']['count']],
            ['Ordered archive checksum',migration_evidence['archive']['ordered_record_hash_md5']],
            ['Verified backup',migration_evidence['backup']],
            ['Migration role',migration_evidence['migration_role']],
            ['Runtime role tested',migration_evidence['runtime_role_probe']],
            ['Published-only view rows',migration_evidence['objects']['latest_reported']],
        ], evidence)
    values = original.model_dump()
    run_id = uuid4()
    values.update(run_id=run_id,captured_at=now,generated_with={'Python':platform.python_version()},
                  inherited_from=original.run_id,sections=[*values['sections'],section])
    snapshot = Snapshot.model_validate(values)
    folder = BASE/str(run_id)
    folder.mkdir()
    raw = snapshot.model_dump_json(indent=2).encode()
    (folder/'snapshot.json').write_bytes(raw)
    (folder/'snapshot.sha256').write_text(digest(raw))
    save(folder/'mandi-monitoring.json',report)
    render(folder,verified(folder))
    return run_id


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot',type=UUID)
    parser.add_argument('diagnostic',type=Path)
    parser.add_argument("--migration", type=Path)
    args = parser.parse_args()
    print(capture(args.snapshot, args.diagnostic, args.migration))
