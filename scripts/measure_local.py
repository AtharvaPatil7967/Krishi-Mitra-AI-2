"""Small read-only benchmark. No paid or weather-provider requests."""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from math import ceil
from pathlib import Path
from statistics import median
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'backend'))
os.environ.update(LLM_PROVIDER='disabled', LLM_DAILY_REQUESTS='0', KM_LOG_LEVEL='WARNING')
from fastapi.testclient import TestClient
from app.main import app


def main():
    example = json.loads((ROOT/'docs/FORECAST_REQUEST.json').read_bytes())
    prices = {k: example[k] for k in ('commodity_id','market_id','variety_id','grade')}
    prices.update(start_date=example['origin_date'], end_date=example['origin_date'])
    operations = {
        'health': ('GET', '/health', {}, None),
        'prices': ('GET', '/api/v1/markets/prices', {'params': prices}, 'items'),
        'replay': ('POST', '/api/v1/markets/forecast', {'json': example}, 'predicted_modal'),
        'retrieval': ('GET', '/api/v1/knowledge/search', {'params': {'q':'potato irrigation'}}, 'passages'),
        'assistant': ('POST', '/api/v1/assistant/chat', {'json': {'message':'tomato price in Pune'}}, 'tools'),
    }
    with TestClient(app) as client:
        def sample(operation):
            method, path, kwargs, field = operation
            start = perf_counter()
            response = client.request(method, path, **kwargs)
            body = response.json()
            valid = response.is_success and (not field or bool(body.get(field)))
            return (perf_counter()-start)*1000, valid

        for name, operation in operations.items():
            first, ok = sample(operation)
            warm = [sample(operation) for _ in range(12)]
            times = sorted(elapsed for elapsed, _ in warm)
            print(name, 'first_ms', round(first,2), 'warm_median_ms', round(median(times),2),
                  'warm_p95_ms', round(times[ceil(.95*len(times))-1],2),
                  'errors', int(not ok)+sum(not success for _,success in warm))
        with ThreadPoolExecutor(4) as pool:
            samples = list(pool.map(sample, [operations['prices']]*12))
        print('four concurrent readers, 12 prices requests, errors', sum(not ok for _,ok in samples),
              'max_ms', round(max(ms for ms,_ in samples),2))


if __name__ == '__main__':
    main()
