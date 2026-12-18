# Rebuild the agricultural knowledge base

From the project root, use the locked backend environment and the existing local PostgreSQL configuration. A fresh machine needs network access for the first model and source acquisitions. The running search service reads local assets and PostgreSQL.

```powershell
.venv/Scripts/python.exe -m alembic -c backend/alembic.ini upgrade head
.venv/Scripts/python.exe scripts/acquire_embedding.py
.venv/Scripts/python.exe scripts/acquire_knowledge.py
.venv/Scripts/python.exe scripts/knowledge.py import
.venv/Scripts/python.exe scripts/evaluate_knowledge.py development
.venv/Scripts/python.exe scripts/evaluate_knowledge.py held-out
```

Acquisition checks the allowlisted article ID, public address, TLS hostname, status, media type and 2 MB limit. It pins the resolved address for each connection and rejects HTTP redirection. A 40-second socket timeout, 60-second download deadline and bounded retries limit the operation. Confirm access rules and rights again when updating the catalog. An optional `--resume` reuses this operator's local snapshots from the previous hour.

The collector checks the visible license and metadata grant, identity and author list before writing the abstract. A failed batch leaves the prior review manifest available. Each snapshot under `data/knowledge` contains `abstract.html` and `metadata.json`. The operator compares changed text, rights, study context, attribution and dates before updating any tracked approval pin. A changed pin is never accepted automatically. Published material stays available until replaced or disabled. Address a rights concern immediately with the disable command.

The parser reads strict UTF-8 text and HTML, strips executable or navigational elements, retains headings, and preserves labels and units in simple rectangular HTML tables. Complex or incomplete tables require manual review. The PDF reader handles up to 40 digital-text pages and preserves page numbers. Blank, encrypted or unreadable pages fail the document. PDF table layout and OCR require separate editorial checking. No public endpoint accepts files or URLs. Production sources in this release are HTML. PDF and text parsing were exercised with labelled test fixtures.

A section-bounded chunk targets 150 words with one sentence of overlap. Complete sentences can exceed the target. Offsets index Unicode characters in normalized section text. Document ID is derived from the official URL. Version identity covers text and reviewed metadata. Passage IDs additionally cover section ordinal and boundaries. An unchanged import preserves document, version, passage and index identity.

```powershell
.venv/Scripts/python.exe scripts/knowledge.py rebuild
.venv/Scripts/python.exe scripts/knowledge.py disable 2376
.venv/Scripts/python.exe scripts/knowledge.py enable 2376
```

The last two commands are administrative examples. Disable withdraws that article and rebuilds the published index in one transaction. The `delete ARTICLE` operation also removes the article's SQL versions and passages and leaves a disabled tombstone. Routine imports respect the tombstone. Enable rechecks the approved source before restoration. Source audit metadata, local acquisition snapshots and backups have separate retention lifetimes. An operator handling an erasure request must inspect those copies as well.

Rollback and corruption tests use the isolated test database. Keep the production model assets, local snapshots, database password and generated index out of Git. The PostgreSQL backup contains the active FAISS bytes and the position map.

## Phase D Part 1 private candidate intake

The production import remains pinned to the original abstracts. For a separate operator review, put locally supplied legal source files and a version 1 JSON manifest in a protected review directory, and build a private candidate under `.local/evaluations`. The tool uses no remote fetch or database publication.

```powershell
.local/stage13-final/Scripts/python.exe scripts/stage_knowledge_candidate.py <review-manifest> .local/evaluations/<unused-candidate-folder>
```

Each source supplies an explicit approval, reviewer/date, publisher, original source URL, publication and retrieval dates, immutable source version, extraction kind, file hash, crop, topic, geography, reviewed English language, document-specific license/attribution, and separate access and retention evidence. Supported kinds are digital PDF, HTML, plain text, Markdown headings/paragraphs and sectioned JSON. Unreadable PDF pages or a complex HTML table require review. OCR is a distinct editorial branch and is not part of this automated path. Script checks complement the declared language review.

The candidate checks the file checksum and bounds before parsing, rejects instruction-like content and escapes from the review directory, and compares normalized text and token-trigram overlap to the approved corpus and other candidate files. A candidate contains stable URL-derived document identities, content-bound version and chunk identities, section/page locations, offsets, source approvals, and a paired FAISS artifact and position map. Failures are recorded privately. No production index mutation is available through this command.
