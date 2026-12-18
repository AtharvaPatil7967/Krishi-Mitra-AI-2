"""Descriptive single-station pilot using original-named CC BY 4.0 files only."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

from PIL import ImageOps
from vision_phase_b import ROOT, HISTORICAL_SHA, historical_bank, overlaps, proportion
from app.vision.preprocessing import decode, hashes
from app.vision.service import predict, artifact_files
from app.services.preprocessing import canonical

CROPS = {canonical(name):name for name in ("Potato","Tomato")}

ARCHIVE = '549c7f3343422fa2b77b6fb2c5009a52215aa00626b2646435ba19f4826f8192'
SOURCE = '10.17632/d5b3fzpw3g.1'
MAP = {'Healthy':'Potato___healthy', 'Fungal Late Blight':'Potato___Late_blight',
       'Bacterial Soft Rot':'unknown_disease', 'Viral Leaf Roll':'unknown_disease',
       'Viral PVX':'unknown_disease', 'Viral PVY':'unknown_disease'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if any(not path.resolve().is_relative_to((ROOT/'.local').resolve()) for path in (args.archive,args.output)):
        parser.error('Use protected private local paths')
    if sha256(args.archive.read_bytes()).hexdigest() != ARCHIVE:
        raise ValueError('Publisher archive checksum mismatch')
    split = (ROOT/'data/processed/images/splits.json').read_bytes()
    if sha256(split).hexdigest() != HISTORICAL_SHA:
        raise ValueError('Historical split changed')
    history = historical_bank(ROOT, json.loads((ROOT/'data/raw/images/manifest.json').read_bytes())['records'],
                              json.loads(split)['records'])
    rows, kept, counts, quarantined = [], [], Counter(), []
    with ZipFile(args.archive) as z:
        for item in sorted(z.infolist(), key=lambda x: x.filename):
            name = PurePosixPath(item.filename)
            if item.is_dir() or not name.name.startswith('orig_'):
                continue
            source_label = name.parent.name
            reference = MAP[source_label]
            counts[source_label] += 1
            data = z.read(item)
            image = decode(data, 'image/jpeg')
            pixels, dhash = hashes(image)
            boxes = [(image.width//d, image.height//d, image.width-image.width//d, image.height-image.height//d)
                     for d in (8,4)]
            variants = [image, *(image.crop(box) for box in boxes)]
            fp = sha256(data).hexdigest(), pixels, dhash, {
                hashes(candidate)[1] for view in variants for candidate in (view, ImageOps.mirror(view))
            }
            if any(overlaps(fp, previous) for previous in history):
                quarantined.append({'path':item.filename, 'reason':'historical_overlap'})
                continue
            if any(overlaps(fp, previous) for previous in kept):
                quarantined.append({'path':item.filename, 'reason':'within_pilot_near_or_exact_duplicate'})
                continue
            kept.append(fp)
            rows.append(dict(path=item.filename, sha256=fp[0], source_label=source_label,
                             benchmark_label=reference, study='BARI-Khulshi-v1'))
        # Freeze the eligible images and label mapping before asking for predictions.
        manifest = {'source':SOURCE, 'publisher':'Ayesha Banu and Kaushik Deb', 'license':'CC BY 4.0',
                    'archive_sha256':ARCHIVE, 'historical_manifest_sha256':HISTORICAL_SHA,
                    'orig_filename_counts':dict(counts), 'quarantine':quarantined, 'rows':rows}
        raw = json.dumps(manifest, indent=2).encode()
        args.output.with_name('banu-pilot-manifest.json').write_bytes(raw)
        results = {}
        labels, predicted = {}, {}
        for row in rows:
            response = predict(z.read(row['path']), 'image/jpeg')
            valid = response.status == 'classified'
            accepted = CROPS[response.crop_id] + '___' + response.disease_id if valid else None
            predicted.setdefault(row['source_label'],Counter())[accepted or 'abstained'] += 1
            entry = results.setdefault(row['source_label'], Counter())
            entry['n'] += 1
            entry['accepted'] += valid
            entry['reference_match'] += accepted == row['benchmark_label']
            entry['quality_rejected'] += response.screening_state == 'insufficient_quality'
            with_crop = predict(z.read(row['path']), 'image/jpeg', canonical('Potato'))
            entry['accepted_with_potato_hint'] += with_crop.status == 'classified'
            labels[row['source_label']] = row['benchmark_label']
    known = [stats for name,stats in results.items() if labels[name] != 'unknown_disease']
    unknown = [stats for name,stats in results.items() if labels[name] == 'unknown_disease']
    folder,meta = artifact_files()
    report = {'manifest_sha256':sha256(raw).hexdigest(),'model':folder.name,'checkpoint_sha256':meta['weights_sha256'],
              'scope':'Publisher labels, original-named files, single Bangladesh study; capture group and original-to-augmentation linkage unavailable.',
              'counts':dict(counts),'excluded':dict(Counter(x['reason'] for x in quarantined)),
              'rows_by_label':{k:dict(v) for k,v in results.items()},
              'predicted_labels_by_source':{k:dict(v) for k,v in predicted.items()},
              'supported_coverage':proportion(sum(x['accepted'] for x in known),sum(x['n'] for x in known)),
              'supported_accepted_correctness':proportion(sum(x['reference_match'] for x in known),sum(x['accepted'] for x in known)),
              'unknown_disease_acceptance':proportion(sum(x['accepted'] for x in unknown),sum(x['n'] for x in unknown)),
              'supported_coverage_with_potato_hint':proportion(sum(x['accepted_with_potato_hint'] for x in known),sum(x['n'] for x in known)),
              'unknown_disease_acceptance_with_potato_hint':proportion(sum(x['accepted_with_potato_hint'] for x in unknown),sum(x['n'] for x in unknown))}
    args.output.write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report))


if __name__=='__main__':
    main()
