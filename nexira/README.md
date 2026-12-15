# NEXIRA local store

Run from repository root: `python3 -m pip install -r requirements.txt && python3 -m unittest discover -s tests -v`.

The prototype uses SQLite plus the `cryptography` package for authenticated encrypted archives. It supports local memory spaces, explicit consent, source hashes, provenance links, epistemic status, FTS retrieval, versioned correction, consent revocation, managed derived-artifact lineage, permanent purge, versioned JSON export/re-import, and encrypted database backup/restore.

## Deletion and derived data
- Revocation immediately blocks retrieval and removes FTS entries; dependent memories are marked `deletion_pending`.
- `purge_revoked_consent` permanently deletes those memories, their versions, source records and links. It invalidates every registered derivative linked to those memory/source IDs and clears its stored payload.
- `delete_memory` requires explicit `delete` scope and invalidates/clears payloads of linked derivatives.
- SQLite `secure_delete` is enabled and WAL is checkpointed/truncated after deletion.
- `list_invalidated_artifacts` exposes derivative records that downstream systems must clean up. `purge_invalidated_artifact_record` then removes the minimal registry row.
- Export contains lineage metadata only, never derivative payload bytes. Re-import marks those records `reference_only`; the derivative must be rebuilt from the imported memory data.

## Portability and encrypted backups
- `export_json` emits a canonical SHA-256 manifest (plaintext; use only when appropriate). `import_space` verifies it, remaps IDs, preserves provenance and version history, and requires a fresh consent grant.
- `export_encrypted_to` and `import_encrypted_space` protect portable exports with AES-256-GCM; the plaintext JSON remains in memory only and the inner manifest is also verified.
- `generate_backup_key` creates a random 256-bit key. The caller must store it separately in a secure key store; NEXIRA never writes the key beside the archive.
- `backup_encrypted_to` creates a verified SQLite online backup in a short-lived mode-0600 staging file, then encrypts it with AES-256-GCM (authenticated encryption) and removes the staging file immediately. Flash storage cannot guarantee forensic erasure of the staging file's old blocks.
- `restore_encrypted_backup` checks the archive SHA-256, authenticates/decrypts with AES-GCM, validates SQLite integrity, and atomically installs the restored database.
- Losing the key makes the archive unrecoverable. Destroying the key can crypto-erase retained encrypted backup copies, provided no duplicate key exists.

## Security boundary
This remains an alpha, not production-hardened. The active SQLite database itself is not encrypted at rest. The encrypted-backup flow briefly stages a plaintext SQLite backup in a mode-0600 temporary file before encryption; this is removed immediately, but physical erasure on flash is not guaranteed. Actor IDs are not authentication; consent source_scope/purpose/participant authority need fuller enforcement; key lifecycle/rotation and encrypted key storage are not implemented. Registered derivatives stored in this database are cleared; external files/caches held by other apps are only marked invalidated and require their owner/connector to erase them. Exports contain source hashes and metadata, not original source documents. Do not store sensitive data in this prototype.
