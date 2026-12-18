# Phase A candidate dependencies

The candidate uses CPython 3.13.18. All 77 installed versions matched the saved installation report and its wheel hashes appeared in the Windows lock. pip check passed. The original 3.11 environment was preserved. No package upgrade was needed for this rerun.

| Package | Candidate | Advisory and disposition |
|---|---|---|
| Soup Sieve | 4.0.0 | CVE-2026-126190 lists 4.0.0 as the fix. CVE-2026-126191 and CVE-2026-126193 list 3.0.2. The previous development pin was 2.10. The 4.0.0 release metadata lists no affected record for that candidate. |
| torch | 2.15.0+cpu | The Windows wheel digest matched the publisher index. Base 2.15.0 was queried separately because the package scanner skips the exact CPU suffix. |
| torchvision | 0.29.2+cpu | The Windows wheel digest matched the publisher index. Base 0.29.2 was queried separately for the same reason. |

Inspection of installed wheel RECORD inventories found 10 torch and 14 torchvision DLL/PYD entries, including duplicate package paths in torchvision. Torch includes OpenMP and native CPU components. Torchvision includes JPEG, PNG, WebP, and zlib binaries. The file names alone cannot establish embedded versions, all dynamic dependencies or a native advisory disposition. Require a target-specific SBOM, attribution and separately sourced component versions before release. [Candidate lock](../deploy/windows-cp313.lock) · [Publisher advisories](https://github.com/pytorch/pytorch/security/advisories) · [Soup Sieve release metadata](https://pypi.org/pypi/soupsieve/4.0.0/json)
