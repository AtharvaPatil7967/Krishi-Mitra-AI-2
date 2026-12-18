# K.5C security findings and remediation

**Hold external access.** [Version-by-version evidence](../.local/evaluations/phase-k5c/patched/resolution.json) · [Advisory method](DEPENDENCY_VULNERABILITY_TRIAGE.md)

## Applied fixes

The serving lock replaced filelock 4.2.4 with 4.3.0 from [PyPI](https://pypi.org/project/filelock/4.3.0/). SHA-256 is f933f39f7e01249a4a49b9abab30edc6d4b874624c3de5dd0b0d137aa8adb979 for the 244,553-byte wheel. The prior scan contained 25 low and five moderate advisories, including [directory swap handling](https://osv.dev/vulnerability/GHSA-22wc-j8c9-7gxg), async availability and Windows-specific cases. These are version matches. Some require platform or path access absent from the isolated service. Both Linux candidates passed pip consistency, CPU imports, lock contention, release and reacquisition. No 4.3.0 OSV match was returned. Existing native filelock 4.2.4 remains in the preserved Windows environment. Do not distribute it or use it to process untrusted lock paths. A Windows replacement needs its own compatible lock and regression cycle.

Debian package selection was limited to installed binaries of affected sources. We used HTTPS, signed security indexes and package checksums. [Bookworm package names and hashes](../.local/evaluations/phase-k5c/patched/bookworm.json) cover 18 files, 7,919,924 bytes. [Trixie packages](../.local/evaluations/phase-k5c/patched/trixie.json) cover eight files, 6,101,944 bytes. InRelease SHA-256 values were c52d9f9bbbd9fb4885c5e6f77c40109a09e70175d9872eb28b4f3dc5ff100e31 and 67fefe5cc3f09cc3e19186c56938179d125c57105492ddcdeef6a066b9fa0c3e. Reused Bookworm packages account for 33 binary upgrades across three images. Binary name sets stayed unchanged.

| Source | Security version selected | Concern and validation |
|---|---|---|
| glibc | 2.36-9+deb12u15 and 2.41-12+deb13u6 | Shared runtime safety. Check Python, TLS and database operations |
| pam | 1.5.2-6+deb12u3 | Local account module safety. No external OS login permitted |
| shadow | 1:4.13.1+dfsg1-0+deb12u1 and 1:4.17.5-0+deb13u1 | Local account utilities. Preserve fixed unprivileged identities |
| util-linux | 2.38.1-5+deb12u4 | Local utilities and libraries. Check isolation, mounts and startup |
| zlib | 1:1.2.13.dfsg-1+deb12u1 | Compressed input handling. Verify package loading and recovery |
| libzstd | 1.5.4+dfsg2-5+deb12u1 and 1.5.7+dfsg-1+deb13u1 | Compression paths. Check binary imports, archive and HTTP response |
| libheif | 1.23.7-2~deb13u1 | DSA-6706-1. Check NGINX startup, static assets and upload routing |

Only the acquisition containers had repository access. No application, model, secret or Docker socket was mounted there. Offline package layers verified hashes, refused package removal and ran dpkg audit. apt initially failed on local epoch-escaped names with no-download. Simple package filenames with original hashes and network-disabled local installation resolved that failure. A separate patch ID for each service preserves the previous images.

## Remaining priority work

[164 runtime rows](../.local/evaluations/phase-k5c/patched/priority.json) have critical or high upstream scores. Require independent disposition of all 122 distinct priority IDs before admission. Examples of remaining checks follow.

- curl runs an internal fixed HTTPS health probe. The image reports OpenSSL, HTTP/2 and FTP capabilities. It does not report wolfSSL. Review proxy credentials, redirects, negotiated protocols and compiled options for each affected path. No external URL is supplied to that health probe.
- Debian zlib source matches include MiniZip. The dpkg list contains zlib1g. Check bundled copies separately. The AppArmor entry is libapparmor1 in the database image. The policy compiler and host controls require separate evidence.
- Check actual module loading and SRP mechanism availability for Perl and Cyrus SASL. The application uses PostgreSQL SCRAM and salted scrypt. Local account package exposure still requires review.
- For libxml2, TIFF, SQLite, ncurses and glibc, match library callers, parser inputs and vendor backport notes. A low distribution urgency cannot clear a high upstream score. Record a signed fix or accepted mitigation and verify it independently.

The project remains isolated with unprivileged services, read-only roots, denied external egress, blocked signup, restricted mounts and checked image IDs. These controls reduce exposure. They do not close open advisories. No penetration testing, external source scan, hosted workflow or artifact publication occurred.

