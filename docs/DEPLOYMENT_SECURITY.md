# Ingress, privacy and release rights

Local HTTP is limited to one trusted operator machine. The same-origin build avoids cross-origin credentials. Allowed host and origin are explicit. The offline evaluation directory is outside the package. The reserved API returns 501, development documentation is disabled, and no backup or model directory is mounted as web content. One worker owns sessions, rate limits and spend counters. Restart clears that state.

For actual staging, terminate TLS at an authenticated private ingress using a certificate whose chain and hostname the client verifies. Restrict direct backend access to that proxy. Strip client-supplied forwarding headers and allow only the known proxy address at Uvicorn. Preserve the validated public Host, redirect HTTP to HTTPS at ingress, and set HSTS only after the real HTTPS site works. Supply nosniff, Referrer-Policy, frame-ancestors and a reviewed CSP for the HTML response. The compiled HTML already supplies a restrictive meta CSP. My Farm uses a scoped HttpOnly session cookie. See [current controls](PRODUCTION_SECURITY_READINESS.md). [FastAPI HTTPS](https://fastapi.tiangolo.com/deployment/https/) · [Trusted proxy configuration](https://fastapi.tiangolo.com/advanced/behind-a-proxy/)

The application does not persist chat tokens, transcripts or leaf submissions. Weather acquisition sends coordinates and time/variable choices to Open-Meteo and saves a source snapshot locally. Keep request bodies, query strings and secrets out of ingress/diagnostic logs. PostgreSQL logs and backups need operator-only access and retention review. Windows ACLs on the rehearsal directory grant the operator, SYSTEM and Administrators access.

| Content | Current use and deployment restriction |
|---|---|
| Mandi archive | Preserve AGMARKNET, Manas Khandelwal and mirror attribution, pinned revision and GODL-India provenance. Current work uses only a private research copy. [Source record](HISTORICAL_SOURCE.json) |
| Weather | Attribute Open-Meteo and CC BY 4.0. Free hosted service is for bounded noncommercial use. Commercial/public operation needs separate terms and capacity review. [Terms](https://open-meteo.com/en/terms) |
| Vision | PlantVillage authors specify CC BY-SA 3.0 including trained algorithms; PlantDoc evaluation uses CC BY 4.0. Preserve attribution and share-alike obligations where applicable. Torchvision code and pretrained weights have separate provenance; review upstream dataset terms before redistribution. [Source records](DISEASE_SOURCES.json) · [Torchvision models](https://docs.pytorch.org/vision/stable/models.html) |
| Knowledge | Ten reviewed abstracts with article-level CC BY-SA permissions, source URLs and verification dates. Keep restricted government/publisher material link-only. Official scheme directory entries are curated factual references. [Editorial review](RAG_SOURCE_VERIFICATION.md) |
| Embeddings and packages | Pinned potion-base-8M is listed as MIT. Preserve model card, attribution, component license files and notices for each dependency before any wider distribution. A private wheel lock is not a license clearance for the full package. [Model card](https://huggingface.co/minishlab/potion-base-8M) |

External distribution and commercial release remain subject to review. The rehearsal does not retrain or download models on startup.

The candidate pip installation report contains 77 distribution records. 70 declare license files and 50 provide a license expression. All 110 non-root entries in the Node lock declare a license. Preserve the actual distribution notices and review bundled native code and pretrained assets independently before redistribution.
