"""Build a printable blank study pack from the pinned local Markdown materials."""
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
import subprocess

ROOT=Path(__file__).resolve().parents[1]
LAB=ROOT/'.local/evaluations/phase-k3'
PAGES=['PARTICIPANT_INFORMATION_AND_CONSENT_DRAFT','FARMER_EVALUATION_QUESTIONNAIRE',
       'FARMER_EVALUATION_TASK_REGISTRY','FINANCIAL_COMPREHENSION_EVALUATION',
       'AGRICULTURAL_UNCERTAINTY_EVALUATION','INDEPENDENT_AGRICULTURAL_EXPERT_REVIEW',
       'REGIONAL_LANGUAGE_REVIEW_PROTOCOL','PHYSICAL_DEVICE_ACCESSIBILITY_PROTOCOL',
       'FARMER_FEEDBACK_AND_REMEDIATION','SUPERVISED_PILOT_APPROVAL_REQUEST']


def inline(text):
    clean=escape(text.replace('**','').replace('[ ]','☐'))
    return re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',clean)


def render(lines):
    output=[]
    table=False
    for line in [*lines,'']:
        if line.startswith('|'):
            if line.startswith('|---'):
                continue
            row=[inline(cell.strip()) or '&nbsp;' for cell in line.strip('|').split('|')]
            if not table:
                output.append('<table><thead><tr>'+''.join('<th scope="col">'+x+'</th>' for x in row)+'</tr></thead><tbody>')
                table=True
            else:
                output.append('<tr>'+''.join('<td>'+x+'</td>' for x in row)+'</tr>')
            continue
        if table:
            output.append('</tbody></table>')
            table=False
        if line.startswith('## '):
            output.append('<h2>'+inline(line[3:])+'</h2>')
        elif line:
            output.append('<p>'+inline(line.removeprefix('- '))+'</p>')
    return '\n'.join(output)


def main():
    subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',
                    str(ROOT/'scripts/evaluation/protect_report.ps1')],check=True)
    hashes=json.loads((LAB/'readiness.json').read_bytes())['materials']
    nav=[]
    pages=[]
    for index,name in enumerate(PAGES,1):
        raw=(ROOT/'docs'/(name+'.md')).read_bytes()
        if sha256(raw).hexdigest()!=hashes[name]:
            raise ValueError('Review changes before reprinting')
        title,*body=raw.decode('utf8').splitlines()
        label=inline(title.removeprefix('# '))
        nav.append(f'<a href="#sheet{index}">{index:02} &nbsp; {label}</a>')
        audience='Participant draft' if index<=2 else 'Moderator or reviewer only'
        pages.append(f'<article id="sheet{index}"><header>K3-v1 &nbsp; / &nbsp; {audience} &nbsp; / &nbsp; Approval pending</header><h1>{label}</h1>{render(body)}</article>')
    html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; form-action 'none'; base-uri 'none'">
    <title>Krishi Mitra · Study sheets</title>
    <style>
    *{box-sizing:border-box} body{margin:0;background:#ecf3ed;color:#162f28;font:16px/1.5 "Segoe UI",sans-serif}
    nav,article{margin:24px auto;max-width:1100px;padding:clamp(16px,4vw,48px);background:white;border-radius:12px}
    header{color:#32604e;font-weight:650;border-bottom:2px solid #32604e;padding-bottom:10px}
    a{color:#135640;display:block;padding:9px;border-bottom:1px solid #c5dace}a:focus{outline:3px solid #a53d04}
    h1{font-size:1.65em;line-height:1.22}h2{font-size:1.17em}article{display:none;overflow:auto}
    article:target{display:block}table{border-collapse:collapse;width:100%;font-size:.9em}
    th,td{border:1px solid #94ada3;padding:7px;text-align:left;vertical-align:top}
    th{background:#edf5ef}td:has(+td){min-width:5em}tbody tr{break-inside:avoid}
    @page{size:A4;margin:14mm}
    @media print{nav{display:none}body{background:white;color:black;font-size:10pt;line-height:1.32}
    article{padding:0;margin:0;overflow:visible}h1,h2{break-after:avoid}td,th{padding:4pt}
    #sheet3 table{font-size:7.6pt}#sheet3 td{min-width:0;overflow-wrap:anywhere}
    #sheet6 td,#sheet7 td,#sheet8 td{height:30pt;min-width:8em}}
    </style><nav><header>KRISHI MITRA AI &nbsp; / &nbsp; PRIVATE PRACTICE</header>
    <h1>Blank evaluation sheets</h1><p>Choose a sheet and use Ctrl+P to print the selected sheet only. These drafts are for review. Keep answer keys away from participants. No data is collected here.</p>"""
    (LAB/'sheets.html').write_text(html+''.join(nav)+'</nav>'+''.join(pages)+'</html>',encoding='utf8')


if __name__=='__main__':
    main()

