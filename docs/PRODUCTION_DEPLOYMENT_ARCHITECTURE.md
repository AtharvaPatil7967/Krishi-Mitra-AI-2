# Deployment preparation

The supported rehearsal is a single local process and a restricted PostgreSQL role. The UI is a same-origin Vite build. FAISS, tags, photos, evidence links and ledger rows persist in PostgreSQL. Read-only model manifests, approved texts and a pinned weather replay travel in the release. Keep dumps, logs, credentials, source datasets and evaluation snapshots outside the static root.

The [Compose design](../deploy/compose.readiness.yaml) is an isolated verification example. It requires explicitly provisioned local CPU and PostgreSQL 16 images and a pre-restored disposable Linux volume. Set the four required substitutions in a private launcher. Check the volume identity first. No ports are published. The application shares the database loopback namespace. Docker is unavailable on this host. YAML structure was checked locally. Engine validation, Linux wheel resolution, user IDs, writable paths, volume permissions and container startup are pending. Windows wheel locks cannot provision a Linux image.

A future private ingress requires separate authorization and changes to the loopback-only farm access policy. Terminate TLS at NGINX, validate the host, restrict upstream access, strip forwarded headers from clients, cap uploads, disable response caching for farm routes and omit query strings from logs. Require secure cookies and test proxy behavior before opening access. No external ingress is configured.

Proposed offline release pipeline — verify source inventory and approved dependency hashes, run typed build and disposable database tests, confirm negative gates and recovery, sign the immutable release independently, then require operator approval. Reject any changed contract, artifact, owner leak, unsupported promotion or failed restore. Retain the previous trusted package for rollback. CI and scheduled backups remain designs.

