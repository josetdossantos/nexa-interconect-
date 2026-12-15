# NEXIRA local store

Run from repository root: `python3 -m unittest discover -s tests -v`.

The prototype uses only Python's standard library and SQLite. It is not production-hardened. It currently supports spaces, consent grants/revocation, source hashes, memory records, FTS retrieval, provenance links, correction versions, JSON-compatible export data, and audit events.

**Known gaps before real personal data:** authenticate actors outside the library; enforce consent source_scope/purpose and participant-level authority; implement a reviewed encrypted backup/restore flow; implement export re-import; purge all dependent data and FTS records on approved deletion; add integrity verification and migrations beyond schema v1; validate platform file permissions. Revocation marks dependent memories deletion_pending and blocks retrieval; it does not silently erase history. Do not store sensitive data in this prototype.
