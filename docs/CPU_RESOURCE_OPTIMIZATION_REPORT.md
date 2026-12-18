# CPU and memory · K.6

Intel Core i5-12500H, 16 GB host, CPU runtime. Docker stats collected 15 consecutive samples per service around synthetic lifecycle activity before the gateway switch. Each total sums a contemporaneous triple. Percent CPU follows Docker's per-core convention. Sampling can miss peaks. P95 equals maximum here.

|Service|Median CPU %|P95 / max %|Median MiB|P95 / max MiB|Limits CPU / GiB|
|---|---:|---:|---:|---:|---|
|API|15.39|90.14|455.40|520.40|2.25 / 3.5|
|PostgreSQL|2.24|37.64|72.92|76.44|1.25 / 1.5|
|Gateway|0.50|6.14|3.30|3.84|0.5 / 0.25|
|Combined|37.73|92.74|531.41|600.16|4 / 5.25|

Native vision used two threads. A fresh process spent 13,844 ms importing dependencies then 6,460 ms on its first verified kernel and preprocessing warmup. Eleven repeats measured 28.40 ms median and 29.24 ms P95/max. Peak working set 480,960,512 bytes. The full image evaluation peaked at 1,226,162,176 bytes. These are separate processes. See [real image timings](FINAL_AI_ML_EVALUATION_REPORT.md). Retain CPU prewarm and checksum checks. Keep bounded specialist overlap and scrypt costs. Avoid overlapping heavy rebuilds, vision evaluation and regression on this machine. Windows free space varied significantly during the run. Paging and background workload confound cold-start comparisons.
