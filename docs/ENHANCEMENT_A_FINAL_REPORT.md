# Enhancement Phase A final report

Phase A retained the verified Stage 1–14 behavior and strengthened the candidate's local operating evidence. Screening now emits safe failure categories with request correlation. The historical 503 was not reproduced and its root cause remains unestablished. Release preflight verifies its inventory before importing application code and compares active model and index identities. A fresh isolated rehearsal checked database ownership and denied DDL, revision update and historical deletion, alongside a successful restricted-role weather write.

| Change | Implementation and evidence |
|---|---|
| Screening investigation | [Vision service](../backend/app/vision/service.py), [screening API](../backend/app/vision/api.py) and [regression](../backend/tests/test_vision.py) distinguish failure categories. Two cold and five warm successes and intentional failures are recorded. [Investigation](ENHANCEMENT_A_SCREENING_RELIABILITY.md) |
| Release checks | [Startup verifier](../deploy/serve.py) validates canonical file inventory, paths and artifact identities. [Integrity review](ENHANCEMENT_A_ARTIFACT_INTEGRITY.md) |
| Disposable database and benchmarking | [Rehearsal harness](../deploy/rehearse.py) checks ownership and denied operations, records bounded measurements and verifies restoration and restart. [Test evidence](ENHANCEMENT_A_TEST_REPORT.md) |
| Candidate dependencies and recovery | Hash-locked wheels reverified. Native binary assessment, independently encrypted recovery and signed releases remain open. [Dependencies](ENHANCEMENT_A_DEPENDENCIES.md) · [Recovery](ENHANCEMENT_A_RECOVERY_ASSESSMENT.md) |

## Source and distribution disposition

| Material | Local use and conditions for broader use |
|---|---|
| Mandi archive | Reviewed historical Parquet slice with government, compiler and mirror attribution. Verify the provenance chain, license coverage and redistribution of the transformed package. |
| Open-Meteo | Preserve attribution and review third-party service conditions and limits. Commercial service use requires appropriate authorization. [Provider terms](https://open-meteo.com/en/terms) |
| PlantVillage and PlantDoc | Private training-lineage and evaluation evidence uses pinned acquisitions. Preserve PlantVillage CC BY-SA and PlantDoc CC BY notices. Review photograph-level lineage and obligations before external distribution. |
| Vision weights | Torchvision application code and pretrained weight rights require separate treatment. Review ImageNet and pretrained-weight conditions before redistribution. [Torchvision documentation](https://docs.pytorch.org/vision/stable/models.html) |
| Embeddings and abstracts | Preserve the pinned embedding model notice, source and abstract-specific permissions. Leave permission-restricted articles link-only. [Embedding model card](https://huggingface.co/minishlab/potion-base-8M) |
| Schemes and dependencies | Keep reviewed references linked to the official source. Inventory exact package and native binary notices before approval. No blanket project redistribution approval has been established. |

Human approval is required for commercial or redistributed packaging and provider access under the intended workload. The review used the recorded [source and license inventory](FINAL_SOURCE_AND_LICENSE_INVENTORY.md) and [Stage 13 rights review](DEPLOYMENT_SECURITY.md).

Trusted local research/demo remains **conditionally ready**. Controlled staging and public deployment remain **blocked**. The [staging checklist](ENHANCEMENT_A_STAGING_REQUIREMENTS.md) records the independent evidence required. Phase B can be considered separately under the roadmap, with verified field data, provider permissions and prespecified evaluation criteria. [Phase A audit](ENHANCEMENT_A_SYSTEM_AUDIT.md) · [Enhancement roadmap](POST_COMPLETION_ENHANCEMENT_ROADMAP.md)
