# Private deployment artifact manifest

The native candidate assembled on 19 November 2026 is identified by run f832bc2a5d524592b765a68eb21b671c. Its private package/release.json records the SHA-256 digest of each file. The repository had no committed HEAD. The recorded content identifies the build inputs actually packaged; it is not a signed release tag.

| Item | Measured identity |
|---|---|
| Package format and content | v1; 224 hashed files, 42,576,077 bytes before runtime weather writes |
| Content-map SHA-256 | 979a6cb91d023cd68c709df7944b262801887e0f8c2433de0edb1bfdacc40226 |
| release.json SHA-256 | ce4836aeebe47a01f4b6fc26fe72f416dcaba1a79665e66645f99fb064d48db6 |
| Candidate Python / Node | CPython 3.13.18 x64 / v22.19.0 |
| Candidate wheel lock | f06d9a84e65765ef0ea984d6fedcd7ef7f8e14b9d420f4a79f9b33c2dece070c |
| Frontend lock | a8ec5da6d5eeb9de1a732cd944fbf3e666a844c524f7191ac051b05a629e8626 |
| Same-origin frontend entry | index-Ltk-xK8n.js; full file digest in release.json |
| Forecast registry | 20261117T194519Z-9cff0989 |
| Vision checkpoint | 20261118T050148Z-30a6a2cc |
| Embedding | minishlab/potion-base-8M revision bf8b056651a2c21b8d2565580b8569da283cab23 |
| Knowledge index | cb413254a96b1b85509cb7292ea1fe953c83839e7bab0c099c1fa9582086b856 |
| Schema / restored source | 0002 / backup be3055dd11f741e68138f78aa4a6f308 |
| Historical evaluation | 428148ff-d138-4509-9d0b-88e06e3af591 |

The serving directory includes Python application sources and reviewed JSON resources, compact forecast artifacts, CPU weights, tokenizer and embedding data, approved abstracts/metadata, attribution records and compiled frontend assets. PostgreSQL owns the independent restored data volume and FAISS mapping. The launcher checks the feature names, model pointers, file digests and retrieval against actual passage IDs. Raw training images, case transcripts, evaluation HTML, database dumps, .env files and Git metadata stay outside the package. A held-out research image is provided externally by the smoke test. The native wheel environment and PostgreSQL binaries are separate prerequisites.

The operator controls the manifest and package on the same machine. Before distribution, authenticate the manifest independently, make serving assets read-only to the service identity, preserve upstream notices and verify redistribution rights. [Deployment security](DEPLOYMENT_SECURITY.md)
