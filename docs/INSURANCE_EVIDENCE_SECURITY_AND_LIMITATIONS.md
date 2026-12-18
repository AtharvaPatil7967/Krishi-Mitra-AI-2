# Evidence access, retention and limitations

Authenticated farm routes bind the local HttpOnly session to the PostgreSQL owner. All event, source and photo lookups are restricted to the selected crop cycle. Report creation and download require the existing same-origin mutation header and checked Origin. A download has attachment disposition and private no-store controls. Generated reports are assembled in memory. No report file is published by the application.

Damage events persist in the private database and its backups. Photos remain in the existing private observation store. Source archival can withdraw an item from future report generation. The current event API supports creation and review. Permanent erasure requires an authorized database and backup retention procedure. A previously downloaded report remains under the farmer's control, including any printed or copied versions.

The application collects no policy number, identity document, signature or location metadata from a device. Stored JPEG derivatives have metadata stripped by the existing upload pipeline. The checksum verifies those bytes. The date and cause are farmer reports, and insurance or administrative decisions require independent assessment. Evaluation accounts belong only in a disposable restore. The report generator has no evaluation fixture import, external submission or insurer integration.

