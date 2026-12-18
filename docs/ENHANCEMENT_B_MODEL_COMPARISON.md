# Phase B comparison and promotion decision

| Population | Frozen model | Phase B candidate |
|---|---|---|
| PlantVillage internal | 316/344 correct, 91.86%, macro F1 0.9189 | Not trained or measured |
| Historical PlantDoc matched reference | 18/44 correct, 40.91%, macro F1 0.3653 across five matched labels | Historical test excluded from training, selection and tuning |
| Newly reserved external holdout | No eligible holdout | No paired results |
| Prospective Indian farm validation | Not established | Not established |

No candidate meets promotion criteria. The existing checkpoint remains the only measured active model. The historical comparison spans different domains and is diagnostic. No field-generalization gain has been demonstrated. The private operator dashboard continues to show its dated historical records. A new dashboard series would require real paired evidence. [Per-class analysis](ENHANCEMENT_B_ERROR_ANALYSIS.md) · [Promotion protocol](ENHANCEMENT_B_EVALUATION_PROTOCOL.md)
