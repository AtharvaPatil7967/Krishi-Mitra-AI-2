# L.0 · Local AI development workspace

Run PowerShell 7 in the existing Project directory. For initial setup use `& ./deploy/l0_workspace.ps1`. For each new shell use `. ./deploy/use-d-work.ps1`. These commands do not set persistent Windows environment variables. The initializer rejects redirected work directories. The project uses existing D folders to avoid a second copy of each cache.

```text
D:\Refine_Krishi_mitra_ai\Krishi_Mitra_Work
├─ DockerStorage                   empty, reserved pending approval
├─ DockerData                      pre-existing empty folder, retained
├─ datasets
│  ├─ raw
│  ├─ processed
│  ├─ field_validation
│  └─ manifests                    l0-existing.json, dataset.template.json
├─ models                          l0-existing.json, model.template.json
│  ├─ vision
│  ├─ forecasting
│  ├─ embeddings
│  └─ llm
├─ experiments                     experiment.template.json
│  ├─ vision
│  ├─ forecasting
│  ├─ rag
│  └─ agentic_ai
├─ PipCache, NpmCache, HuggingFace, Torch
├─ Cache                           Matplotlib, uv, numba, triton, torchinductor, sklearn
├─ Temp, Builds, checkpoints
└─ backups, logs, reports
```

Python and Node scratch files use Temp. pip, npm, npm logs, Hugging Face Hub and Datasets, Torch, Matplotlib, joblib, XDG and optional tool caches derive from this root. Merely setting these paths does not install a runtime or authorize acquisition. Subprocesses must inherit this shell. Avoid login tokens in cache directories. Leave protected study, photo, financial and backup material inside its existing access-controlled locations. Empty future directories are organizational placeholders and have no clearance for sensitive data.

The working tree remains at Project. Existing data and model pointers resolve there. Database backups, disposable runs, wheelhouses and evaluations remain under Project/.local. Docker Desktop continues to manage its own data disk. No junctions or links alias these paths.

Use `& .local/stage13-final/Scripts/python.exe deploy/l0_manifests.py` to recheck the opening inventories. Changed contents cause refusal to overwrite the existing version. Preserve the old inventory and issue a new version after review. See [dataset controls](DATASET_STORAGE_AND_PROVENANCE_POLICY.md), [model controls](MODEL_STORAGE_AND_VERSIONING_POLICY.md) and [capacity checks](STORAGE_MONITORING_RUNBOOK.md).
