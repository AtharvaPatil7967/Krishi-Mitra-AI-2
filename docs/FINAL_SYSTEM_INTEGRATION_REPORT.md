# Integrated system validation · K.6

The opening inventory matched all 774 K.5C source hashes. The previous release evidence digest was 55e379eae3ac38ceac64632afbb2515061ff767332100d60a77d75a119737089. The roadmap ends its explicit implementation detail before this brief. K.6 uses the separately authorized local scope.

Native rehearsal 9ba24f73854d4a1399d5248973acd488 and Docker project km60648e29c98f6 started from the verified account-empty revision 0004 backup. The protected workstation database was read only. The K.5C patched gateway first exercised the existing API, accounts and fault paths. After recovery the rebuilt RC1 gateway served the new frontend under the default deny rule. The API and PostgreSQL images did not change. The complete browser suite runs in native development and preview, with a separate HTTPS smoke and mobile benchmark through Docker. These environments have distinct purposes.

See the [26-module inventory](PROJECT_FEATURE_INVENTORY.md), [lifecycle reconciliation](INTEGRATED_FARMER_LIFECYCLE_REPORT.md), [API comparison](FINAL_API_CONTRACT_REPORT.md), [database restore](FINAL_DATABASE_INTEGRITY_REPORT.md) and [final counts](ENHANCEMENT_K_PART6_EXECUTION_REPORT.md).

The health probe distinguishes unavailable official data from application failure. The latest-reported endpoint returned 503. Historical forecast replay returned 200 and live mode 503. Eight concurrent planner requests yielded four 200 and four 429 responses. The review stream accepted cancellation. Outage tests exercised API, gateway and database restarts followed by dependent recreation. Private operator artifacts, secrets and the original database were excluded from the gateway. No external user traffic or trusted public TLS was tested.
