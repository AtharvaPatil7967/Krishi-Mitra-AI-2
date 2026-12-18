"""Acquire into an offline review manifest. Publication is a separate atomic command."""
import json
import sys
from pathlib import Path
from time import sleep, time
from uuid import uuid4
from sqlalchemy import text
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"backend"))
from app.knowledge.ingestion import article, archive, atomic_write, fetch_article
from app.knowledge.catalog import ARTICLES, DATA
from app.repositories.database import engine

def acquire():
    run = uuid4()
    with engine().begin() as db:
        db.execute(text("INSERT INTO knowledge_runs(id,operation,status) VALUES(:id,'acquire','running')"), {"id":run})
    key = ""
    try:
        results = {}
        for key in ARTICLES:
            if '--resume' in sys.argv:
                snapshots = sorted((DATA/key).glob('*/metadata.json'), key=lambda p: p.stat().st_mtime)
                if snapshots and snapshots[-1].stat().st_mtime > time() - 3600:
                    results[key] = str(snapshots[-1].relative_to(DATA))
                    continue
            for attempt in range(3):
                try:
                    raw = fetch_article(key, attempt)
                    break
                except (OSError, TimeoutError):
                    if attempt == 2:
                        raise
                    sleep(1)
            meta, abstract = article(key, raw)
            results[key] = archive(meta, abstract)
            print(key, meta["title"], flush=True)
        atomic_write(DATA/"review.json", json.dumps(results, indent=2).encode())
    except Exception as exc:
        with engine().begin() as db:
            db.execute(text("UPDATE knowledge_runs SET finished_at=now(),status='failed',detail=:msg WHERE id=:id"),
                       {"id": run, "msg": key + " " + type(exc).__name__})
        raise
    with engine().begin() as db:
        db.execute(text("UPDATE knowledge_runs SET finished_at=now(),status='success' WHERE id=:id"), {"id":run})

if __name__ == "__main__":
    acquire()
