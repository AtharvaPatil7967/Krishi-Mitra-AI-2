"""Install the two hash-pinned public CPU model assets."""
import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile
import httpx
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from app.knowledge.embedding import DIR, FILES, REV, check

if __name__ == "__main__":
    DIR.mkdir(parents=True, exist_ok=True)
    for name, (limit, _) in FILES.items():
        path = DIR / name
        if path.exists():
            check(name, path.read_bytes())
            continue
        url = f"https://huggingface.co/minishlab/potion-base-8M/resolve/{REV}/{name}"
        data = bytearray()
        with httpx.stream("GET", url, timeout=45, follow_redirects=True) as response:
            response.raise_for_status()
            for block in response.iter_bytes(65536):
                data.extend(block)
                if len(data) > limit:
                    raise ValueError("Model size exceeded")
        check(name, bytes(data))
        with NamedTemporaryFile(dir=DIR, delete=False) as tmp:
            tmp.write(data)
        os.replace(tmp.name, path)
        print(name, len(data))
