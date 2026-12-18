"""Read-only Stage 1 ignore/fresh-data checks. Run from any working directory."""
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[1]
ignored = [".env", "backend/.env", "frontend/.env", ".venv/pyvenv.cfg", "frontend/node_modules/react/package.json", "frontend/dist/index.html", "data/raw/check.csv", "data/processed/check.parquet", "data/knowledge/check.pdf", "models/check.pt", "frontend/test-results/check.png"]
retained = [".env.example", "frontend/.env.example", "data/raw/.gitkeep", "data/processed/.gitkeep", "data/knowledge/.gitkeep", "models/.gitkeep", "backend/requirements.lock", "frontend/package-lock.json"]
for name, expected in [(p, 0) for p in ignored] + [(p, 1) for p in retained]:
    result = subprocess.run(["git", "check-ignore", "--quiet", name], cwd=root)
    assert result.returncode == expected, f"Unexpected ignore result: {name} ({result.returncode})"
model_paths=[p.relative_to(root).as_posix() for p in (root/'models').rglob('*') if p.is_file() and p.name!='.gitkeep']
if model_paths:
    result=subprocess.run(['git','check-ignore','-z','--stdin'],cwd=root,input=('\0'.join(model_paths)+'\0').encode(),capture_output=True)
    assert result.returncode==0 and len(result.stdout.rstrip(b'\0').split(b'\0'))==len(model_paths),'A model artifact is not ignored'
assert subprocess.check_output(["git", "branch", "--show-current"], cwd=root, text=True).strip() == "main"
print(f"PASS: {len(ignored)} ignored paths, {len(retained)} retained paths; model artifacts ignored; data may contain newly acquired ignored records; branch main.")
