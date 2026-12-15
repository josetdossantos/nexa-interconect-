# NEXIRA local implementation status

**Version:** 0.3.0-alpha  
**Branch:** `feature/nexira-local-sqlite-mvp-0.1`  
**State:** extended local prototype; not production-ready.

## Implemented
- SQLite spaces, owner checks, explicit consent, expiry, revocation and audit trail.
- Source hashes, provenance links, epistemic labels, scoped retrieval and versioned corrections.
- Revocation blocks retrieval and removes FTS entries.
- Permanent purge removes memories, versions, source rows and links; SQLite secure-delete is enabled and WAL is checkpointed/truncated.
- Managed derived artifacts retain memory/source lineage. Deleting a memory or purging its consent invalidates linked artifacts and clears stored payload bytes. Invalidated registry records can then be purged.
- JSON export includes derivative lineage metadata but not derivative payloads. Re-import remaps IDs and marks derivative records `reference_only`, requiring regeneration.
- JSON manifest SHA-256, tamper-checked import, fresh consent and preserved version/provenance links.
- AES-256-GCM encrypted backup of a verified SQLite online backup. A short-lived mode-0600 plaintext staging file is removed immediately after encryption; physical erasure on flash is not guaranteed.
- Encrypted restore checks expected archive SHA-256, authenticates AES-GCM, validates SQLite integrity and atomically installs the restored database.
- Random 256-bit backup key generation; caller-managed key storage.

## Validation
The expanded suite contains 21 tests, including provenance, epistemic separation, isolation, correction, consent/revocation, deletion scope, purge, derived-payload invalidation, export/import/tamper detection, encrypted backup round-trip, wrong-key/tamper rejection, recovery interruption, preservation of an existing destination after failed restore, FTS recovery and foreign-key checks. GitHub Actions run **49526134481** passed: **17/17 tests on Python 3.10 and 17/17 on Python 3.12**. NEXA Core CI passed in run **49526134524**. NEXA Core CI run **49525894761** also passed.

## Known gaps / not accepted yet
- The SQLite database itself remains unencrypted at rest. Encrypted-backup staging uses a transient plaintext file, so physical remnants on flash cannot be ruled out.
- Actor IDs are not authentication; consent source_scope, purpose and participant authority are not fully enforced.
- Key storage, key rotation, password-based key derivation and recovery workflow are not implemented. Never store the key in the repository or beside the archive.
- External derivatives in other applications, caches, exported files and old backups cannot be physically erased by this local store. They must be deleted by their owner/connector or crypto-erased by destroying the only backup key.
- Export includes source hashes/metadata, not original source-document bytes.
- Filesystem permissions, backup retention policy and disaster-recovery fault injection need more work.
- No Android package, mobile installation, cloud sync, WhatsApp/Gmail import, audio capture or biometrics.

**Do not store sensitive personal data in this alpha.** No phone installation or phone modification is part of this work.
