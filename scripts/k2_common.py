"""Private, offline experiment envelope. Invoke individual stages as separate processes."""
from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path
import importlib.metadata
import json
import os
import platform
import random
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'backend'),str(ROOT/'deploy')]
from app.core.loopback import install
install()
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',LLM_PROVIDER='disabled',
                  LLM_DAILY_REQUESTS='0',KM_WEATHER_PROVIDER='disabled',OMP_NUM_THREADS='2')
BASE=ROOT/'.local/evaluations'
OUT=BASE/'phase-k2'
OUT.mkdir(exist_ok=True)
G=BASE/'phase-g-part1'
STUDY=G/(G/'latest.txt').read_text().strip()
RAG=BASE/'phase-d-part1'


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def save(name,data):
    target=OUT/name
    temporary=target.with_suffix('.tmp')
    temporary.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
    temporary.replace(target)


def experiment(name,run):
    from run_market_research import peak_rss
    import numpy as np
    random.seed(42)
    np.random.seed(42)
    start=datetime.now(timezone.utc)
    clock=time.perf_counter()
    cpu=time.process_time()
    result=run()
    result['execution']=dict(start=start.isoformat(),seconds=round(time.perf_counter()-clock,3),
        cpu_seconds=round(time.process_time()-cpu,3),peak_rss=peak_rss(),seed=42,python=platform.python_version(),
        code_sha256=digest(Path(sys.argv[0])),versions={k:importlib.metadata.version(k) for k in
        ('torch','torchvision','scikit-learn','xgboost','numpy','faiss-cpu')})
    save(name+'.json',result)
    print(name,result['execution'],flush=True)

