"""Render Phase D Part 1 measurements in the protected evaluation viewer."""
import json
from datetime import UTC, datetime
from pathlib import Path
import platform
import subprocess
import sys
from uuid import UUID, uuid4
from evaluate_system import BASE, ROOT, render, verified
from evaluation.evidence import derived,digest
from evaluation.schema import Section,Snapshot


def capture(parent_id):
    parent = verified(BASE/str(parent_id))
    private = BASE/'phase-d-part1'
    retrieval = json.loads((private/'comparison.json').read_bytes())
    local = json.loads((private/'local-end-to-end.json').read_bytes())
    rows = json.loads((private/'position-map.json').read_bytes())
    if digest((private/'position-map.json').read_bytes())!=retrieval['baseline']['position_map_sha256']:
        raise ValueError('Corpus map changed')
    now = datetime.now(UTC)
    section = Section(name='Phase D Part 1 knowledge evaluation',
                      notes='Approved English research abstracts only. Retrieval and response checks use engineering development questions. Independent agronomic adjudication and hosted mode remain unavailable.')
    baseline = retrieval['baseline']
    a = derived(section,'phase-d-part1-retrieval',retrieval,now.date(),baseline['model'],baseline['version'],'retrieval quality')
    b = derived(section,'phase-d-part1-local-api',local,now.date(),'Local extractive assistant',baseline['version'],'tool orchestration')
    document_count = len({r['did'] for r in rows})
    section.table('Corpus and index',['Measure','Value'],[
        ['Approved articles',document_count],['Passages',len(rows)],['Scheme references',2],
        ['Active index',baseline['version']],['SHA-256 artifact',baseline['artifact_sha256']],
        ['Embedding',baseline['model']],['Newly indexed external sources',0],
        ['Independent evaluation','Unavailable'],
    ],a)
    section.table('Approved crop and knowledge coverage',['Crop','Topics','Articles'],[
        [crop,', '.join(sorted({r['metadata']['topic'] for r in rows if r['metadata']['crop']==crop})),
         len({r['did'] for r in rows if r['metadata']['crop']==crop})]
        for crop in sorted({r['metadata']['crop'] for r in rows})
    ],a)
    section.table('Retrieval comparison',['Variant','K','Document recall','Precision','nDCG','Passage recall',
                                         'MRR','Abstained','Unsupported','Median ms'],[
        [name,int(k),m['recall'],m['precision'],m['ndcg'],m['passage_recall'],r['mrr'],r['abstained'],r['unsupported'],r['median_ms']]
        for name,r in retrieval['rankings'].items() for k,m in r['metrics'].items()
    ],a)
    section.table('Chunking comparisons',['Variant','Passage count','Recall@3','Direct passage hits@3','Answerable'],[
        [name,r.get('passages',len(rows)),r['metrics']['3']['recall'],r['metrics']['3']['direct_passage_hits'],r['answerable']]
        for name,r in retrieval['chunking'].items()
    ],a)
    section.table('Local API and answer evidence',['Measure','Value'],[
        ['Exact research API citation checks',local['api_citations_verified']],
        ['Exact assistant citation and excerpt checks',local['assistant_research_citations_verified']],
        ['Warm research API median (ms)',local['api_warm']['median_ms']],
        ['Assistant median (ms)',local['assistant_timing']['median_ms']],
        ['Local scenario checks passed',sum(row['acceptable'] for row in local['assistant'])],
        ['Local scenarios',len(local['assistant'])],
        ['Independently reviewed answer claims','Unavailable'],
    ],b)
    section.table('Development gaps and misses',['Case','Judged source','Seen documents'],[
        [r['id'],r['expected'],', '.join(r['documents'])]
        for r in local['outcomes'] if (r['expected'] and not r['direct']) or (not r['expected'] and r['documents'])
    ],b)
    subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass','-File',
                    str(ROOT/'scripts/evaluation/protect_report.ps1')],check=True)
    run = uuid4()
    data = parent.model_dump()
    data.update(run_id=run,captured_at=now,inherited_from=parent.run_id,
                generated_with={'Python':platform.python_version()},sections=[*data['sections'],section])
    snapshot = Snapshot.model_validate(data)
    folder = BASE/str(run)
    folder.mkdir()
    raw = snapshot.model_dump_json(indent=2).encode()
    (folder/'snapshot.json').write_bytes(raw)
    (folder/'snapshot.sha256').write_text(digest(raw))
    render(folder,verified(folder))
    print(run)


if __name__ == '__main__':
    capture(UUID(sys.argv[1]))
