"""Build a private candidate from locally supplied, separately reviewed source bytes."""
import argparse
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'backend'))
from app.knowledge.embedding import MODEL
from app.knowledge.index import build, fingerprint, restore
from app.knowledge.ingestion import MAX_BYTES, atomic_write, chunks, digest, extract, stable_id
from app.knowledge.repository import approved

PRIVATE = ROOT/'.local/evaluations'
REQUIRED = ('source_url','title','publisher','published_on','retrieved_at','source_version',
            'crop','topic','geography','language','license_url','attribution','access_evidence',
            'retention_evidence','reviewer','review_date','sha256','kind','path')
LICENSES = {'https://creativecommons.org/licenses/by/4.0/','https://creativecommons.org/licenses/by-sa/4.0/'}


def official_url(value):
    url = urlsplit(value)
    return url.scheme == 'https' and url.hostname and not (url.username or url.password or url.fragment)


def shingles(sections):
    # Character presentation changes do not hide duplicated source text.
    words = re.findall(r'\w+', ' '.join(part.text for part in sections).casefold())
    return ' '.join(words), set(zip(words, words[1:], words[2:]))


def candidate(manifest, folder):
    reviewed = []
    seen_urls = set()
    for meta, raw, _ in approved():
        reviewed.append(shingles(extract(raw, meta['kind'])))
    inventory, passages = [], []
    documents = manifest.get('documents')
    if manifest.get('version') != 1 or not isinstance(documents, list) or not 1 <= len(documents) <= 50:
        raise ValueError('Use version 1 and a bounded set of 1 to 50 approved documents')
    for row in documents:
        if row.get('approval') != 'approved' or any(not isinstance(row.get(k),str) or not row[k].strip() for k in REQUIRED):
            raise ValueError('Approval and reviewed source metadata are required')
        if not official_url(row['source_url']) or row['license_url'] not in LICENSES:
            raise ValueError('Record a reviewed HTTPS source and permitted license')
        published = date.fromisoformat(row['published_on'])
        review = date.fromisoformat(row['review_date'])
        receipt = datetime.fromisoformat(row['retrieved_at'])
        if receipt.tzinfo is None or not published <= receipt.date() <= review <= datetime.now(timezone.utc).date():
            raise ValueError('Inconsistent source dates')
        if row['language'] != 'en' or row.get('extraction','digital') != 'digital':
            raise ValueError('The English candidate requires reviewed digital text; OCR and other languages remain separate')
        path = (folder/row['path']).resolve()
        if Path(row['path']).is_absolute() or not path.is_relative_to(folder.resolve()):
            raise ValueError('Source file must be beneath the review directory')
        with path.open('rb') as stream:
            raw = stream.read(MAX_BYTES+1)
        if digest(raw) != row['sha256'] or len(raw)>MAX_BYTES:
            raise ValueError('Source checksum or byte limit failure')
        sections = extract(raw, row['kind'])
        text, bag = shingles(sections)
        if row['source_url'] in seen_urls or any(text==source or (bag and len(bag & terms)/len(bag | terms)>=.90)
                                                 for source,terms in reviewed):
            raise ValueError('Duplicate source or near-duplicate text requires review')
        seen_urls.add(row['source_url'])
        reviewed.append((text,bag))
        meta = {key:row[key] for key in REQUIRED if key != 'path'}
        meta.update(approval='approved', extraction='digital', document_id=stable_id(row['source_url']),
                    language_check='operator decision; automated script check')
        if re.search(r'[\u0900-\u097f]', text):
            raise ValueError('Mixed or non-English script requires manual language review')
        doc_version = stable_id(json.dumps(meta,sort_keys=True))
        meta['document_version_id'] = doc_version
        inventory.append(meta)
        for part in chunks(sections, doc_version):
            passages.append({**part,'body':part['text'],'title':meta['title'],'metadata':meta})
    if len(passages)>2000:
        raise ValueError('Candidate exceeds passage limit')
    blob = build(passages)
    ids = [p['id'] for p in passages]
    check = fingerprint(blob, ids)
    restore(blob, ids, MODEL, check)
    return blob, {'documents':inventory, 'position_map':passages, 'checksum':check, 'embedding':MODEL,
                  'activation':'private candidate only'}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('review_manifest',type=Path)
    cli.add_argument('output',type=Path)
    args = cli.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to(PRIVATE.resolve()) or output == PRIVATE.resolve():
        cli.error('Choose an unused private evaluation folder')
    output.mkdir(parents=True,exist_ok=False)
    try:
        manifest = json.loads(args.review_manifest.read_bytes())
        blob, info = candidate(manifest,args.review_manifest.resolve().parent)
        atomic_write(output/'candidate.faiss',blob)
        atomic_write(output/'candidate.json',json.dumps(info,ensure_ascii=False,indent=2).encode())
    except (OSError, ValueError, KeyError, TypeError) as error:
        atomic_write(output/'failed.json',json.dumps({'status':'failed','reason':str(error)}).encode())
        raise SystemExit('Candidate failed review. See the private failure report.') from None
    print(json.dumps({'documents':len(info['documents']),'passages':len(info['position_map']),
                      'bytes':len(blob),'checksum':info['checksum']}))


if __name__=='__main__':
    main()
