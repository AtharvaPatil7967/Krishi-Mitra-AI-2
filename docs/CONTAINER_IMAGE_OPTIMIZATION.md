# CPU deployment candidate · K.5C

| Image | K.5B bytes | Before Debian update | After Debian update | Final layer build |
|---|---:|---:|---:|---:|
| FastAPI | 4,300,421,251 | 2,577,416,448 | 2,617,562,997 | 16.01 s |
| NGINX | 251,585,088 | 251,584,994 | 284,363,210 | 9.75 s |
| PostgreSQL | 674,051,514 | 674,051,514 | 686,386,513 | 9.07 s |

API image size fell 39.1%. Combined logical sizes fell by 1,637,745,133 bytes. Docker image size includes shared data, and these sizes must not be added to infer actual disk allocation or registry transfer. Security updates add layers to all three images. The original images and volumes were retained for rollback.

## What changed

The original Python 3.13.18 full Bookworm base occupied 1,477,624,365 bytes. The official same-interpreter slim Bookworm base was 180,811,995 bytes, pinned to python@sha256:f0fa218d5b06f9b9235024fa061cde2cb141f726de52134471053d2d9b5324a3. This removed the general-purpose compiler environment and many source-package matches. Keep the host kernel under independent review.

The prior site-packages layer measured about 2.19 GB in Docker history. Largest directories included CPU torch 809 MiB, CatBoost 268, PyArrow 170, SciPy 110, pandas 80, SymPy 74, Plotly 61 and sklearn 48. No CUDA stack was present. The candidate retains the CPU model libraries and import dependencies. pytest, pluggy and iniconfig are absent from serving. No new training assets were obtained. The [multi-stage build](../deploy/k5c.Dockerfile) mounts the private wheelhouse during pip installation, requires hashes and disables compiled bytecode and pip caches. Final layers contain no wheelhouse or training data. Read-only Linux storage carries the existing model and application payload separately. The stored package also contains a Windows build for compatibility with the native runner. The separately hashed NGINX build is what the browser receives. Platform-specific compiled hashes differ.

The first Docker export disconnected during unpacking. Docker Desktop restarted and all original services recovered. The retry took 42.58 seconds with cached work. This is not a cold-build comparison with K.5B's 348.06 seconds. The initial K.5C web build took 22.07 seconds. Offline [security layers](../deploy/k5c_delta.Dockerfile) then upgraded 18 API, seven database and eight gateway binaries. BuildKit warned about unset default base arguments. The caller supplied and verified explicit parents. Each resulting image retains the expected non-root runtime identity.

## Workstation storage

The project, package caches, private evidence and archives live on D. [The process-local setup](../deploy/use-d-work.ps1) redirects temporary files, npm, pip and ML cache locations to D:\Refine_Krishi_mitra_ai\Krishi_Mitra_Work. The final offline package build contexts are under its Builds directory. No global settings were changed. Only the user, SYSTEM and local administrators have access to the new directory.

Docker Desktop still owns its Linux virtual disk on C. It measured about 19.95 GiB logical size. The DockerData folder on D is reserved and empty. No live disk file was moved, no WSL distribution was unregistered, and no cache or image was pruned. The builder checks available space before heavy work. To relocate the Docker disk, schedule a separate all-project outage and verified backup with the operator. Use Docker Desktop's supported storage relocation and verify each volume and namespace after restart. Do not move a live VHDX manually.

[Digests and exact packages](../.local/evaluations/phase-k5c/patched/resolution.json) · [Runtime instructions](K5C_VERIFICATION.md)

