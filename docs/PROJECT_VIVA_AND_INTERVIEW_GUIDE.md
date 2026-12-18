# Viva and interview guide

## Foundations

| Question | Short answer |
|---|---|
| What problem does the project solve? | It combines archived mandi prices, modeled weather, scenario calculations and sourced agricultural evidence in one inspectable workflow. |
| Why FastAPI? | Python model and data services can share typed request validation, response models and generated OpenAPI. |
| Why PostgreSQL? | Transactions, foreign keys and restricted roles keep observation, acquisition and document relationships traceable. |
| What is supervised learning? | A model learns a relationship between inputs and labeled targets, such as a modal price or leaf class. |
| What is Ridge? | Linear regression with an L2 coefficient penalty. The evaluated pipeline fits scaling on training data. |
| Why test XGBoost and CatBoost? | Boosted trees can capture nonlinear relationships. The experiment needed to compare them with strong simple baselines. |
| What is transfer learning? | Reusing a pretrained representation for a new label set. Here the pretrained feature extractor remains frozen while the head learns seven labels. |
| How does MobileNetV3 help? | Its compact mobile architecture uses efficient convolutions and produces features suitable for a CPU screening pipeline. |

## Evaluation and integration

| Question | Short answer |
|---|---|
| What is a confusion matrix? | A table of reference labels against predicted labels, revealing which classes the classifier confuses. |
| What is macro F1? | Average class F1 with equal weight to each included class. State whether the score uses all model outputs or only matched reference classes. |
| Why is external accuracy lower? | Imaging conditions, sources and label populations differ. The measured gap is large, and its causes were not isolated experimentally. |
| How is leakage reduced? | Forecast inputs stop at the origin and splits purge crossing labels. Vision splits group physical leaves and check deduplication. Upstream publication vintages and all semantic duplicates remain unresolved. |
| What is RAG here? | Retrieval finds and cites stored text that could ground an answer. The verified system returns excerpts and citations. |
| What are embeddings and FAISS? | Embeddings are numeric text representations. FAISS searches vectors and returns IDs that resolve to authorized passages and source records. |
| How are citations verified? | The system checks stable source/version mappings, exact passage identity and approved links. Semantic support is separately evaluated. |
| How does selling work? | Compute immediate proceeds after costs and later proceeds after loss, storage and transport. Divide the sum of immediate net and later costs by remaining quantity for break-even. |

## System design

| Question | Short answer |
|---|---|
| What is an agent here? | An orchestrator that maps questions to known tools, collects missing inputs and returns verified evidence. |
| What is function calling? | A structured request for a server-defined operation. The server validates arguments and executes approved tools. Real hosted behavior remains unverified. |
| How are sessions secured? | Capabilities bind to one conversation and expire in memory. A single worker handles the local session lifecycle. |
| What challenges remain? | External image accuracy, unknown-crop rejection, current price quality, legal source breadth and independent operational recovery. |
| Why is public deployment blocked? | Real ingress and backup recovery remain unverified, and the agricultural evidence cannot justify current forecasting or field diagnosis. |
| What is the improvement order? | Close operational blockers, validate the agricultural models and data, expand licensed knowledge and provider evaluation, then test farmer usability and accessibility. |

**Interview summary.** Krishi Mitra AI is a CPU-capable agricultural decision-support prototype. It combines a sourced historical archive, frozen forecasting and screening artifacts, deterministic weather and selling logic, and retrieval with eight tool adapters. Its strongest engineering evidence is a tested private deployment with reproducible data and evaluation. Its most important model finding is the internal-to-external screening gap. [Project report](FINAL_PROJECT_REPORT.md) · [Evaluation](FINAL_RESULTS_AND_DISCUSSION.md)
