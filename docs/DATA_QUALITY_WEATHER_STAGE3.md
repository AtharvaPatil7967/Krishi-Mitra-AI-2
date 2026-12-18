# Stored weather quality

Measured from existing PostgreSQL snapshots. No acquisition performed.

| Snapshot | Points | Valid start | Valid end |
|---|---|---|---|
| 8eef44dc-b74d-55fc-805f-d8079c90274b | 24 | 2026-11-15 00:00:00+00:00 | 2026-11-15 23:00:00+00:00 |
| 1460ebc1-2281-537d-b756-5f2f7ca04127 | 48 | 2026-10-01 00:00:00+00:00 | 2026-10-02 23:00:00+00:00 |
| 1855cf53-2382-57d0-b047-bc2e250f618f | 24 | 2026-11-15 00:00:00+00:00 | 2026-11-15 23:00:00+00:00 |

All persisted points pass the response schema. Weather values are forecast/reanalysis model outputs; snapshot validity periods can overlap. Provider issue time is not asserted.
