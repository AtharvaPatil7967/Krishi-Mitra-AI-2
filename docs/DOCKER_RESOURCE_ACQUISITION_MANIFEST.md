# K.5B bounded acquisition manifest

Recorded before fetching inputs. Target linux/amd64, glibc, CPython 3.13. Only the public packages and image coordinates below may be requested. No project upload. Resolve moving tags to digests on acquisition. Use one image pull or build at a time. Stop for review if C or D free space falls below 12 GiB. Current headroom is about 35.8 and 124.1 GiB respectively.

| Docker Official Image on docker.io/library | Purpose | Estimated compressed / disk allowance |
|---|---|---|
| postgres:16-bookworm | Isolated 16.x database and client | 180 / 550 MiB |
| python:3.13-bookworm | CPython and native OpenMP runtime for CPU libraries | 450 / 1,350 MiB |
| node:22-bookworm-slim | Locked frontend compilation | 75 / 300 MiB |
| nginx:stable-bookworm | Static assets and HTTPS reverse proxy | 95 / 300 MiB |

For unavailable distro tags, use the same major or stable official Debian variant after checking its installed libraries. Digests and exact download sizes are unknown until registry resolution. Reserve up to 15 GiB additional Docker cache and extracted layers. Public source references are recorded in [the bounded inventory](../.local/evaluations/phase-k5b/plan.json).

- Python versions come from [requirements.lock](../backend/requirements.lock), with the serving candidate's [Soup Sieve and setuptools pins](../deploy/windows-cp313.lock). Use PyPI and files.pythonhosted.org for binary wheels only, and download.pytorch.org CPU wheels for torch and torchvision. Use the xgboost-cpu distribution at the locked XGBoost version to avoid Linux CUDA dependencies. Include only necessary platform transitives confirmed by dependency metadata. Linux wheel hashes must be resolved independently of Windows wheels. Budget 1.5 GiB download and 5 GiB unpacked. 
- Use [package-lock.json](../frontend/package-lock.json) and registry.npmjs.org only. Restrict to compatible entries, verify lock integrity, avoid lifecycle scripts during acquisition. Budget 300 MiB transfer and 1 GiB extracted.
- Request public vulnerability identifiers and affected versions through public PyPI, npm or OSV advisory endpoints for these dependencies. Send only public package identifiers and versions. Allow 100 MiB metadata. No remote filesystem or image analysis. No weights, agricultural data, provider keys or cloud resources.



### Gateway security correction before final build

The first stable-bookworm digest delivered NGINX 1.28.0. The [upstream security notices](https://nginx.org/en/security_advisories.html) list affected request-body and TLS versions including this build. Resolve the official stable Debian trixie variant, targeting at least 1.30.9 on the stable branch. Inspect its actual version, user, curl and digest. Allow one additional 100 MiB compressed and 350 MiB local. Retain the first image for comparison only. Scan the Debian 13 inventory separately.


### Actual acquisition

The four initial pulls and one replacement gateway pull succeeded anonymously. [Exact resolved digests and image sizes](../.local/evaluations/phase-k5b/bases.json) include the replaced image. Initial pulls took 69.60 s PostgreSQL, 43.55 s NGINX bookworm, 16.61 s Node and 215.91 s CPython. The replacement gateway acquisition including version and user checks took 39.43 s. The initial unconfigured Docker credential helper was unavailable and fetched no layers. An empty temporary Docker configuration used the installed CLI plugins. Persistent registry credentials were unnecessary.

The 77 Linux wheel payloads totalled 532,923,938 bytes. The npm content cache contains 54 integrity-matched objects totalling 48,360,207 bytes. Their sum of 581,284,145 bytes excludes retries, HTTP framing, registry metadata, advisory data and image layers. Exact aggregate network transfer was not captured. The inventory represents verified local content. See the [component inventory](DEPENDENCY_SECURITY_INVENTORY.md) and [per-image shared and unique disk readings](../.local/evaluations/phase-k5b/df-final.txt).

All Python installation, frontend compilation, migration, application and synthetic testing ran offline. Public metadata requests were confined to acquiring dependencies and vulnerability information. The build inputs are local, subject to further independent provenance review. Test identities, model files, archived reference data and the original database were never supplied as registry inputs.
