# Phase G Part 2 execution report

**16 December 2026 IST**

Phase G Part 2 adds a stateless multi-mandi selling planner to the manual selling workspace, archive observations and owned crop-cycle finances. The existing simulator and historical backtest remain available under their existing contracts.

## Starting state

The original PostgreSQL cluster was on migration `0004`, with 35,479 historical observations, zero published official mandi prices and zero farmer accounts. The pinned prior package exposed 57 OpenAPI paths. The 53 paths referenced in the Phase G Part 1 brief were the preserved pre-G1 set. G1 added four more. Git showed the existing project as an untracked source baseline. Existing files and artifacts were preserved.

Farm-linked checks ran on the verified disposable restore at `0005`, including rollback and permission checks. The original database stayed on `0004`. There is no new migration.

## Farmer workflows and calculations

- In **Selling simulator**, open **Open multi-mandi selling planner** for manual stock and pricing. In **Mandi prices**, select an exact archived observation to prefill a what-if reference. Published official references use the existing published-only view. The package verified that the view was empty and that mismatched grades are rejected.
- In **My Farm**, open the selected crop cycle’s finances, then **Plan selling from this crop cycle**. The planner uses remaining recorded stock and shows the separately derived historical ledger context. The scenario carries no ledger writes and needs no assistant or hosted service.
- Compare immediate and delayed routes with quantity, trip costs, distance, commissions, storage and handling, expected loss, financing, buyer timing and minimum cash. Outputs include itemized costs, net proceeds, cash by the deadline, retained stock, estimated crop-cycle profit, break-even and seven deterministic sensitivity results.
- The bounded search ranks feasible single-destination loads and finds a multi-destination allocation. Exact Decimal verification checks the allocation before it is returned. The status distinguishes an optimum on the lot grid, a proven infeasible problem and a timeout, which may include a feasible incumbent.
- The four-step workspace provides a keyboard-accessible modal, focused steps, itemized sections, progress bars with a text summary, loading feedback, reduced-motion styles and explicit unsaved status.

MandiBhav’s public description motivated accounting for transport in the indicative take-home comparison. The repository's existing KisanYodha review provided a farmer-facing forecast interface reference. Phase G Part 2 builds on these as product references. Evaluation uses the project’s own independent numerical checks. [MandiBhav methodology](https://mandibhav.in/how-it-works) · [KisanYodha forecasting calculator](https://kisanyodha.com/crop-price-forecasting) · [Project competitor review](COMPETITOR_FEATURE_ANALYSIS.md)

## Verification

The new API has 60 paths and preserves the previous 57 path schemas and component definitions. The packaged smoke tested both new and existing selling flows, exact archive identity, fail-closed official publication and forecast behavior, runtime database permissions, restart and rollback. The original archive checksum is `6ef06048a74737cec0942db073f1e28f`. The historical champion and its files, FAISS payload and research-only vision checkpoint matched their previous fingerprints.

The production solver agreed with the independent exhaustive and SciPy MILP references across 60 synthetic cases, with 54 feasible and six infeasible. A separate suite exercised storage, shared capacity, cash, rounding, owner isolation and non-mutation. CPU and loopback results, including the time limit and concurrency behavior, are in the [evaluation report](SELLING_OPTIMIZATION_EVALUATION_REPORT.md).

Regression outcomes are tabulated below.
 
| Suite | Passed |
|---|---:|
| PostgreSQL-backed backend regression | 296 |
| Development browser regression | 41 |
| Compiled browser regression | 41 |
| Base and protected derived operator reports | 67 |
| **Total** | **445** |

The total compares the same suite groups against the G Part 1 baseline of 419. A separate focused browser run against the private compiled package passed all three planner and finance workflows, including mobile accessibility, exact archive handoff, owner context and an unchanged inventory balance. TypeScript, the production build, accessibility and reduced-motion checks, package restart and smoke tests, artifact checks and credential scans passed. The read-only integrity pass checked 844 files across the candidate source, compiled frontend assets, private package and private evidence. Eleven tests verified the final protected operator snapshot.

Initial verification exposed fixture, contract and accessibility issues. The anonymous request omitted the existing farm request marker and reached 403 before authentication. The browser matched two identical money cells and expected title-case produce from a lowercase archive record. A package-only browser probe also lost its loopback target after an earlier rehearsal stopped. The repeat against the final running package passed all three focused cases. The full development accessibility scan also flagged archive action names that omitted the visible words “Use price”. The name now starts with those words. The corrected checks target net proceeds specifically, preserve the archive spelling and send the normal request marker without a session. The operator snapshot initially used unsupported evidence category names, which were corrected to the existing typed categories. The initial frontend type check also caught incorrect names for the dialog props, which were aligned with the planner’s component contract.

## Release boundary

The manual planner is ready for local use. Farm-linked use on the original cluster still depends on separate authorization for migration `0005`. Official source approval and prospective forecast evaluation remain open. No official observation was published, live forecasting stayed disabled, and no public deployment was performed. Phase G Part 3 remains a separate authorization.

[Architecture](SELLING_OPTIMIZATION_ARCHITECTURE.md) · [Calculation rules](SELLING_OPTIMIZATION_CALCULATION_RULES.md) · [Algorithm comparison](SELLING_OPTIMIZATION_ALGORITHM_COMPARISON.md) · [Limitations](SELLING_OPTIMIZATION_LIMITATIONS.md)
