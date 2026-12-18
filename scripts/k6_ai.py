"""Execute the existing offline K2 protocols in a fresh evidence directory."""
from pathlib import Path
import runpy
import sys
import k2_common as context

if not __debug__ or sys.argv[1:] not in ([x] for x in ("forecast","vision","rag","agents")):
    raise ValueError("Choose a supported offline evaluation")
context.OUT = context.BASE / "phase-k6" / "ai"
context.OUT.mkdir(exist_ok=True)
name = sys.argv.pop()
if (context.OUT / (name+".json")).exists():
    raise FileExistsError("Preserve previous results")
runpy.run_path(str(Path(__file__).with_name("k2_"+name+".py")), run_name="__main__")

