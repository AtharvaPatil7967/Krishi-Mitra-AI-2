# Farm database schema and migration

Migration `0004` follows `0003` and creates a dedicated PostgreSQL schema in the existing database.

| Relation | Purpose and constraints |
|---|---|
| `accounts` | UUID, case-insensitive unique username, versioned password digest, display name, language, optional state and district, revision and timestamps. The restricted application receives the profile projection and uses narrow auth routines. |
| `sessions` | Account foreign key, digest and expiry timestamp. The browser holds the original random token. |
| `profile` | Owner-filtered, security-barrier view. Writes are restricted to permitted profile fields and revision metadata. |
| `farms` | UUID and owner, name, optional coarse location, original decimal area/unit, generated square metres, archive flag and timestamps. |
| `plots` | UUID and composite owner/farm foreign key, name, decimal area, optional soil/irrigation/notes, archive flag and timestamps. |
| `cycles` | UUID and composite owner/plot foreign key, canonical crop, variety, sowing/expected/completion dates, reported stage, lifecycle, optional cultivated area/notes and revision timestamps. |

The stored area retains up to six decimal places in hectares, acres or square metres. Exact conversions are 10,000 m² per hectare and 4,046.8564224 m² per acre. Active plots are declared non-overlapping subdivisions. Their subtotal cannot exceed the farm's area. Area changes and plot/cycle writes serialize on the parent farm to protect that total and the current-cycle relationship. Active names are case-insensitively unique within their parent. The database also enforces declared unit and crop domains, chronology and one current cycle per plot. Cross-row area validation belongs to the application transaction.

Archive is terminal. Archive current cycles before plots and archive active plots before their farm. Completed seasons can remain associated with archived plots. The runtime lacks DELETE and DDL grants. An empty schema can be downgraded after writers are stopped. The downgrade takes exclusive locks and refuses to drop any populated farm or account table. Leave a populated database in place during incident triage and verify a private restore to an isolated database before any recovery cutover. For an authorized installation, verify the existing revision and protected backup, upgrade with the existing migration owner, and grant the bounded privileges to a separate loopback login using `grant_farm_runtime` from `deploy/farm_database.py`. Test its login and lack of direct credential-table access. The existing legacy database login is separate.

[Authentication and database permissions](FARM_AUTHENTICATION_AND_AUTHORIZATION.md) · [Privacy](FARM_DATA_PRIVACY.md)
