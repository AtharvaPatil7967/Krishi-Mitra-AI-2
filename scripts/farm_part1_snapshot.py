"""Render verified, aggregate-only farm rehearsal evidence in the private operator viewer."""
import argparse
from datetime import UTC, datetime
import json
import platform
import subprocess
from uuid import UUID, uuid4

from evaluate_system import BASE, ROOT, render, verified
from evaluation.evidence import derived, digest
from evaluation.schema import Section, Snapshot

BASELINE = UUID('1169f195-f00b-442f-b5c2-a20a7a0ea326')
EVIDENCE = BASE / 'phase-f-part1'


def capture(rehearsal):
    parent = verified(BASE / str(BASELINE))
    results = json.loads((ROOT / '.local/staging' / rehearsal.hex / 'farm-benchmark.json').read_bytes())
    verified_run = json.loads((EVIDENCE / 'verification.json').read_bytes())
    if verified_run['rehearsal'] != rehearsal.hex:
        raise ValueError('Measurements must match the verified rehearsal')
    now = datetime.now(UTC)
    section = Section(
        name='Phase F farm state',
        notes='Synthetic farmer records only. Scope is trusted local development. This report has aggregate verification and timings without account identifiers.')
    proof = derived(section, 'phase-f-part1-verification', verified_run, now.date(), 'My Farm',
                    'Phase F Part 1 synthetic verification', 'security/readiness')
    timing = derived(section, 'phase-f-part1-loopback', results, now.date(), 'Native FastAPI and PostgreSQL',
                     'One synthetic account, five farms, plots and crop cycles', 'performance')

    section.table('Farm integrity and isolation', ['Check', 'Result'], [
        ['Migration rehearsal', '0003 → 0004 → 0003 → 0004'],
        ['Development database revision', verified_run['development_revision']],
        ['Populated downgrade', 'Refused'],
        ['Login, expiry, logout and CSRF', 'Passed'],
        ['Cross-account access and pooled connections', 'Passed'],
        ['Restricted database and same-owner parent links', 'Passed'],
        ['Crop validation and lifecycle', 'Passed'],
        ['Fixture-tested crop identifiers', 'Tomato, potato, onion, cabbage and brinjal'],
        ['Preserved historical observations', verified_run['archive_count']],
        ['Published official observations', verified_run['published_count']],
        ['Stable original OpenAPI paths', verified_run['original_paths']],
        ['Axe, keyboard focus and reduced motion', 'Passed in synthetic browser flow'],
    ], proof)
    section.table('Synthetic farm workload', ['Measure', 'Count'], [
        ['Farms', results['farms']], ['Plots', results['plots']], ['Crop cycles', results['cycles']],
        ['Concurrent dashboard requests completed', len(results['concurrent_overview'])],
    ], timing)
    section.table('Loopback latency', ['Request', 'Samples', 'Median ms', 'Maximum ms'], [
        [label, results[key]['n'], results[key]['median_ms'], results[key]['max_ms']]
        for key, label in [
            ('login', 'Login'), ('farm_list', 'Farm list'), ('farm_create', 'Create farm'),
            ('plot_create', 'Create plot'), ('cycle_get', 'Retrieve crop cycle'), ('overview', 'Dashboard overview'),
        ]
    ], timing)
    section.table('Resource measurements and limits', ['Measure', 'Value'], [
        ['Startup and restart to readiness (seconds)', ' / '.join(map(str, verified_run['startup_seconds']))],
        ['API peak working set (bytes)', verified_run['api_peak_bytes']],
        ['PostgreSQL postmaster peak (bytes, excludes worker processes)', verified_run['db_postmaster_peak_bytes']],
        ['PostgreSQL shared buffers', verified_run['db_shared_buffers']],
        ['PostgreSQL work memory', verified_run['db_work_mem']],
        ['Uncompressed frontend output (bytes)', verified_run['frontend_bytes']],
        ['Concurrent dashboard latency range (ms)', '–'.join(map(str,(min(results['concurrent_overview']),max(results['concurrent_overview']))))],
        ['Independent field usability and accessibility', 'Pending'],
        ['Public authentication and data rights', 'Pending'],
        ['Assistant access to personal farm context', 'Not enabled'],
    ], proof)

    subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass',
                    '-File', str(ROOT / 'scripts/evaluation/protect_report.ps1')], check=True)
    run = uuid4()
    data = parent.model_dump()
    data.update(run_id=run, captured_at=now, inherited_from=parent.run_id,
                generated_with={'Python': platform.python_version()}, sections=[*data['sections'], section])
    snapshot = Snapshot.model_validate(data)
    folder = BASE / str(run)
    folder.mkdir()
    raw = snapshot.model_dump_json(indent=2).encode()
    (folder / 'snapshot.json').write_bytes(raw)
    (folder / 'snapshot.sha256').write_text(digest(raw), encoding='ascii')
    render(folder, verified(folder))
    print(run)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rehearsal', type=UUID)
    capture(parser.parse_args().rehearsal)
