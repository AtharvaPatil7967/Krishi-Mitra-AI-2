# Operator handover · local Windows workstation

Use PowerShell 7 from the project directory under the original Windows account. Keep Git exclusions and ACLs intact. Prerequisites are the existing Python 3.13 environment, Node and Edge, PostgreSQL binaries, local encrypted backups, the pinned account-empty backup, verified research artifacts and Docker Desktop Linux images. Do not point rehearsal tooling at a personal database.

```powershell
Set-Location 'D:\Refine_Krishi_mitra_ai\Project'
. ./deploy/use-d-work.ps1
$ErrorActionPreference='Stop'
$PSNativeCommandUseErrorActionPreference=$true
$env:npm_config_offline='true'
$py='.local/stage13-final/Scripts/python.exe'
$k='.local/evaluations/phase-k6'
Get-PSDrive C,D
& $py deploy/k6_runtime.py status
Get-FileHash "$k/km-ai-2.0-k6-rc1.zip"
Get-Content "$k/release.json"
```

Compare the digest with the recorded copy. Inspect the [private report](../.local/evaluations/27cded6b-507c-408a-aa93-1266ad1a2227/dashboard.html) offline and select **Release review**. The dashboard records 534 distinct tests before its own acceptance run. Of the final 24 viewer tests one was new, bringing the count to 535. Do not serve this file or share the evaluation directory.

### Private practice session

In a private interactive terminal with loopback ports 55439 and 18130 available, run the following. This creates a fresh disposable cluster using the approved backup and tests the package before offering temporary credentials. Never record or share that terminal. Open http://127.0.0.1:18130 only on this host during the hold. Press Enter to stop. This native practice mode uses loopback HTTP. It is separate from the restricted container.
 
```powershell
& $py -u deploy/rehearse.py 42f73fb08e8747ef88ab169fa0a13613 --study-demo --hold
```

For the restricted container use `& $py deploy/k6_runtime.py local` during its one-day rehearsal certificate validity only. It opens a temporary loopback tunnel on 18443 until Enter. Do not bypass certificate warnings, install global trust, expose ports or enable registration. For automated smoke tests use the pinned rehearsal client. Expired credentials or certificates require a fresh rehearsal.

### Reproduce validation

Use a **new** private working copy and fresh K.6 output directory for writes. Keep earlier evidence intact, including K.5B/K.5C inputs, application volumes and native staging references. Paths assume this workstation. Acquire missing assets separately. Run one phase at a time. Allow adequate scratch space on both drives.

```powershell
& $py -m pip --disable-pip-version-check check
npm.cmd --prefix frontend ls --depth=0 --offline
npm.cmd --prefix frontend run build
& $py -m pytest -q scripts/test_k3_study.py scripts/test_k4_operations.py scripts/test_k5_infrastructure.py scripts/test_k6_package.py
& $py -u deploy/rehearse.py 42f73fb08e8747ef88ab169fa0a13613 --regressions --study-demo --rollback-check
& $py scripts/k4_verify.py --k5 --k6
foreach($mode in 'vision','rag','agents','forecast'){ & $py scripts/k6_ai.py $mode }
npm.cmd --prefix frontend run build:evaluation -- --k6
```

Keep logs private. Regression automation requires ports 8000 and 5173 as well. The protected operators.ps1 in the K.6 evidence directory enumerates prior runs. Run from a fresh lab. For the final viewer set KM_EVALUATION_RUN to the snapshot UUID, then use `npm.cmd --prefix frontend run test:evaluation`.

For Docker replay, review [K.5C prerequisites](K5C_VERIFICATION.md). Preserve the existing tag and use a unique release tag and build context on another run. deploy/k6_web.ps1 verifies the parent and builds offline. The recorded sequence is prepare, fresh, start, workflow, storage --session, drill, failure, recover, storage --restored, recovery-start --restored and down --restored. Each is a separate deploy/k6_runtime.py invocation. Preserve the baseline web-image.json and select the verified candidate-web.json as web-image.json before restrict. Then run bench and mobile after native success. Restrict recreates the default gateway without the registration fixture. Stop on any identity or evidence mismatch. See [rollback](RELEASE_ROLLBACK_RUNBOOK.md).

For exact source reconstruction retain the recorded private K.6 evidence and the pinned runtime inputs. Run `& $py deploy/k6_package.py` against the unchanged inventory to reproduce the bytes. A mismatch aborts replacement. This is a local reproducibility check. A fresh release requires new IDs, evidence and approvals. The advisory refresh script contacts public services and is separate from offline verification.
