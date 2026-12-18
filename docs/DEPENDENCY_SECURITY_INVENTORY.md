# K.5B component inventory

[Bounded acquisition](DOCKER_RESOURCE_ACQUISITION_MANIFEST.md) · [Local dependency and integrity list](../.local/evaluations/phase-k5b/plan.json) · [Actual Python wheels](../.local/evaluations/phase-k5b/resolved.json) · [Linux installed versions](../.local/evaluations/phase-k5b/linux-installed.json) · [Image digests](../.local/evaluations/phase-k5b/bases.json)

Five official image references were acquired. The older gateway was replaced before the integrated rehearsal. All entries below use linux/amd64. Sizes are Docker inspect values and include shared layers. They are unsuitable for computing bytes transferred over the network.

| Image | Reported bytes | Role |
|---|---:|---|
| postgres:16-bookworm | 674,051,514 | Private PostgreSQL 16.16 database |
| python:3.13-bookworm | 1,477,624,365 | CPU backend and migration runner |
| node:22-bookworm-slim | 326,109,327 | Compilation stage only |
| nginx:stable-bookworm | 279,356,065 | Initial 1.28.0 base, superseded |
| nginx:stable-trixie | 250,692,359 | Final NGINX 1.30.9 gateway |

The [backend image](../.local/evaluations/phase-k5b/api-image.json) includes 77 locked wheels plus pip. No CUDA runtime was requested. XGBoost uses the CPU distribution at 3.2.0, PyTorch 2.15.0+cpu and torchvision 0.29.2+cpu use the official CPU index. Soup Sieve 4.0 and setuptools 84.2.1 follow the serving candidate. The Windows package hashes remain unchanged. Linux hashes are recorded in the [offline lock](../.local/build-inputs/k5b/wheelhouse/linux-cpu.lock). The acquisition script reads registry metadata, checks filename, ABI, architecture and SHA-256, and the image installation repeats hash validation without network access. The final image passed pip check.

The frontend lock has 112 entries including platform-specific and nested packages. The Linux build installed 48 packages using the existing lock. All 54 cached content objects matched SHA-512 integrity entries. A cache object count can differ from an installation count, including optional platform packages. Six bundled components lack individual integrity metadata. The [gateway](../.local/evaluations/phase-k5b/web-image.json) receives the compiled output only. No npm credentials or local npm user configuration were mounted.

The local OS inventories record source package names and versions for [Python](../.local/evaluations/phase-k5b/system-python.tsv), [PostgreSQL](../.local/evaluations/phase-k5b/system-postgres.tsv), [Node](../.local/evaluations/phase-k5b/system-node.tsv), [old gateway](../.local/evaluations/phase-k5b/system-nginx.tsv) and [final gateway](../.local/evaluations/phase-k5b/system-trixie.tsv). This is a component inventory. It does not independently attest upstream builds, every bundled shared library, base signatures or model licensing.

