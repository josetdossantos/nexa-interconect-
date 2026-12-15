# NEXIRA local implementation status

**Version:** 0.1.0-alpha  
**Branch:** `feature/nexira-local-sqlite-mvp-0.1`  
**State:** implementation started; not production-ready.

## Implemented in this branch
- SQLite schema v1 and local database initialization.
- Memory spaces with owner checks.
- Explicit consent grants, expiration checks and revocation.
- Source records with SHA-256 content hashes.
- Memory creation with source linkage and epistemic classification.
- SQLite FTS5 text retrieval, with read-scope enforcement.
- Versioned corrections.
- JSON-compatible export payload and audit log.
- Memory deletion from the active database and FTS index.

## Local test evidence
The implementation was exercised in a local Python runtime with **10 unit tests passing**:
- create/retrieve and provenance;
- inferred memory is not treated as verified fact;
- space isolation;
- versioned correction;
- revocation blocks retrieval;
- export and audit;
- deletion;
- revoked consent blocks ingestion;
- read permission is required;
- persistence after closing and reopening the database.

GitHub Actions run **49521497040** completed successfully for Python 3.10 and 3.12. The local run and CI run both passed the same 10-test suite.

## Known gaps / not accepted yet
- Authentication is external; actor IDs are not identity proof.
- Consent source scope, purpose and participant-level authority are stored but not yet fully enforced.
- Revocation marks dependent memories `deletion_pending` and removes them from retrieval; a complete user-directed purge workflow is still required.
- Encrypted backup/restore and restore verification are not implemented.
- Export payload exists, but re-import with identity/provenance preservation is not implemented.
- Attachment storage and derived-data cleanup are not implemented.
- SQLite FTS5 availability and filesystem permissions must be verified on each target environment.
- No Android package, mobile installation, cloud sync, WhatsApp/Gmail import, audio capture or biometrics.

**Do not store sensitive personal data in this alpha.** No phone installation or phone modification is part of this work.
