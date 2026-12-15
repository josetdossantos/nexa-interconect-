# NEXIRA local store

Run from repository root: `python3 -m unittest discover -s tests -v`.

The prototype uses only Python's standard library and SQLite. It supports local memory spaces, explicit consent, source hashes, provenance links, epistemic status, FTS retrieval, versioned correction, consent revocation, permanent purge of revoked-consent memories and source metadata, versioned JSON export with SHA-256 manifest, re-import into a new space with fresh consent, consistent SQLite online backup, backup hash verification, and integrity-checked restore.

**Deletion semantics**
- Revocation immediately blocks retrieval and removes FTS entries; dependent rows are marked `deletion_pending`.
- `purge_revoked_consent` permanently deletes those memories, their versions, source records and links. A minimal consent/audit tombstone remains.
- `delete_memory` requires explicit `delete` scope and removes the memory and its versions/links.

**Portability**
- `export_json` emits a canonical manifest hash. `import_space` verifies it, creates new IDs, preserves provenance links and version history, and requires an explicit new consent grant.
- `backup_to` uses SQLite's online backup API and checks `PRAGMA integrity_check`.
- `restore_backup` verifies the expected SHA-256 when supplied, checks database integrity/schema, and atomically installs the restored file.

**Security boundary:** this remains an alpha, not production-hardened. Actor authentication is external; source-scope/purpose/participant authority need fuller enforcement; backups are not encrypted; filesystem permissions are not enforced by the library; export currently carries source hashes/metadata, not original source documents. Do not store sensitive data in this prototype.
