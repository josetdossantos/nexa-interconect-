# NEXIRA local implementation status

**Version:** 0.2.0-alpha  
**Branch:** `feature/nexira-local-sqlite-mvp-0.1`  
**State:** extended prototype; not production-ready.

## Implemented
- SQLite schema v1, local spaces and owner checks.
- Explicit consent grants, expiry checks and revocation.
- Source records with SHA-256 content hashes.
- Memory creation with source links and epistemic classification.
- FTS retrieval with read-scope enforcement.
- Versioned corrections and audit events.
- Revocation blocks retrieval and removes indexed text.
- Permanent purge of revoked-consent memory rows, versions, source rows and links, retaining a minimal audit/consent tombstone.
- Individual memory deletion requires explicit `delete` consent.
- JSON export with SHA-256 manifest and integrity-checked re-import into a new space with fresh consent and remapped IDs.
- SQLite online backup, SHA-256 digest, `PRAGMA integrity_check`, and atomic restore.

## Test evidence
The expanded suite now contains 13 tests covering provenance, epistemic separation, space isolation, versioned correction, revocation, scoped deletion, purge, export/import integrity and tamper rejection, backup/restore, persistence, and audit. GitHub Actions run **49522729595** completed successfully: **13/13 tests passed on Python 3.10 and 13/13 on Python 3.12**. The existing NEXA Core CI also passed in run **49522729474**.

## Known gaps / not accepted yet
- Actor IDs are not authentication.
- Consent source_scope, purpose and participant-level authority are stored but not comprehensively enforced.
- Backups are not encrypted; key management and encrypted-at-rest storage are not implemented.
- Export includes source hashes and metadata, not original source-document bytes.
- Filesystem access controls and backup retention policy are not enforced.
- Restore currently validates the expected schema tables and SQLite integrity, but needs broader fault-injection and disaster-recovery testing.
- No Android package, mobile installation, cloud sync, WhatsApp/Gmail import, audio capture or biometrics.

**Do not store sensitive personal data in this alpha.** No phone installation or phone modification is part of this work.
