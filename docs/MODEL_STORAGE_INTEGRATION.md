# Private model storage · DEP.2

Target bucket krishi-mitra-models remains unprovisioned. No model upload was authorized. [Private bucket behavior](https://supabase.com/docs/guides/storage/buckets/fundamentals) requires explicit access. Disable public access and audit storage.objects policies for grants applying to all buckets. Deny list, read, write, update and delete to browser roles. Do not create public links. Keep the operator credential out of Render, Vercel and Git.

## Offline review

Run python deploy/dep2_storage.py without arguments to generate a per-file JSON inventory with byte count, path, SHA-256 and category. It reads only the 132 entries in the [release manifest](../deploy/managed-models.sha256). The largest individual artifact is the 30,236,760-byte embedding file. The proposed 32 MiB per-file ceiling fits the checked inventory. Actual provider limits and quota are unverified.

|Class|Files|Bytes|Admission|
|---|---:|---:|---|
|Forecast model candidates|121|3,262,291|Review derivative and training provenance|
|Forecast registry and historical data snapshots|6|3,976,215|Separate data and model approvals required|
|Research vision weights, metadata and pointer|3|3,888,855|Research only, review attribution and share-alike obligations|
|Model2Vec and tokenizer|2|30,920,426|Preserve MIT notice and model card|
|Total|132|42,047,787|All held locally|

The 20,525-byte FAISS index is part of the database, outside the 132-file count. It requires its pinned embedding revision and ordered chunk identities. Preprocessing source remains in backend/app. Exclude all training sets, user media, environment files, private records, backups and experiment outputs. Review the [license inventory](FINAL_SOURCE_AND_LICENSE_INVENTORY.md) for AGMARKNET mirror permissions, PlantVillage, ImageNet weights and attribution. File integrity does not authorize redistribution.

## Synthetic-only storage acceptance

Check project identity and Free capacity first. Prefer creating the private bucket in the authenticated dashboard with no public policies. The operator probe supports legacy service-role and anon JWTs only if already enabled. Do not enable legacy keys just for the probe. Use a short-lived isolated operator process and the environment names in .env.example. Never supply secrets as arguments. Check the project reference against the dashboard and keep broad service credentials away from all other processes.

    python deploy/dep2_storage.py --probe <confirmed-project-ref>

The optional --create-and-probe mode attempts creation only for a missing bucket. It will not repair a public bucket. The probe writes one random 64-byte object under checks/ with upsert disabled, reads it back, compares bytes and rejects anonymous success. Keep the canary as evidence. Transport mocks covered create, privacy refusal, wrong identity, altered payload, anonymous access and service errors. Confirm real policy behavior separately using known valid anonymous and signed-in clients. The probe cannot establish the absence of every permissive policy.

## Later release integration

After separate written authorization for the exact inventory and cost, use immutable version prefixes, never overwrite objects, verify each uploaded byte count and SHA-256 through an independent authenticated download, and check anonymous denial. Use a narrowly scoped read-only service identity to stage the approved release in a fresh private directory before Render startup. Verify the complete manifest before switching releases. deploy/render_start.py requires the local models tree and fails closed if incomplete. No production downloader or actual model uploader is enabled.
