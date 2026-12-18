# Workstation feasibility · 18 December 2026

## Measured environment

ASUS Vivobook X1605ZA on Windows 11 Home. The i5-12500H exposed 12 cores, 16 logical processors and a reported 2,500 MHz maximum clock field. That Windows field is not a sustained turbo measurement. PyTorch 2.15.0+cpu reported AVX2 and executed a tensor reduction. CUDA was unavailable. The Intel Iris Xe adapter reports 1 GiB through Windows, which does not establish dedicated accelerator capacity. Use CPU-only inference.

Windows reported 16,858,320,896 physical bytes and 15.70 GiB visible. Available RAM at entry was **3.53 GiB** with the current desktop workload. The system-managed page file had 10,752 MiB allocated, 233 MiB in use and a recorded peak of 3,822 MiB. The WSL process working set was 613 MiB. Docker reported 16 logical CPUs and 7.61 GiB engine memory. These are overlapping host resources. K.6 service limits total four CPUs and 5.25 GiB. C started with 21.57 GiB available and D with 121.54 GiB.

## Suitability

|Workload|Assessment|
|---|---|
|MobileNetV3 small|Existing research pipeline runs on CPU. K.6 measured 55.79 ms median and 338.99 ms P95 across 44 image calls under load. L.0 verified CPU inference and research controls. Accuracy remains a blocker.|
|EfficientNet family|Small variants are reasonable single-image trial candidates. No timing measured. Avoid full CPU training alongside Docker.|
|Other lightweight vision|Consider frozen feature extraction and small heads after approval. Profile preprocessing, peak memory and class coverage before comparison.|
|XGBoost|Existing 38-series historical CPU workflow is feasible. Restrict workers and preserve time splits. No prospective claim.|
|FAISS|20 × 256 existing retrieval verified. K.6 median HTTPS retrieval was 26.98 ms. Larger indexes require new measurements.|
|BM25 and hybrid|Small existing corpus feasible. Additional sources require clearance and relevance review.|
|Light embeddings|Current local embeddings fit. Track tokenization and batch memory separately.|
|Local LLM|Conditional future experiment only. No new weights, runtime, latency or accuracy measured.|
|Agent orchestration|Current 11 deterministic tools fit with bounded concurrency. Model-driven routing is untested.|
|Speech|Short offline CPU trials with a small licensed recognizer are plausible. Test consent, noise and EN/HI/MR accuracy before use.|
|Cloud or Colab training|Potential future route for sustained fine-tuning. Separate compute, budget, privacy and transfer approval required. No upload or account activity.|

## Quantized models · planning arithmetic

Raw Q4 storage is four bits per parameter and Q5 is five bits. Numbers below use decimal GB. Allow for scales, tokenizer, mapped weights, scratch allocations and attention state. The working set ranges are planning envelopes, not empirical results.

|Parameters|Raw Q4 / Q5 GB|Estimated process RAM|Recommendation|
|---|---|---|---|
|1–2B|0.5–1.0 / 0.625–1.25|2–4 GiB|First candidate, one sequence, 2,048 total tokens, two CPU threads, only after freeing headroom and approval|
|3–4B|1.5–2.0 / 1.875–2.5|3–6 GiB|Defer until quiet-host measurements. Current free RAM is too tight|
|7–8B|3.5–4.0 / 4.375–5.0|6–10+ GiB|Avoid alongside this desktop and Docker. Seek separately authorized compute|

For a conventional attention cache, estimated bytes equal 2 × layers × KV heads × head dimension × tokens × bytes per element × concurrent sequences. With 24 layers, 8 KV heads, dimension 128, 2,048 tokens and two-byte storage, one sequence uses 192 MiB. At 4,096 tokens it uses 384 MiB. Different architectures, sliding windows, cache formats and batch sizes change this. See [Hugging Face cache guidance](https://huggingface.co/docs/transformers/en/kv_cache).

Keep at least 3 GiB available beyond the planned trial as a local starting guard. At the opening sample even the small trial should wait. Watch actual available RAM, paging, thermals and sustained throughput with the browser and tools open. Do not count the page file as inference RAM. Stop on sustained paging or thermal throttling. Measure cold start, first token, tokens/s, P95 completion and cancellation before any interactive promise. Use the [separate model request](LOCAL_LLM_INTEGRATION_PLAN.md).
