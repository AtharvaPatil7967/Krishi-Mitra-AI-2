# Windows dependency candidate

The preserved development environment is CPython 3.11.0. An installed 3.13.3 interpreter was used to resolve compatible x64 wheels. The final candidate uses a project-local managed CPython 3.13.18 installation. The Windows lock fixes 77 binary artifacts and their hashes. Soup Sieve is the deliberate dependency change from 2.10 to 4.0.0. The original requirements lock remains the historical environment definition.

PyPI's release-specific metadata associated CVE-2026-126190 with a 4.0.0 fix and CVE-2026-126191 and CVE-2026-126193 with 3.0.2 fixes. The 4.0.0 metadata requires Python >=3.11.5 and returned no vulnerability records. The candidate lock audit reported no findings for packages it could identify and skipped the two CPU-suffixed builds. npm audit returned zero advisories for the 110-package graph. These are dated lookup results. [Soup Sieve 2.10 metadata](https://pypi.org/pypi/soupsieve/2.10/json) · [Soup Sieve 4.0.0 metadata](https://pypi.org/pypi/soupsieve/4.0.0/json)

| Windows CPU wheel | SHA-256 matched to distributor index |
|---|---|
| torch 2.15.0+cpu, cp313 win_amd64 | 086f79c78c941b428410dc15f898ce2420a4580ae6983ea314692d71ce76c619 |
| torchvision 0.29.2+cpu, py3 win_amd64 | 84cb034b4ad99ccfda755270f6a7fff8a1c6694450e29880b99e4a60274e800b |

The verification script compares the pip install report with the hash for the exact wheel filename in each official CPU index. OSV returned no listed advisories for the two unsuffixed upstream versions at review. That mapping supplements the scanner and does not independently assess the native libraries embedded in the Windows binaries. Keep this residual supply-chain review open. Re-run the online checks before promotion. [PyTorch CPU index](https://download.pytorch.org/whl/cpu/torch/) · [torchvision CPU index](https://download.pytorch.org/whl/cpu/torchvision/) · [PyTorch advisories](https://github.com/pytorch/pytorch/security/advisories)

Use `python deploy/check_wheels.py .local/stage13-final/install.json` for repeat verification. The candidate regression and smoke results are in [staging verification](STAGING_VERIFICATION.md).


## K4 offline inventory · 17 December 2026

[Inventory generator](../scripts/k4_inventory.py) · [Local software inventory](../.local/evaluations/phase-k4/inventory.json). Python 3.13.18, PostgreSQL 16.16, Node v22.19.0 and npm 10.9.3 were observed. All 24 direct Python requirements were available. The environment contains 78 distributions. All 77 candidate wheel versions matched, with SHA-256 pins present. The 76-line development lock differs on Soup Sieve as documented above. pip check reported no broken requirements.

Eleven direct frontend declarations matched the lock root and installed versions. The lock contains 112 package entries, 51 checked on this platform. Six nested bundled dependencies of the optional oxide-wasm32-wasi package have no individual integrity field. Review the parent archive and bundled contents before a portable release. The offline npm top-level listing succeeded. Static build assets and model pointers are covered by the release inventory. This is a local component list, without a fresh binary provenance or vulnerability assessment. No downloads or upgrades occurred. Earlier advisory results are dated. Obtain separate approval for current advisory feeds, native library inspection, license review, registry integrity, clean offline installation and build signing.


## Phase K5 deployment supply chain

The [local inventory](../.local/evaluations/phase-k5/inventory.json) covers Python distributions, frontend lock entries, installed versions, local tool versions and model pointers. The [candidate](../.local/evaluations/phase-k5/candidate.json) includes a source digest, lock hashes and model runs. Refer to the [private source hashes](../.local/evaluations/phase-k5/sources.json) for file identity. The [Docker inventory](../.local/evaluations/phase-k5/docker.json) records the engine and Compose check. Required Linux image digests and their system-package inventories remain unresolved. This local inventory is partial. The older Soup Sieve development pin and six bundled frontend entries retain the qualifications above.

For a separately approved audit, resolve four signed base digests and verify platform, sources, SBOMs, image layers, distributions, native CPU libraries and bundled subcomponents. Use current advisories for the candidate dependency graph, installed OS and image packages. Retain the feed dates, scope, excluded identifiers and fixes. Review every license and data transfer before promotion. No hosted audit, registry pull or dependency update occurred.
