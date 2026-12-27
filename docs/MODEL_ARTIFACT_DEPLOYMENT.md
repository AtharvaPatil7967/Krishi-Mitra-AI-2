# Model artifact deployment · DEP.1

The [SHA-256 inventory](../deploy/managed-models.sha256) contains relative paths and digests for 132 files. No model payloads are included. The managed launcher verifies these bytes before loading. Keep exact filenames, preprocessing code and release metadata together.

|Group|Measured bytes|Policy|
|---|---:|---|
|Vision pointer, metadata and MobileNet V3 Small checkpoint|3,888,855|Research only. The 3,858,583-byte weights file has SHA-256 5664a34d2343322d0d28f95ce938c86f358a0b97094fc293d71bcaee720fc7b7. No field diagnostic claims.|
|Forecast pointer, registry and 125 checked files|7,238,506|Includes JSON snapshots, preprocessing and CatBoost files. Registry SHA-256 42577281d56a2e9429811460495d205a14c9a237bf7c984a3c38e59875c00b1f. Historical replay only.|
|Model2Vec weights and tokenizer|30,920,426|Pinned in backend/app/knowledge/embedding.py. Review attribution and redistribution terms before transfer.|
|FAISS flat inner-product index|20,525|PostgreSQL knowledge_index, 20 vectors of dimension 256. Preserve ordered chunk IDs and model revision. Raw SHA-256 b5549ba179f0a7a680a242c2b7c9d1b7d1ae8c01895ece674574a96279eadd85.|

Keep code and checksum metadata in Git. No LFS allocation is justified yet. If approved later, place licensed immutable releases in private Supabase Storage. Use scoped backend-only access, verify checksums before loading, stage the exact models tree for each fresh instance and retain the previous release for rollback. Plan for ephemeral filesystems. No artifact downloader or upload is enabled. Source alone deliberately fails managed startup until the approved files and CA exist. Exclude training data, private photographs and unapproved market observations from delivery.
