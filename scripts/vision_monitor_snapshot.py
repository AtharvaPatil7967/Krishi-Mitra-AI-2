"""Render verified Phase B evidence beside the preserved private baseline."""
import argparse
from datetime import UTC, datetime
import json
from pathlib import Path
import platform
import subprocess
from uuid import UUID, uuid4

from evaluate_system import BASE, render, verified
from evaluation.evidence import ROOT, derived, digest
from evaluation.schema import Section, Snapshot


def read_private(path):
    if not path.resolve().is_relative_to(BASE.resolve()):
        raise ValueError('Use the private evaluation directory')
    return json.loads(path.read_bytes())


def capture(base_id, work):
    original = verified(BASE/str(base_id))
    model = read_private(work/'screening.json')
    pilot = read_private(work/'banu-pilot.json')
    baseline = read_private(work/'latency-baseline.json')
    current = read_private(work/'latency-current.json')
    from app.vision.service import artifact_files
    from app.vision.dataset import CLASSES
    folder, meta = artifact_files()
    if (model['model'] != folder.name or pilot['model'] != folder.name or
            model['checkpoint_sha256'] != meta['weights_sha256'] or pilot['checkpoint_sha256'] != meta['weights_sha256'] or
            model['historical_manifest_sha256'] != meta['dataset_manifest_sha256']):
        raise ValueError('Vision evidence identity mismatch')
    if any(row['model'] != folder.name for result in (baseline,current) for row in result['processes']):
        raise ValueError('Latency model identity mismatch')
    for name in ('test','external'):
        if model[name]['raw']['confusion'] != meta[name]['raw']['confusion_matrix']:
            raise ValueError('Frozen evaluation identity mismatch')

    now = datetime.now(UTC)
    section = Section(name='Phase B screening continuation',
        notes='Descriptive benchmark results from the active checkpoint. Calibration is offline. The Bangladesh potato pilot is one publisher-labeled study. Challenger promotion requires a new, independently reviewed holdout.')
    ref = derived(section,'phase-b-historical-replay',model,now.date(),folder.name,
                  model['historical_manifest_sha256'],'classification quality')
    field = derived(section,'phase-b-potato-pilot',pilot,now.date(),folder.name,
                    pilot['manifest_sha256'],'classification quality')
    performance = derived(section,'phase-b-cold-and-warm',{'baseline':baseline,'current':current},now.date(),
                          folder.name,'One pinned PlantVillage test image','performance')
    section.table('Active checkpoint and promotion gate',['Item','Value'],[
        ['Champion',folder.name],['Architecture',meta['selected']],['Checkpoint SHA-256',meta['weights_sha256']],
        ['Dataset manifest SHA-256',meta['dataset_manifest_sha256']],['Supported labels',len(CLASSES)],
        ['Offline validation-only temperature',model['temperature']],
        ['Challenger checkpoint','None trained'],['Promotion readiness','Blocked pending independent holdout'],
    ],ref)
    section.table('Coverage and calibration',['Population','Support','Accuracy','Weighted F1','Baseline ECE',
                  'Offline temperature ECE','Baseline Brier','Offline temperature Brier','Quality flags'],[
        [name,result['raw']['accuracy']['n'],result['raw']['accuracy']['rate'],result['raw']['weighted_f1'],
         result['raw']['ece10'],result['temperature']['ece10'],result['raw']['brier'],result['temperature']['brier'],
         sum(result['supported_quality_flags'].values())]
        for name,result in [('PlantVillage validation',model['validation']),('PlantVillage test',model['test']),('PlantDoc',model['external'])]
    ],ref)
    for name,key in (('Internal PlantVillage','test'),('External PlantDoc','external')):
        raw = model[key]['raw']
        section.table(name+' per-class performance',['Reference','Precision','Recall','F1','Support'],[
            [label,values['precision'],values['recall'],values['f1'],values['support']] for label,values in raw['classes'].items()
        ],ref)
        section.table(name+' confusion matrix',['Reference / prediction',*CLASSES],[
            [label,*row] for label,row in zip(CLASSES,raw['confusion'])
        ],ref)
    section.table('Photograph screening and unknown inputs',['Population','Accepted unknown','Unknown total','Supported quality flags','Unknown quality flags'],[
        [name, pair['hits'], pair['n'], str(model[key]['supported_quality_flags']), str(model[key]['unknown_quality_flags'])]
        for name,key in (('Validation','validation'),('Internal test','test'))
        for pair in [model[key]['quality_policy']['unknown_acceptance']['unknown_crop']]
    ],ref)
    section.table('Bangladesh potato pilot',['Publisher label','Images','Accepted without hint','Reference matches','Accepted with potato selected','Quality rejections'],[
        [label,row['n'],row.get('accepted',0),row.get('reference_match',0),row.get('accepted_with_potato_hint',0),row.get('quality_rejected',0)]
        for label,row in pilot['rows_by_label'].items()
    ],field)
    section.table('CPU response distributions',['Configuration','Measurement','n','Min (ms)','Median (ms)','Max (ms)','p95 (ms)'],[
        [label,measure,item['n'],item['min_ms'],item['median_ms'],item['max_ms'],item['p95_ms']]
        for label,run in [('Prior lazy initialization',baseline),('Startup preparation',current)]
        for measure in ('startup','first_request','startup_plus_first','warm')
        for item in [run[measure]]
    ],performance)

    subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass','-File',
                    str(ROOT/'scripts/evaluation/protect_report.ps1')],check=True)
    run_id = uuid4()
    values = original.model_dump()
    values.update(run_id=run_id,captured_at=now,generated_with={'Python':platform.python_version()},
                  inherited_from=original.run_id,sections=[*values['sections'],section])
    snapshot = Snapshot.model_validate(values)
    folder = BASE/str(run_id)
    folder.mkdir()
    raw = snapshot.model_dump_json(indent=2).encode()
    (folder/'snapshot.json').write_bytes(raw)
    (folder/'snapshot.sha256').write_text(digest(raw))
    render(folder,verified(folder))
    return run_id


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot',type=UUID)
    parser.add_argument('work',type=Path)
    args = parser.parse_args()
    print(capture(args.snapshot,args.work))
