# Enhancement Phase F Part 1 execution report

16 December 2026 · Trusted local development

## Starting state and delivery

The repository already had the scoped local research assistant, 23 OpenAPI paths and a reported 370 passing test executions. There was no reusable farmer authentication or persistent farm model. The original loopback PostgreSQL development database was on revision `0003`. Its 35,479 historical observations, ordered record hash and empty official publication view matched the starting records. The pinned 20-passage FAISS snapshot and research-only vision checkpoint matched their recorded fingerprints. The worktree had no committed project baseline. Changes were made in place with the existing FastAPI, React, Alembic and PostgreSQL components.

My Farm adds registration, sign-in, sign-out, expiring opaque sessions, owner-protected profile editing, and farm, plot and crop-cycle management. The onboarding saves each step to the server and includes Back, an optional season and a review of saved records. The dashboard shows actual recorded counts, areas, sowing dates and farmer-reported stages, with current and completed cycles. The loopback UI fits mobile widths, provides labeled inputs and save feedback, and respects reduced motion. [UI behavior](FARM_UI_UX_IMPLEMENTATION.md)

Concurrent active plot areas are validated as non-overlapping subdivisions. Each plot accepts one planned or active cycle at a time. Previous seasons are retained. The five supported crop identifiers are tomato, potato, onion, cabbage and brinjal. Crop age is calculated from the calendar date in India and recorded sowing date. The server preserves decimal units and uses revisions to reject stale changes. [API](FARM_STATE_API_CONTRACTS.md) · [Schema](FARM_DATABASE_SCHEMA.md)

## Migration, ownership and integrity

Verified a protected 155-file backup and restored it privately. The disposable run upgraded `0003` to `0004`, downgraded the empty farm schema and re-upgraded. On the original database at `127.0.0.1:55432`, the authorized additive migration completed and the restricted login passed direct verification. Every farm table was empty on the original database after migration. Its prior application roles, archive and publication records passed comparison. The generated runtime credential stays in the ignored local environment file. Its Windows ACL now limits access to the operator, local administrators and SYSTEM.

The new schema uses composite owner/parent foreign keys, a security-barrier profile view and forced row-level policies on farms, plots and cycles. The application derives the database owner from a session digest bound to the current transaction. The restricted login cannot directly read password or session tables, delete farm rows or create objects in the farm schema. The populated downgrade refused to drop records. Two synthetic owners passed checks for guessed and cross-account IDs, parent tampering, unauthorized reads and writes, pooled connections and private context. Session rotation, expiry, logout, CSRF and local rate limits were exercised. [Authentication](FARM_AUTHENTICATION_AND_AUTHORIZATION.md)

`OwnedFarmContext` returns the selected hierarchy, derived measurements and declared provenance to the authorized owner. The assistant still uses turn-scoped research inputs. It has no tool for automatic farm reads, and personal farm records are outside hosted-provider payloads, public evaluations and exports. [Context architecture](FARM_STATE_ARCHITECTURE.md) · [Privacy](FARM_DATA_PRIVACY.md)

The historical archive still has 35,479 records with ordered hash MD5 `6ef06048a74737cec0942db073f1e28f`. FAISS artifact SHA-256 `b5549ba179f0a7a680a242c2b7c9d1b7d1ae8c01895ece674574a96279eadd85` and vision weights SHA-256 `5664a34d2343322d0d28f95ce938c86f358a0b97094fc293d71bcaee720fc7b7` match baseline. The published-only view has zero rows. Forecasting stays on historical replay, the vision checkpoint stays research-only, and hosted inference stays disabled.

## Verification

| Suite | Passed |
|---|---:|
| Backend, including five new farm tests | 274 |
| Development browser | 37 |
| Compiled browser | 37 |
| Private operator runs including this phase | 37 |
| **Total** | **385** |

The 370-execution baseline is preserved. This phase added five backend executions, one browser execution per build, and eight executions on the new derived operator report, including seven inherited checks. The Playwright farm flow checked 360 CSS pixels, keyboard focus, axe WCAG A/AA rules and reduced motion. The existing dashboard layout and keyboard regression included the added My Farm entry. The private operator snapshot contains only aggregate evidence and remains in the protected local evaluation directory (run `03da60ae-593d-4172-9880-617fc3241356`).

The production build and TypeScript check passed. The exact 232-file rehearsal package passed manifest and restart checks, database role checks and workflow smoke. All 23 original OpenAPI paths and 54 original schema components match the earlier verified package. Fifteen farm paths were added. Candidate-file and actual-credential checks found zero exposures.

The initial TypeScript check flagged the missing canonical plot-area field in the browser type, and the initial OpenAPI build found a schema-name collision with the assistant's existing turn context. The corrected plot type and distinct `OwnedFarmContext` built successfully. The first full regression encountered a missing SQL helper import in the legacy publication fixture setup. The corrected backend suite passed. The next rehearsal found three browser test assumptions. The crop dropdown needed an accessible-role locator, and the existing card count and forward tab sequence needed to include My Farm. The corrected browser suites passed. The first two local migration attempts stopped at Windows ACL setup or validation before running DDL. The final run applied the file ACL and migration successfully. The post-migration FAISS check initially compared different digests. The corrected check verified both raw artifact SHA-256 and the registered index-plus-mapping fingerprint. The password-heavy backend test emitted a 20-second diagnostic stack trace at the runner's diagnostic threshold and then passed.

## Measured resources

Five sequential round trips per row used a single-account, five-farm disposable PostgreSQL 16 workload on the Windows 11 Intel i5-12500H host. Four workers shared one HTTP client for eight concurrent dashboard reads.

| Request | Median | Maximum |
|---|---:|---:|
| Login | 3378.54 ms | 3582.78 ms |
| Farm list | 8.74 ms | 11.68 ms |
| Create farm | 13.24 ms | 22.06 ms |
| Create plot | 13.49 ms | 24.93 ms |
| Get crop cycle | 9.16 ms | 10.83 ms |
| Load dashboard overview | 13.44 ms | 16.49 ms |

All eight concurrent dashboard reads succeeded in 12.20–113.72 ms. API startup and restart were 12.20 s and 9.78 s. The process peaked at 512,733,184 bytes (489.0 MiB). The PostgreSQL postmaster peaked at 24,793,088 bytes (23.6 MiB), excluding its worker processes. Configuration used 128MB of shared buffers and 4MB work memory. Compiled assets totaled 324,547 uncompressed bytes, 15,619 more than the previous baseline (5.1%). The dashboard waits for the server overview and then loads plot and cycle lists when selected. Login spent about 3.38 seconds on this host with the configured password hashing. The existing 46.4 ms scoped assistant sample measures a separate application workload.

## Readiness

Phase F Part 1 provides a tested local foundation for a separately authorized Phase F Part 2 design. Farm/plot/crop-cycle IDs can anchor farmer-entered ledger records. No financial implementation was started. Independent field usability, Hindi and Marathi product localization, wider assistive-technology coverage, account recovery, production abuse controls and data-rights workflows are pending. Controlled staging and public deployment remain blocked. [Hardware measurements](HARDWARE_RESOURCE_BUDGET.md) · [Remaining implementation](KRISHI_MITRA_AI_2_MASTER_ROADMAP.md)
