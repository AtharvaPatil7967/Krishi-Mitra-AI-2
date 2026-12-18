# Database and recovery verification

Read-only development checks found revision **0004**, 35,479 historical prices and zero official publications. The historical ordered record-hash MD5 was `6ef06048a74737cec0942db073f1e28f`. This is a comparison fingerprint. Archive authentication and file integrity use separate cryptographic controls. The original 125 forecast artifacts passed their checksums and FAISS restored with 20 vectors of dimension 256.

## Independent local clusters

- Primary km60648e29c98f6 used a fresh labelled pg volume and the checked 0004 backup, then migrations 0005–0008. The wrong target was rejected. Runtime owner access, prohibited DDL and protected writes were exercised. Native empty-database rollback/re-upgrade and populated rollback refusal were tested. No original database migration occurred.
- Before interruption the full read included all 39 non-system tables. The 18-table persistence subset passed after API, gateway and database restarts and recreation. A 4,497,521-byte logical dump was included with the sealed runtime package in a 47,877,238-byte encrypted archive. SHA-256 `99e2001564fba99883cd2873d184407d353dd5bd80583ffee0f0f5bcb35c7aa4`. All 303 files authenticated. Wrong key, truncation and corruption were rejected.
- Recovery km663d99d08f41b used a distinct system identifier, fresh credentials and explicit roles. The restore operation took 28.76 seconds after provisioning. All 39 counts and order-independent JSON row fingerprints, including both binary columns and the security counters, matched **before** owner login. The recovered owner then signed in. The disposable recovery containers were taken down and the external volume retained. Login and subsequent benchmarks naturally change session rows.
- The backup includes the sealed K.5C application package. The K.6 gateway has a separate immutable image identity and static manifest. Rebuild or reattach that gateway for a full K.6 recovery.

Private evidence sits in phase-k6 under each project name in scope.json and results.json. Same-host Windows key protection does not establish independent key escrow, off-host recovery or production RTO/RPO.
