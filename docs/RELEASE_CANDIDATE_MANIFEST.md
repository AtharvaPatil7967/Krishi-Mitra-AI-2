# Local candidate manifest · km-ai-2.0-k6-rc1

Protected project-relative directory `.local/evaluations/phase-k6`. The archive is `km-ai-2.0-k6-rc1.zip`. Adjacent release.json contains its independent SHA-256, byte length, counts and evidence references. The digest is intentionally outside the ZIP. Inside it, deploy/k6-manifest.json inventories each selected source entry, Linux lock, artifact checksums, model identifiers, image IDs and exact web asset digests.

|Dependency|Immutable identity|
|---|---|
|K.5C API release manifest|2881aa0daa0e31c32cc947dcb45b705c191215d7179390e2c9097739dd402065|
|Linux CPU API|sha256:3324eaadc0c92dd7f289aeda845048cc5c5fec876c3b61abb0ef2481b66a790f|
|PostgreSQL|sha256:0ee2e8f80017993291eb202704e71e5452fadf6b6d7e044dcb793b77e7c14557|
|RC1 web|sha256:c7b91f8c5da0d08324cf78b7c3e65b12f7bcd5447cd56678bc1bb2c09e68f345|
|Rollback gateway|sha256:ca0ab5c232ced587f992d843538291cb259032423fab9a1040cc360955677bf3|
|Forecast registry|42577281d56a2e9429811460495d205a14c9a237bf7c984a3c38e59875c00b1f|
|Vision|5664a34d2343322d0d28f95ce938c86f358a0b97094fc293d71bcaee720fc7b7|
|FAISS|b5549ba179f0a7a680a242c2b7c9d1b7d1ae8c01895ece674574a96279eadd85|

Contains application and test sources, approved metadata, technical reports and aggregate comparisons, migration history through 0008, npm and Python locks, Dockerfiles, Compose, NGINX, environment templates, health and startup checks, deployment and backup tooling. Excludes private evaluation folders, image files, database dumps, actual datasets, keys, runtime configuration, model weights and participant material. Original release volumes, wheelhouse, encrypted backups and private run manifests are independently required. Source handover alone cannot provision another machine. Reproduce in the authorized workstation environment using [operator instructions](FINAL_OPERATOR_GUIDE.md).
