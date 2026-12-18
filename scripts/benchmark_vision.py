"""Measure local screening on one pinned held-out image in fresh processes."""
import argparse
from io import BytesIO
import json
from pathlib import Path
from statistics import median, quantiles
import subprocess
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]


def worker(backend, prewarm):
    sys.path.insert(0, str(backend))
    from fastapi.testclient import TestClient
    from PIL import Image
    from app.core.config import Settings
    from app.main import create_app
    from app.vision import service

    service.ROOT = ROOT / 'models/vision'
    folder, meta = service.artifact_files()
    raw = (ROOT / meta['test_examples'][0]['path']).read_bytes()
    with Image.open(BytesIO(raw)) as image:
        mime = Image.MIME[image.format]
    settings = Settings(vision_prewarm=prewarm)
    app = create_app(settings)
    started = perf_counter()
    requests = []
    with TestClient(app) as client:
        ready = (perf_counter() - started) * 1000
        for _ in range(9):
            start = perf_counter()
            response = client.post('/api/v1/disease/predict', files={'image': ('held-out', raw, mime)})
            elapsed = (perf_counter() - start) * 1000
            requests.append({'ms': elapsed, 'status': response.status_code,
                             'outcome': response.json().get('outcome')})
    print(json.dumps({'model': folder.name, 'lifespan_startup_ms': ready, 'requests': requests}))


def summarize(samples):
    return {'n': len(samples), 'min_ms': min(samples), 'median_ms': median(samples),
            'max_ms': max(samples),
            'p95_ms': quantiles(samples, n=100, method='inclusive')[94] if len(samples) >= 20 else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--backend', type=Path, default=ROOT/'backend')
    parser.add_argument('--processes', type=int, choices=range(3, 11), default=5)
    parser.add_argument('--prewarm', action='store_true')
    parser.add_argument('--worker', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        worker(args.backend, args.prewarm)
        return
    if not args.output.resolve().is_relative_to((ROOT/'.local').resolve()):
        parser.error('Write the results under .local')
    command = [sys.executable, str(Path(__file__).resolve()), str(args.output),
               '--worker', '--backend', str(args.backend.resolve())]
    if args.prewarm:
        command.append('--prewarm')
    runs = [json.loads(subprocess.check_output(command, text=True, timeout=90)) for _ in range(args.processes)]
    all_requests = [item for run in runs for item in run['requests']]
    results = {'prewarm': args.prewarm, 'processes': runs,
               'startup': summarize([run['lifespan_startup_ms'] for run in runs]),
               'first_request': summarize([run['requests'][0]['ms'] for run in runs]),
               'startup_plus_first': summarize([run['lifespan_startup_ms'] + run['requests'][0]['ms'] for run in runs]),
               'warm': summarize([item['ms'] for run in runs for item in run['requests'][1:]]),
               'http_errors': sum(item['status'] >= 400 for item in all_requests)}
    args.output.write_text(json.dumps(results, indent=2), encoding='utf-8')
    print(json.dumps({k:v for k,v in results.items() if k != 'processes'}))


if __name__ == '__main__':
    main()
