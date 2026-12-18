# Phase A system audit

The baseline is the [Stage 14 acceptance](FINAL_ACCEPTANCE_CHECKLIST.md). The running candidate is CPython 3.13.18 on Windows with one loopback Uvicorn worker, a separate SCRAM PostgreSQL cluster, a same-origin compiled frontend and eight local assistant tools. The historical Python 3.11 environment is preserved. The private report stays outside the serving tree. Reviewed active forecast, vision and index identities are listed in the [artifact manifest](DEPLOYMENT_ARTIFACT_MANIFEST.md).

| Priority | Classification | Finding and disposition |
|---|---|---|
| Critical gate | Unverified security assumption | No approved protected staging ingress, TLS chain, independently encrypted restore, or managed operational identities. Release remains blocked. |
| High | Confirmed operational gap | Historical screening 503 lacked a safe service category. The 15.2-second duration is consistent with the deadline, but there is no captured explanation. Added correlation and fixed categories. |
| High | Confirmed verification gap | Startup previously accepted any listed hash set and imported application modules before checking it. It now validates required entries, inventory, hashes and identity before importing application code. |
| High | Known design limitation | Stage 13 package hashes require trusted custody. Authenticated release signing and staging storage ownership require operator authorization. |
| Medium | Known design limitation | Single-process session, quotas and spending counters reset on restart. Retain process-local architecture for this scope. |
| Medium | Unverified security assumption | CPU binary provenance matched. Complete embedded-native-library versions, advisories and SBOM remain open. |
| Medium | Existing development exposure | Original development role remains superuser and legacy Python retains its historical findings. Deploy only with the separate candidate role. |
| Low | Future improvement | Private metrics export and longer controlled soak tests after a target environment is approved. Current process counters and correlated logs cover local investigation. |

Operational safety checks preserve the 20 April 2026 market cutoff, historical replay only, 40.91% external screening accuracy, uncertain unsupported-crop rejection, tomato-only forecast exposure, bounded hypothetical/historical selling, approved English retrieval and local assistant fallback. Public claims still require independent evidence. [Final results](FINAL_RESULTS_AND_DISCUSSION.md) · [Phase A test evidence](ENHANCEMENT_A_TEST_REPORT.md)
