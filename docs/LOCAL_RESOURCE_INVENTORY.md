# Local resource inventory · K.6 opening snapshot

## L.0.3 recovery checkpoint · 18 December 2026, 17:20 IST

The four unattached volumes were km5b450535ca39e6-pg, km5cddb1b86ee663-pg, km5cpa8ce2a868ceb-pg and km663d99d08f41b-pg. Recovery included all four, the four project databases and the shared assets. All twelve original containers were stopped at handoff.

[Maintenance dashboard](../.local/evaluations/1c8bdef2-c028-4674-bb8a-b427351b391e/dashboard.html) · Earlier entries below are historical.

## L.0.3 · 18 December 2026 IST

Docker Desktop 4.103.0.249122 · Linux engine 29.10.2 · WSL 2 kernel 6.6.87.2. Each row covers gateway, API and database containers.

|Compose project|Preflight state|
|---|---|
|km60648e29c98f6|3 running, healthy|
|km5cpe727a112921e|3 running, healthy|
|km5b4fcb9e87f317|3 running, healthy|
|km5cbf064a653194|3 exited, last health unhealthy. Leave stopped.|

14 images, 59 distinct layers, nine named volumes (five attached), 107 build cache entries. Private evidence in `.local/evaluations/l03-move` includes container IDs, projects, mount destinations, image identities, layers, volume names and labels. No restart or move.

### Earlier K.6 inventory

Logical sizes in bytes unless noted. Directory counts are readable regular-file totals, may overlap and do not account for hard links. The protected phase-k6 directory retains drives.json, vhd.json, sizes.json, docker.txt, containers.txt, volumes.txt, images.txt and projects.json.

|Resource|Measured footprint|Classification and handling|
|---|---:|---|
|Docker virtual disks|21,797,797,888 combined|Required active resource, Desktop managed|
|13 images / 9 containers|8.302 GB / 86.02 kB writable|Six healthy and three stopped, active and rollback|
|Seven named volumes|719.2 MB|Four active, three retained recovery resources|
|102 build cache entries|12.21 GB|Reproducible cache with unknown shared ownership, retain|
|C npm / pip caches|6,641,107,259 / 4,618,634,838|Reproducible caches, other applications may use them|
|C Temp|188,445,600|Unknown ownership, no changes|
|D work / Builds / Temp|16,483,366 / 16,319,788 / 163,578|Workspace, reproducible inputs and scratch. D npm/pip had no measured files at entry|
|D stage13-final / stage13-python|1,866,987,885 / 1,864,260,758|Active runtime and rollback/tooling environment|
|D stage11-audit|52,677,362|Potentially obsolete, retain for audit|
|Build inputs including prior wheelhouse and npm cache|1,113,896,005 including 532,931,433 and 48,397,830|Required for offline reproduction|
|Frontend node_modules / dist|117,213,086 / 591,506|Reproducible dependencies and build|
|Models / data|42,047,787 / 275,120,756|Required research resources, restricted distribution|
|Native staging copies|12,302,338,793|Rollback and research evidence, inventory before any retirement|
|Evaluations / encrypted archive subset|659,989,222 / 143,631,029|Required research and rollback evidence|
|Backups / original PostgreSQL data|278,895,316 / 144,274,497|Required rollback and active resources|

Each opening Compose project has API, gateway and database containers. km5b4fcb9e87f317 and km5cpe727a112921e were running. km5cbf064a653194 was stopped. Each has a project-pg volume. Additional rollback volumes are km5b450535ca39e6-pg, km5cddb1b86ee663-pg and km5cpa8ce2a868ceb-pg. km5c-assets-2881aa0daa0e31c3 is the sealed package.

Image inventory includes K5B API and web d2823dd67892, K5C local API and web, patched API, web and database, postgres 16-bookworm, nginx stable-bookworm and stable-trixie, node 22-bookworm-slim and Python 3.13 bookworm full and slim. All named projects and volumes match Krishi Mitra. Base image and cache exclusivity is unknown. Re-inventory the new K.6 projects, gateway and volumes before any move.

## Closing additions

K.6 added km-k6-web:rc1, the healthy three-service project km60648e29c98f6 and its active volume km60648e29c98f6-pg. The recovery volume km663d99d08f41b-pg remains as a rollback resource. Closing totals were 14 images (8.304 GB), 12 containers (114.7 kB), nine volumes (944.5 MB) and 107 cache entries (12.21 GB). The protected final-containers.txt and final-volumes.txt retain the inventory.

## L.0 inventory · 18 December 2026

Protected phase-l0 evidence includes images.txt, layers.txt, ids.txt, containers.txt, volumes.txt, projects.json, build-cache.txt, disk.txt, hardware.json, sizes.json and closing.json. Docker Desktop 4.103.0.249122 used Linux engine 29.10.2 on WSL 2. Four Compose projects, each with API, gateway and database, matched the earlier K.5B, K.5C and K.6 inventory. Three projects running, unpatched km5cbf064a653194 stopped. None of the named projects or volumes appeared unrelated. Shared base images, caches and the stopped Ubuntu distribution have independent ownership risks.

|Opening category|Measured footprint|Treatment|
|---|---:|---|
|Docker data / main disks|21,923,627,008 / 109,051,904 bytes|Active shared system resources|
|Ubuntu WSL 2 stopped disk|9,694,085,120 bytes|Unknown workload, excluded from operations|
|Docker images|14 images, 59 distinct layer digests, 8.304 GB aggregate|Active and rollback. Shared layers preclude additive recovery estimates|
|Containers and volumes|12 containers, 114.7 kB writable, 9 volumes, 944.5 MB|Active and rollback. Nine running containers, three stopped. All preserved|
|Builder cache|107 entries, 12.21 GB, 6.143 GB flagged reclaimable|Reproducible in principle, shared use unknown. Retain|
|Windows pip / npm|4,618,634,838 / 6,641,107,259 bytes|Per-user shared caches. No authority to discard|
|Windows Temp / Matplotlib|188,515,126 / 261,130 bytes|Unknown owners and user cache. Retain|
|User default Torch / Hugging Face|No standard cache directories found|No assumption about custom paths|
|D work tree / Builds / Temp|20,859,509 / 16,911,893 / 3,941,653 bytes|Build and temporary resources within the total|
|D npm / pip / Torch / Hugging Face|5,963 / 0 / 0 / 0 bytes|Reproducible project caches|
|.venv / stage13-final|1,898,639,754 / 1,866,987,885 bytes|Development and active verified Python environments|
|stage13-python / stage11-audit|1,864,260,758 / 52,677,362 bytes|Rollback tooling and potentially obsolete audit environment|
|Frontend dependencies / build|117,213,086 / 591,955 bytes|Reproducible dependencies and static assets|
|Models / datasets|42,047,787 / 275,120,756 bytes|Required research artifacts|
|Build inputs|1,113,896,005 bytes|Offline reproduction. Includes K.5B wheelhouse 532,931,433 and npm 48,397,830 bytes|
|Evaluations / staging|866,321,566 / 12,594,055,949 bytes|Research and rollback evidence, including prior native packages|
|Original DB / base backups|144,274,497 / 278,895,316 bytes|Active and rollback|
|Ten encrypted archives|478,783,945 bytes|Required recovery evidence, already counted in staging/evaluation trees|
|K.6 source ZIP|1,706,252 bytes|Required sealed release, included in evaluations|

The two Windows package caches account for at most about 10.49 GiB of logical content. Actual reclaimable disk space and offline-only dependencies of other projects remain unknown. No deletion recommendation is made. Review package ownership, pinned local sources and each consuming project's offline rebuild before any separately approved cleanup. Available builder estimates are internal to Docker and do not imply equivalent Windows space recovery. Closing encrypted archive bytes increased with the isolated regression rehearsal. One filesystem entry was skipped in the general encrypted-file walk. The opening verification independently authenticated all ten identified archives.
