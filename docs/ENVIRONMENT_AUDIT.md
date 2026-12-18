# Krishi Mitra AI — Development Environment & Hardware Audit

**Audit Timestamp:** 2026-10-13 17:40 IST  
**Host Target:** ASUS VivoBook 16  
**Auditor:** Antigravity Engineering Assistant  
**Compliance Note:** Read-only inspection conducted. No packages installed, modified, or updated during this audit.

---

## 1. Hardware Architecture & System Resources

A comprehensive system hardware scan was executed via Windows Management Instrumentation (WMI / CIM) to assess CPU, memory, storage, and graphics capabilities.

| Parameter | Measured Specification | Practical Engineering Impact |
| :--- | :--- | :--- |
| **Device Model** | ASUS VivoBook 16 | Standard mid-range developer laptop chassis |
| **Processor (CPU)** | 12th Gen Intel(R) Core(TM) i5-12500H | High-performance hybrid architecture (12 physical cores: 4 P-cores + 8 E-cores, 16 logical threads). Excellent for parallelized CPU preprocessing and multi-threaded inference. |
| **Base / Max Frequency** | 2.5 GHz Base / up to 4.5 GHz Boost | Fast single-core execution for Python interpreter loops and tree-based inference. |
| **Total Physical RAM** | 15.70 GB (~16.0 GB) | Adequate for hosting lightweight models and vector indexes; requires bounded batch sizes. |
| **Available RAM at Audit** | 4.38 GB free (with OS & background apps) | Memory budget for Krishi Mitra AI backend + local models must be capped at $\le 4.0\text{ GB}$ peak to prevent OS paging/thrashing. |
| **GPU / Video Controller** | Intel(R) Iris(R) Xe Graphics Family (1 GB shared VRAM) | **Integrated GPU only.** No discrete NVIDIA GPU detected. |
| **CUDA / ROCm Availability** | **None.** (`nvidia-smi` not found) | **CRITICAL CONSTRAINT:** All local machine learning models (vision, embeddings, tabular) must execute on **CPU**. Training must avoid large multi-epoch deep architectures. |
| **Drive C: Storage** | 45.99 GB Free / 231.15 GB Total | System partition. Avoid caching large weights or datasets here. |
| **Drive D: Storage** | 143.23 GB Free / 244.14 GB Total | **Primary workspace partition.** The project workspace (`D:\Refine_Krishi_mitra_ai\Project`) has 143+ GB available, providing abundant storage for datasets, virtual environments, and caches. |

---

## 2. Operating System & System Runtimes

| Component | Detected Version | Executable / Path | Verification Status |
| :--- | :--- | :--- | :--- |
| **Operating System** | Windows 11 Home Single Language | Version: 10.0.26200, Build: 26200 (64-bit) | Verified via `Win32_OperatingSystem` |
| **Command Shell** | Windows PowerShell 5.1 / PowerShell Core | `powershell.exe` | Verified |
| **Git Version** | Git 2.50.0.windows.2 | System PATH | Verified via `git --version` |
| **Git Repository Status** | **No repository initialized** | `d:\Refine_Krishi_mitra_ai\Project` is not a git repo (`.git` absent) | Verified via `git status` |
| **Node.js Runtime** | Node.js v22.19.0 | System PATH | Verified via `node --version` |
| **Node Package Manager** | npm 10.9.3 | System PATH | Verified via `npm --version` |
| **Python Active Engine** | Python 3.11.0 (64-bit) | `C:\Users\Atharva\AppData\Local\Programs\Python\Python311\python.exe` | Verified via `Get-Command python` |
| **Python Launcher** | `py` launcher reports: Python 3.13, 3.11, 3.10 | System PATH | Verified via `py --list` |
| **Conda / Mamba** | Not installed | N/A | Verified (`conda` command not recognized) |

---

## 3. Inventory of Installed Python Packages (Python 3.11)

A complete inventory of the active Python 3.11 environment was taken via `pip list`. Several core packages useful for our backend and data science stack are already installed globally:

### Currently Installed & Available
- **Web & API Framework:**
  - `fastapi` (v0.141.1)
  - `uvicorn` (v0.52.4)
  - `starlette` (v1.6.0)
  - `pydantic` (v2.13.4), `pydantic_core` (v2.46.4)
  - `httpx` (v0.28.1), `aiofiles` (v25.1.0), `websockets` (v17.0.1)
- **Data Science & Tabular Modeling:**
  - `numpy` (v2.4.6)
  - `pandas` (v3.0.5)
  - `scipy` (v1.17.1)
  - `scikit-learn` (v1.9.0)
  - `statsmodels` (v0.14.6)
  - `xgboost` (v3.2.0)
  - `pandera` (v0.32.1)
- **Database & Persistence:**
  - `SQLAlchemy` (v2.0.52)
  - `alembic` (v1.19.2)
- **Testing & Tooling:**
  - `pytest` (v9.1.1)
  - `pytest-asyncio` (v1.4.0)
  - `pytest-cov` (v7.1.0)
  - `python-dotenv` (v1.2.3)
  - `PyYAML` (v6.0.3)

### Crucial Missing Libraries for Krishi Mitra AI
The following required libraries are **NOT** installed in the current environment:
1. **Deep Learning & Computer Vision:**
   - `torch` & `torchvision` (must be installed with CPU wheels: `--index-url https://download.pytorch.org/whl/cpu`)
   - `timm` (PyTorch Image Models, required for modern backbones like ConvNeXt and EfficientNetV2)
   - `pillow` (image processing and resizing)
   - `opencv-python-headless` (optional, for image transforms)
2. **Alternative Forecasting Models:**
   - `catboost` (required for CatBoost vs XGBoost benchmarking)
3. **Retrieval-Augmented Generation & Vector Search:**
   - `faiss-cpu` or `chromadb` (vector indexing)
   - `sentence-transformers` or hosted embedding client
4. **LLM Orchestration:**
   - Hosted LLM client library (e.g., `google-genai` / `openai` SDK)

---

## 4. Identified Environment Issues & Risks

1. **Global Package Contamination:**  
   The packages above are installed in the global user Python 3.11 environment (`C:\Users\Atharva\AppData\Local\Programs\Python\Python311`). Installing additional heavy packages (like PyTorch and vector DBs) directly into global Python risks version conflicts and lack of clean reproducibility.
2. **RAM Headroom Constraints:**  
   With ~4.4 GB free RAM available during typical OS usage, loading multiple deep learning models concurrently in Python memory will trigger high memory pressure or out-of-memory errors. Models must be loaded on demand or quantized.
3. **Absence of CUDA:**  
   Attempting to run GPU-compiled PyTorch wheels or calling `.cuda()` will cause immediate runtime crashes. Every PyTorch module and tensor must be strictly assigned to `torch.device("cpu")`.
4. **Git Repository Uninitialized:**  
   `D:\Refine_Krishi_mitra_ai\Project` is not currently tracked by Git. Changes made are not versioned unless initialized.

---

## 5. Concrete Recommendations for Setup Phase (Day 2 / Day 3)

1. **Dedicated Virtual Environment:**  
   Create an isolated virtual environment located at `D:\Refine_Krishi_mitra_ai\Project\.venv` using Python 3.11:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. **Explicit CPU PyTorch Installation:**  
   Install PyTorch explicitly compiled for CPU to prevent downloading massive 2.5 GB+ CUDA binaries:
   ```powershell
   pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
   ```
3. **Node.js Frontend Setup:**  
   Utilize the existing Node.js v22.19.0 and npm 10.9.3 to initialize a clean Vite + React + TypeScript project in `frontend/` on Day 19.
4. **Repository Initialization:**  
   Initialize Git tracking in `D:\Refine_Krishi_mitra_ai\Project` with an appropriate `.gitignore` excluding `.venv/`, `node_modules/`, `data/raw/`, `*.pt`, and `.env`.
