# Crop photo security and privacy

An authenticated cycle owner can upload JPEG, PNG or WebP up to 5 MiB. The existing guarded decoder checks actual format, image state and dimensions from 32 through 4096 pixels per side and at most 12 megapixels, rejects unsafe images and applies EXIF orientation. Phase H re-encodes a maximum 1280 px, maximum 1 MiB JPEG derivative without original metadata. The original bytes and filename are transient inputs. The durable row stores the derivative in PostgreSQL under forced owner row-level security and a 20 MiB owner photo quota.

The authorized API validates the parent relationship and session before serving a private no-store response with a generated filename. The UI fetches with the owner session, uses in-memory blob URLs for comparison and revokes them when hidden, replaced or closed. An archive removes image retrieval from the owner API while retaining the derivative in the private record. Resolved photo content and identifying file names are absent from the operator report.

Before a wider deployment, any real use needs a defined retention period, owner deletion or account closure procedure, backup expiration and deletion verification. There is no periodic purge or external upload service in the local Phase H scope.
