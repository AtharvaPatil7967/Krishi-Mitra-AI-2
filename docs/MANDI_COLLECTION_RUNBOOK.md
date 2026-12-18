# Operator workflow for official mandi collection

Run these commands in PowerShell from the project root. The default scope is Maharashtra, Pune district, one page of at most 100 rows per crop. Requests are spaced at least six seconds apart across crops. The collector stops on authentication failure or rate limiting. Keep the API key in the existing private backend configuration.

```powershell
$python = '.local/stage13-final/Scripts/python.exe'
& $python scripts/mandi_collect.py --dry-run
```

Read the new collection's `collection.json` and `monitoring.json` in `.local/mandi-phase-c`. Inspect each HTTP receipt, observed date, exact series, and quarantine reason. The dry run keeps the diagnostic receipt hash and reviewed metadata. Response bodies require approved retention. A successful run establishes provider coverage for the requested scope at retrieval time. It cannot establish the reporting cadence, national coverage, or the availability of dates outside the response.

## Independent source decisions

Record the exact API resource and its version, DMI's upstream standard and reference, the date examined, and a named operator's decision. The four states are `resource_confirmed`, `upstream_documented_resource_pending`, `unknown`, and `conflicting`. The last three are research-only states. Resource-level confirmation is separate from the data rights, authenticated access terms, bounded cadence and raw retention decisions. The Government Open Data License–India is listed for the resource. [Official API documentation](https://data.gov.in/apis/9ef84268-d588-465a-a308-a864a43d0070) · [DMI data entry SOP, page 6](https://www.agmarknet.gov.in/DailyDataEntry/Docs/SOP_DEO.pdf#page=6)

After explicit approval for private access and retention, a policy with `status: research_approved`, `unit: null`, and a provisional unit state can use `--capture-research --policy <private-json-path>`. Include a named reviewer, dated decision, documented rights/access/unit evidence, `retain_raw: true`, and the reviewed exact series. It hashes and verifies the retained receipts and writes research data beneath that collection only. The result remains private, retains the source numeric magnitudes and cannot enter publication, evaluation or financial inputs.

For confirmed data, use a separately reviewed `approved` policy with an explicit `resource_confirmed` state and confirmed unit. Use `--capture-approved --policy <private-json-path>` to create a bounded receipt collection. The reviewer, collector and publisher use their dedicated PostgreSQL commands and roles in sequence. [Publication workflow](ENHANCEMENT_C_POSTGRESQL_PUBLICATION.md)

Import only a complete collection captured under the same approved policy with `--import-run <private-run-path> --policy <private-json-path> --ledger <private-ledger-path>`. Re-imports deduplicate identical observations. Changed values for the same identity and observed date require a later receipt and append a revision. Confirm the exact state, district, mandi, commodity, variety and grade. Keep Local and FAQ separate.

## Prospective accumulation

Keep a private ledger per immutable source policy. Run `scripts/mandi_prospective.py <ledger> <policy> health <exact-series-json>` to check observed dates, revisions and receipt recency. Once seven distinct observations are available at the origin, use `issue <exact-series-json> --horizon <registered-days>` with the same CLI prefix to issue paired last-price and seven-observation moving-average baselines. Settle against subsequently available exact date targets using `settle <forecast-id-json>`. Use `evaluate <exact-series-json>` to verify the 90-calendar-day window and at least 30 paired exact targets per evaluated series and horizon. Missing exact targets remain unresolved. Keep farmer-facing forecasting inactive until prospective results and promotion are separately reviewed.

## Task Scheduler draft

`deploy/mandi-collection-task.ps1` builds a disabled, triggerless Windows task definition for the current operator. It uses a limited interactive account, the project working directory and a single diagnostic run. It skips overlapping executions and has a ten-minute execution limit. Inspect locally with the following command.

```powershell
$definition = & .\deploy\mandi-collection-task.ps1
$definition.Task.Actions.Exec | Select-Object Command, Arguments, WorkingDirectory
$definition.Task.Settings | Select-Object Enabled, MultipleInstancesPolicy, ExecutionTimeLimit
```

Review authenticated API terms, retry limits, intended cadence, account access, and operation when logged off before authorizing registration or a trigger. Verify a manual run and review the private failure report before enabling any recurrence.
