# Phase C Part 3 test report

The isolated candidate restores the trusted 0002 archive and exercises additive 0003 upgrade, downgrade and re-upgrade using the migration identity. The published technical rehearsal starts with an empty official schema. The populated workflow runs only in its separate synthetic regression database.

The end-to-end synthetic regression checks missing approval and forbidden roles, receipt hash failure, quarantine and unapproved identities, idempotent receipt repeats and identical observations, staged rows hidden from runtime, failed publication batches, actual database-backed API success, later linked revisions, freshness and source attribution, and revocation. The backup role dumps the populated synthetic database, and a separate restore verifies both revisions and live-view visibility with privileges reapplied. No synthetic records are added to the historical archive or release rehearsal database.

A synthetic browser response exercises published-price rendering, attribution and an additional axe checkpoint. A genuine pending-backend check verifies the unavailable farmer state. On the first run, the archive recovery test's status locator matched both archive and latest-price announcements. The test now scopes the assertion to the archive loading status while retaining its race and result assertions.

The final CPython 3.13.18 rehearsal `df2edcc47c8244969a21f4d96320b1b6` passed and both services stopped cleanly.

| Suite | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: |
| Full backend | 254 | 0 | 0 |
| Development Edge | 32 | 0 | 0 |
| Compiled Edge | 32 | 0 | 0 |
| Original private evaluation | 3 | 0 | 0 |
| Derived private evaluation | 4 | 0 | 0 |
| Official mandi monitoring | 4 | 0 | 0 |

Each farmer mode passed 15 axe states including synthetic published data. TypeScript and the production build passed. Python and Node dependency checks, OpenAPI comparison across 23 paths with the original 22 unchanged, 120 forecast artifact round-trips and 20 historical series/horizon checks, active vision checkpoint, FAISS preflight, Git ignore and sensitive-file scans passed. The release manifest verified 225 files. The trusted historical backup digest and restored 35,479-row inventory matched their baseline. The credential comparison found zero literal matches among 616 Git candidates, built assets, package files and targeted logs.
