"""Private offline manifest audit and paired screening scorecard.

No training, downloads, checkpoint loading or promotion. See the Phase B protocol.
"""
import argparse
from collections import Counter
from hashlib import sha256
import json
from math import isfinite, isclose, sqrt
from pathlib import Path, PurePosixPath
import re
from random import Random
import sys
from urllib.parse import urlsplit

from PIL import ImageOps

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'backend'))
from app.vision.dataset import CLASSES
from app.vision.preprocessing import decode, hashes

NEGATIVE = {'unknown_crop', 'unknown_disease', 'non_leaf', 'ambiguous', 'unusable'}
PARTITIONS = {'train', 'development', 'calibration', 'external'}
GROUP_KEYS = {'plant', 'leaf', 'farm', 'photographer', 'device', 'session', 'capture_day'}
DIGEST = re.compile(r'[a-f0-9]{64}')
BASELINE_VERSION = '20261118T050148Z-30a6a2cc'
BASELINE_SHA = '5664a34d2343322d0d28f95ce938c86f358a0b97094fc293d71bcaee720fc7b7'
HISTORICAL_SHA = '58134005404255e09853da2c0d41f62bbd251f5dd6bccffb8c937bc996a1e882'


def required_string(row, key):
    value = row.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'Missing {key}')
    return value


def checked_bytes(root, path, expected):
    name = PurePosixPath(path)
    if name.is_absolute() or '..' in name.parts or '\\' in path or ':' in path:
        raise ValueError('Invalid image path')
    file = (root / path).resolve()
    if not file.is_relative_to(root.resolve()) or not DIGEST.fullmatch(expected):
        raise ValueError('Invalid image identity')
    with file.open('rb') as stream:
        raw = stream.read(5 * 1024 * 1024 + 1)
    if sha256(raw).hexdigest() != expected:
        raise ValueError('Image checksum mismatch')
    return raw


def historical_bank(root, raw_rows, retained_rows):
    records = {r['path']: r for r in [*raw_rows, *retained_rows]}
    # Existing Windows acquisition manifests used native separators.
    return [fingerprint(root, r['path'].replace(chr(92), '/'), r['sha256']) for r in records.values()]


def fingerprint(root, path, expected):
    image = decode(checked_bytes(root, path, expected))
    pixels, full = hashes(image)
    # Conservative centered crops plus flips. Arbitrary crops still need provenance review.
    boxes = [(image.width//8, image.height//8, image.width-image.width//8, image.height-image.height//8),
             (image.width//4, image.height//4, image.width-image.width//4, image.height-image.height//4)]
    views = [image, *(image.crop(box) for box in boxes)]
    variants = {hashes(v)[1] for view in views for v in (view, ImageOps.mirror(view))}
    return expected, pixels, full, variants


def overlaps(a, b):
    return (a[0] == b[0] or a[1] == b[1]
            or any((a[2] ^ h).bit_count() <= 4 for h in b[3])
            or any((b[2] ^ h).bit_count() <= 4 for h in a[3]))


def audit(bundle, image_root, historical):
    if bundle.get('version') not in (1, 2):
        raise ValueError('Unsupported manifest version')
    sources = {}
    for source in bundle['sources']:
        key = required_string(source, 'source_id')
        if key in sources or source.get('approval') != 'approved':
            raise ValueError('Duplicate or unapproved source')
        for k in ('publisher', 'revision', 'spdx', 'rights_evidence', 'reviewer', 'historical_overlap_review'):
            required_string(source, k)
        url = urlsplit(required_string(source, 'url'))
        if url.scheme != 'https' or not url.hostname or url.username or url.password:
            raise ValueError('Invalid source URL')
        if source.get('spdx') not in {'CC-BY-4.0','CC-BY-SA-4.0','CC-BY-SA-3.0','CC0-1.0','documented-permission'}:
            raise ValueError('License requires explicit documented permission')
        scopes = set(source.get('permitted_partitions', []))
        if not scopes or scopes - PARTITIONS:
            raise ValueError('Missing approved partition scope')
        sources[key] = scopes

    rows = bundle['images']
    if not 0 < len(rows) <= 2500:
        raise ValueError('Manifest must contain 1 to 2500 images per audited bundle')
    seen, groups, studies, checked = set(), {}, {}, []
    for row in rows:
        ident = required_string(row, 'image_id')
        split = required_string(row, 'partition')
        source = required_string(row, 'source_id')
        label = required_string(row, 'label')
        if ident in seen or split not in sources.get(source, set()):
            raise ValueError('Duplicate image ID or unauthorized partition')
        seen.add(ident)
        if label not in CLASSES and label not in NEGATIVE:
            raise ValueError('Unapproved label')
        required_string(row, 'label_evidence')
        if split == 'calibration' and bundle['version'] < 2:
            raise ValueError('Calibration requires a version 2 manifest')
        if split in ('calibration', 'external'):
            required_string(row, 'label_reviewer')
            required_string(row, 'independence_group')
        study = required_string(row, 'study_id')
        studies.setdefault(study, set()).add(split)
        if studies[study].intersection({'calibration', 'external'}) and len(studies[study]) > 1:
            raise ValueError('External source study overlaps training or development, or calibration study crosses partitions')
        labels = row['groups']
        if not isinstance(labels, dict) or set(labels) - GROUP_KEYS or 'session' not in labels:
            raise ValueError('Supply pseudonymous group identifiers including capture session')
        for kind in labels:
            group = required_string(labels, kind)
            previous = groups.setdefault((kind, group), split)
            if previous != split:
                raise ValueError('Capture group spans partitions')
        assets = fingerprint(image_root, required_string(row, 'path'), required_string(row, 'sha256'))
        if assets[0] in historical or any(overlaps(assets, item) for item in historical.values()):
            raise ValueError(f'Historical overlap requires review: {ident}')
        for prior, other in checked:
            if overlaps(assets, other):
                raise ValueError(f'Duplicate candidate requires review: {prior["image_id"]}, {ident}')
        checked.append((row, assets))
    return dict(Counter((r['partition'], r['label']) for r in rows))


def interval(success, n):
    if not n:
        return None
    rate, z = success/n, 1.95996398454
    center = (rate + z*z/(2*n))/(1+z*z/n)
    half = z*sqrt(rate*(1-rate)/n+z*z/(4*n*n))/(1+z*z/n)
    return [max(0., center-half), min(1., center+half)]


def proportion(hits, total):
    return {'hits': hits, 'n': total, 'rate': hits/total if total else None, 'wilson95': interval(hits,total)}


def score(rows, prediction):
    supported = [r for r in rows if r['label'] in CLASSES]
    matrix = [[0 for _ in CLASSES] for _ in CLASSES]
    confidence, brier = [], []
    for row in supported:
        probs, _ = prediction[row['image_id']]
        actual, best = CLASSES.index(row['label']), max(range(len(CLASSES)), key=probs.__getitem__)
        matrix[actual][best] += 1
        confidence.append((probs[best], actual == best))
        brier.append(sum((p-(i == actual))**2 for i,p in enumerate(probs)))
    classes = {}
    for i, name in enumerate(CLASSES):
        tp, actual, guessed = matrix[i][i], sum(matrix[i]), sum(r[i] for r in matrix)
        classes[name] = {'support': actual, 'recall': tp/actual if actual else None,
                         'precision': tp/guessed if guessed else None,
                         'f1': 2*tp/(actual+guessed) if actual else None}
    accepted = [(r, prediction[r['image_id']]) for r in supported if prediction[r['image_id']][1] is not None]
    correct = sum(r['label'] == result[1] for r,result in accepted)
    n = len(supported)
    measured = [row for row in classes.values() if row['support']]
    healthy = [i for i, name in enumerate(CLASSES) if name.endswith('___healthy')]
    healthy_hits = sum(matrix[i][j] for i in healthy for j in healthy)
    disease_hits = sum(matrix[i][j] for i in range(len(CLASSES)) if i not in healthy
                       for j in range(len(CLASSES)) if j not in healthy)
    healthy_count = sum(sum(matrix[i]) for i in healthy)
    ece = 0
    for i in range(10):
        bucket = [(p,y) for p,y in confidence if min(int(p*10),9) == i]
        if bucket:
            ece += abs(sum(p-y for p,y in bucket))/n
    unknown = {}
    for kind in sorted(NEGATIVE):
        subset = [r for r in rows if r['label'] == kind]
        unknown[kind] = proportion(sum(prediction[r['image_id']][1] is not None for r in subset),len(subset))
    return {'accuracy': proportion(sum(x[i] for i,x in enumerate(matrix)),n), 'confusion':matrix,
            'classes': classes, 'macro_f1': sum(v['f1'] for v in classes.values())/len(CLASSES)
            if all(v['support'] for v in classes.values()) else None,
            'coverage': proportion(len(accepted),n), 'selective_accuracy': proportion(correct,len(accepted)),
            'wrong_acceptance': proportion(len(accepted)-correct,n), 'unknown_acceptance':unknown,
            'brier':sum(brier)/n if n else None, 'ece10':ece if n else None,
            'macro_precision':sum(row['precision'] or 0 for row in measured)/len(measured) if measured else None,
            'macro_recall':sum(row['recall'] for row in measured)/len(measured) if measured else None,
            'weighted_f1':sum(row['f1']*row['support'] for row in measured)/n if n else None,
            'healthy_diseased_accuracy':proportion(healthy_hits+disease_hits,n),
            'healthy_recall':proportion(healthy_hits,healthy_count),
            'diseased_recall':proportion(disease_hits,n-healthy_count),
            'supported_rejection':proportion(n-len(accepted),n)}


def predictions(record, manifest_sha, expect, ids):
    if record.get('manifest_sha256') != manifest_sha or record.get('model') != expect:
        raise ValueError('Prediction identity mismatch')
    out = {}
    for row in record['predictions']:
        key, probs, accepted = row['image_id'], row['probabilities'], row['accepted_label']
        if (key in out or len(probs) != len(CLASSES)
                or any(type(p) not in (int,float) or not isfinite(p) or not 0 <= p <= 1 for p in probs)
                or not isclose(sum(probs),1.,abs_tol=1e-6)):
            raise ValueError('Invalid prediction probabilities or repeated ID')
        if accepted is not None and accepted != CLASSES[max(range(len(CLASSES)),key=probs.__getitem__)]:
            raise ValueError('Acceptance must match top label or abstain')
        out[key] = (probs, accepted)
    if out.keys() != ids:
        raise ValueError('External predictions must cover exactly the same images')
    return out


def grouped_macro_delta(rows, baseline, candidate):
    """Paired cluster bootstrap. Undefined when class support is unstable."""
    groups = {}
    for row in rows:
        if row['label'] in CLASSES:
            groups.setdefault(row['independence_group'], []).append(row)
    units = list(groups.values())
    if len(units) < 10:
        return {'groups':len(units), 'ci95':None, 'usable_replicates':0}

    # Resample pre-aggregated confusion matrices instead of full predictions.
    def matrices(members):
        counts = [[[0]*len(CLASSES) for _ in CLASSES] for _ in range(2)]
        for row in members:
            key, actual = row['image_id'], CLASSES.index(row['label'])
            for result, matrix in zip((baseline,candidate),counts):
                probs,_ = result[key]
                label = max(range(len(CLASSES)),key=probs.__getitem__)
                matrix[actual][label] += 1
        return counts

    def f1(matrix):
        support = [sum(row) for row in matrix]
        if not all(support):
            return None
        return sum(2*matrix[i][i]/(n+sum(row[i] for row in matrix))
                   for i,n in enumerate(support))/len(CLASSES)

    import numpy as np
    counts = np.array([matrices(unit) for unit in units])
    rng = Random(42)
    deltas = []
    for _ in range(2000):
        sample = counts[rng.choices(range(len(units)),k=len(units))].sum(axis=0)
        old,new = map(f1,sample.tolist())
        if old is not None and new is not None:
            deltas.append(new-old)
    ci = np.quantile(deltas,[.025,.975]).tolist() if len(deltas)>=1800 else None
    return {'groups':len(units), 'ci95':ci, 'usable_replicates':len(deltas)}


def compare(bundle, digest, baseline, candidate, registration):
    original = {'version':BASELINE_VERSION,'checkpoint_sha256':BASELINE_SHA}
    if (registration.get('manifest_sha256') != digest or registration.get('baseline') != original
            or registration.get('protocol') != 'phase-b-v1'):
        raise ValueError('Freeze manifest, baseline and protocol before evaluation')
    proposed = registration['candidate']
    required_string(proposed,'version')
    if proposed['version'] == original['version'] or not DIGEST.fullmatch(proposed['checkpoint_sha256']):
        raise ValueError('Candidate must have a separate registered identity')
    rows = [row for row in bundle['images'] if row['partition']=='external']
    populations = {r['label'] for r in rows}
    if not set(CLASSES + ['unknown_crop','non_leaf']) <= populations:
        raise ValueError('Independent test lacks required evaluation populations')
    ids = {r['image_id'] for r in rows}
    old = predictions(baseline,digest,original,ids)
    new = predictions(candidate,digest,proposed,ids)
    delta = Counter()
    for row in rows:
        key,label = row['image_id'],row['label']
        a,b = old[key][1],new[key][1]
        delta[(label,'coverage')] += int(b is not None)-int(a is not None)
        if label in CLASSES:
            delta[(label,'correct_accepted')] += int(b == label)-int(a == label)
    return {'baseline':score(rows,old),'candidate':score(rows,new),
            'paired_delta_counts':{f'{k}:{metric}':n for (k,metric),n in sorted(delta.items())},
            'paired_macro_f1_uncertainty':grouped_macro_delta(rows,old,new),
            'promotion':'requires independent grouped uncertainty review and operator approval'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bundle',type=Path)
    parser.add_argument('image_root',type=Path)
    parser.add_argument('--paired',nargs=3,type=Path,metavar=('BASELINE','CANDIDATE','REGISTRATION'))
    args=parser.parse_args()
    raw=args.bundle.read_bytes()
    holdout=json.loads(raw)
    split_raw=(ROOT/'data/processed/images/splits.json').read_bytes()
    if sha256(split_raw).hexdigest()!=HISTORICAL_SHA:
        raise ValueError('Baseline split digest mismatch')
    original=json.loads((ROOT/'data/raw/images/manifest.json').read_bytes())
    bank=historical_bank(ROOT,original['records'],json.loads(split_raw)['records'])
    count=audit(holdout,args.image_root,{fp[0]:fp for fp in bank})
    result={'manifest_sha256':sha256(raw).hexdigest(),'counts':{f'{p}:{label}':n for (p,label),n in count.items()},
            'historical_files_checked':len(bank)}
    if args.paired:
        result['paired']=compare(holdout,result['manifest_sha256'],*(json.loads(p.read_bytes()) for p in args.paired))
    print(json.dumps(result,indent=2,allow_nan=False))


if __name__=='__main__':
    main()
