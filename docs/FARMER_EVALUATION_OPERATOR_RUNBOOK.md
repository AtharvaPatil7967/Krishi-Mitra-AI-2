# K3-v1 operator runbook

For local synthetic rehearsal only. Use the project root on the approved Windows workstation. Keep the demonstration offline and all operator files outside the frontend. Do not enable a tunnel, screen recording, cloud clipboard, microphone, extensions, analytics or real accounts. Use a fresh private browser profile on this machine with external traffic disabled. No phone access is required for the emulation checks.

## Start and reset

In a private interactive PowerShell window without transcript capture or redirection, run

```powershell
Set-Location -LiteralPath D:\Refine_Krishi_mitra_ai\Project
$python='.local/stage13-final/Scripts/python.exe'
& $python scripts/k3_demo.py --check-only
& $python scripts/k3_demo.py
```

The fixed launcher checks the pinned backup manifest, zero original farm accounts and two generated practice images. It accepts no database, URL, SQL or backup argument. The native rehearsal verifies backup checksums, creates a new isolated loopback cluster on port 55439, verifies km_rehearsal, tests the migration chain through 0007, and supplies separate restricted runtime credentials. The packaged API and frontend use 127.0.0.1 port 18130. The application databases are fixed to the disposable runtime. Abort if the port is occupied or any verification fails. Never redirect to the development service.

Wait for the terminal prompt. Keep the temporary synthetic login private. Open [the local practice app](http://127.0.0.1:18130) in the isolated profile. Use that login for seeded tasks and a separate fresh practice account for registration. Choose Synthetic financial holding, Synthetic plot and its active potato season. The seed has a ₹250 plan, ₹20.50 paid seed cost, 105 kg harvested, 5 kg damaged, 60 kg sold, ₹4.50 transport and ₹12 received. Check 40 kg available, ₹18 outstanding, ₹5 recorded profit and negative ₹13 recorded cash flow. Generated examples are in .local/evaluations/phase-k3/practice-images. Use them only for technical photo handling and create practice observations for the same plant before T17. Never infer disease from these shapes.

For T08 use local FAQ tomato on 6 October 2024 at Pune (Pimpri) and Pune (Moshi). Confirm historical attribution. Weather values are a Pune replay from 19 November 2026 with shifted times in the adapter. Do not interpret alerts as current. The knowledge snapshot remains at 20 passages and image screening is research-only. Do not enable unavailable services.

To reset, log out, close the private profile and all previews, secure any downloaded report, then press Enter in the terminal. Wait for the rehearsal server and disposable database to stop. Close the private terminal and launch the same command in a fresh one. Each launch allocates a new run and new practice credentials. No destructive database cleanup is performed. Previous stopped clusters and test logs remain in restricted staging for controlled retention review. This resets the application state only. It does not erase study records or operator evidence.

## Practice recorder

Use PowerShell 7 with UTF-8 input. The folder .local/evaluations is protected by the existing current-user, Administrators and SYSTEM ACL. The recorder uses standard input and rejects real-data origins. It stores only practice files under phase-k3/synthetic. Never submit actual personal data. The pattern checks cannot detect every name or identifying detail.

```powershell
$lab='.local/evaluations/phase-k3'
& $python scripts/k3_study.py schema
& $python scripts/k3_study.py export
& $python -m pytest -q scripts/test_k3_study.py
```

For manual practice prepare a local JSON record following [the schema](../.local/evaluations/phase-k3/schema.json). This unattempted example exercises the disposition path only. It is not an interview response. Use a new unused practice code for each separate run.

```powershell
'{"origin":"synthetic","version":"K3-v1","participant":"SIM-DRILL","session":"RUN-DRILL","device":"desktop","language":"en-IN","consent":"granted","state":"stopped","tasks":[{"task":"T24","arm":"B","status":"not_attempted"}]}' | & $python scripts/k3_study.py session
& $python scripts/k3_study.py export
```

Use the review input action with a strictly synthetic structural test only. Never invent a specialist opinion. Exclusive creation rejects duplicate IDs. Preserve the failed session, fix an invalid input before recording and use a new ID for later attempts. Keep unedited feedback separate from issue interpretation. Only aggregate output goes into the dashboard. The [dictionary and analysis](INDEPENDENT_EVALUATION_DATA_DICTIONARY.md) define exclusion, denominators and paired comparisons.

## Reproduce the engineering checks

Run one rehearsal at a time. Preserve existing private evidence before rerunning. Use the known local backup and no external downloads. Stop on errors. Commands below refer to the local protected verification helpers stored with the run.

```powershell
$env:PYTHONUTF8='1'
npm.cmd --prefix frontend run build
& $python -u deploy/rehearse.py 42f73fb08e8747ef88ab169fa0a13613 --regressions --benchmark --study-demo *> .local/k3-full.log
if ($LASTEXITCODE) {throw 'Rehearsal failed'}
& $python -m pytest -q scripts/test_k3_study.py *> "$lab/study-tests.log"
if ($LASTEXITCODE) {throw 'Recorder tests failed'}
& $python scripts/k3_study.py export
& "$lab/operator-prior.ps1"
$match=Select-String -Path .local/k3-full.log -Pattern 'Verified native rehearsal: ([a-f0-9]{32})'
$packageId=$match.Matches[0].Groups[1].Value
Push-Location frontend
try { node operator/k3-compare.mjs $packageId } finally { Pop-Location }
if ($LASTEXITCODE) {throw 'Offline comparison failed'}
& $python scripts/k3_snapshot.py
if ($LASTEXITCODE) {throw 'Snapshot failed'}
& $python scripts/k3_print.py
if ($LASTEXITCODE) {throw 'Sheet generation failed'}
$env:KM_EVALUATION_RUN=(Get-Content "$lab/operator-run.txt").Trim()
$logFile=Join-Path (Get-Location) "$lab/operator-$env:KM_EVALUATION_RUN.log"
Push-Location frontend
try {
  node node_modules/@playwright/test/cli.js test -c operator/playwright.config.ts --output ../.local/evaluations/phase-k3/operator-final *> $logFile
} finally { Pop-Location }
if ($LASTEXITCODE) {throw 'Dashboard failed'}
& $python "$lab/verify.py"
```

The final verifier checks original archive integrity in a separate read-only transaction. The application and study recorder never use it. The historical K2 section remains intact. Open the UUID dashboard locally and select Independent study preparation.

## Before any actual session

Obtain the [pilot decision](SUPERVISED_PILOT_APPROVAL_REQUEST.md), ethics and privacy approval, local-language consent and terminology review, supervised device clearance and explicit authority to recruit and collect. Test a separately reviewed genuine store, withdrawal process, data custodian access and deletion first. Keep the synthetic recorder closed to genuine inputs. Only then consider independent collection. Escalate safety, privacy and evidence gaps before further use.

