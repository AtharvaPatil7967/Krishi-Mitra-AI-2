"""Offline comparison on frozen historical populations, with validation-only fitting."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import log_softmax
from sklearn.metrics import roc_auc_score
import torch

from vision_phase_b import ROOT, CLASSES, NEGATIVE, checked_bytes, score
from app.vision.preprocessing import decode, transform, quality_issue
from app.vision.service import artifact_files, load


def normalize(x):
    return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12)


def main(diagnostics=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if not args.output.resolve().is_relative_to((ROOT / '.local').resolve()):
        parser.error('Use a private local output')
    folder, meta = artifact_files()
    if meta['selected'] != 'mobilenet_v3_small':
        raise ValueError('This registered embedding experiment requires MobileNetV3-small')
    manifest = (ROOT / 'data/processed/images/splits.json').read_bytes()
    if sha256(manifest).hexdigest() != meta['dataset_manifest_sha256']:
        raise ValueError('Historical manifest changed')
    all_rows = json.loads(manifest)['records']
    model, head, mean, scale = load(folder.name, meta['weights_sha256'])

    def infer(split):
        rows = [r for r in all_rows if r['split'] == split]
        logits, features, gates, expected_quality = [], [], [], []
        with torch.inference_mode():
            for offset in range(0, len(rows), 16):
                images = [decode(checked_bytes(ROOT, row['path'].replace(chr(92), '/'), row['sha256']))
                          for row in rows[offset:offset+16]]
                for image in images:
                    issue = quality_issue(image)
                    viable = float(np.asarray(image, dtype=float).std() / 255) >= meta['quality_std_min']
                    gates.append(viable)
                    expected_quality.append(issue[0] if issue else None)
                embedding = model(torch.stack([transform(image) for image in images]))
                features.append(embedding.numpy())
                logits.append(head((embedding-mean)/scale).numpy())
        labels = np.asarray([CLASSES.index(r['label']) if r['label'] in CLASSES else -1 for r in rows])
        return rows, np.concatenate(logits), np.concatenate(features), labels, gates, expected_quality

    _, _, train_features, train_labels, _, _ = infer('train')
    train_unit = normalize(train_features)
    centroids = normalize(np.stack([train_unit[train_labels == i].mean(0) for i in range(len(CLASSES))]))
    validation = infer('validation')
    logits, labels = validation[1], validation[3]
    known = labels >= 0
    fit = minimize_scalar(lambda lt: -np.mean(log_softmax(logits[known]/np.exp(lt), axis=1)[
                         np.arange(known.sum()), labels[known]]),
                         bounds=(np.log(.05), np.log(10)), method='bounded')
    if not fit.success:
        raise ValueError('Temperature fit failed')
    temperature = float(np.exp(fit.x))

    def evaluate(values):
        labels_in, logits, embeddings, labels, viable, issues = values
        raw_log = log_softmax(logits, axis=1)
        raw = np.exp(raw_log)
        scaled = np.exp(log_softmax(logits / temperature, axis=1))
        top = raw.argmax(axis=1)
        old, new, calibrated = {}, {}, {}
        rows = []
        threshold = meta['abstention']['threshold']
        for i, row in enumerate(labels_in):
            # Historical positives supply the correct crop; the primary unknown
            # cohort supplies no crop hint. This matches the frozen service audit.
            supported = labels[i] >= 0
            label = row['label'] if supported else 'unknown_crop'
            accepted = bool(raw[i, top[i]] >= threshold and viable[i] and
                            (not supported or CLASSES[top[i]].split('___')[0] == label.split('___')[0]))
            name = CLASSES[top[i]] if accepted else None
            rows.append({'image_id': i, 'label': label})
            old[i] = (raw[i].tolist(), name)
            new[i] = (raw[i].tolist(), name if issues[i] is None else None)
            calibrated[i] = (scaled[i].tolist(), name)
        ood = {}
        if np.unique(labels >= 0).size == 2:
            confidence = {'max_softmax': raw.max(axis=1), 'negative_entropy': (raw*raw_log).sum(axis=1),
                          'nearest_training_centroid_cosine': (normalize(embeddings)@centroids.T).max(axis=1)}
            ood = {name: float(roc_auc_score(labels>=0, value)) for name,value in confidence.items()}
        positive, negative = Counter(), Counter()
        lost_correct, lost_wrong, lost_unknown = 0, 0, 0
        for i, issue in enumerate(issues):
            if issue is None:
                continue
            (positive if labels[i] >= 0 else negative)[issue] += 1
            accepted = old[i][1]
            if accepted is not None:
                lost_unknown += int(labels[i] < 0)
                lost_correct += int(labels[i] >= 0 and accepted == rows[i]['label'])
                lost_wrong += int(labels[i] >= 0 and accepted != rows[i]['label'])
        raw_result = score(rows, old)
        new_result = score(rows, new)
        fit_result = score(rows, calibrated)
        extra = diagnostics(labels_in, labels, raw, scaled, new) if diagnostics else {}
        return {**extra, 'raw': raw_result, 'quality_policy': new_result, 'temperature': {
                    'ece10': fit_result['ece10'], 'brier': fit_result['brier']},
                'supported_quality_flags': dict(positive), 'unknown_quality_flags': dict(negative),
                'additional_rejections': {'correct':lost_correct,'wrong':lost_wrong,'unknown':lost_unknown},
                'supported_vs_unknown_auroc': ood}

    result = {'model': folder.name, 'checkpoint_sha256': meta['weights_sha256'],
              'historical_manifest_sha256': meta['dataset_manifest_sha256'],
              'temperature_fit_partition': 'historical PlantVillage validation',
              'temperature': temperature, 'unknown_metrics': 'AUROC diagnostic; no new rule deployed',
              'validation': evaluate(validation)}
    for split in ('test', 'external'):
        result[split] = evaluate(infer(split))
        if result[split]['raw']['confusion'] != meta[split]['raw']['confusion_matrix']:
            raise ValueError('Frozen checkpoint confusion matrix failed replay')
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False), encoding='utf-8')
    print(json.dumps({key:result[key] for key in ('model','temperature','historical_manifest_sha256')}))


if __name__ == '__main__':
    main()
