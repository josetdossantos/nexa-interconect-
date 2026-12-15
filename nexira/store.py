"""NEXIRA local-first memory store (SQLite plus cryptography for encrypted archives)."""
from __future__ import annotations
import hashlib, hmac, json, os, secrets, sqlite3, tempfile, uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

EPISTEMIC = {"reported", "documented", "verified", "inferred", "hypothetical", "opinion"}
SOURCE_TYPES = {"user_statement", "document", "connector", "assistant_generated", "imported_record"}

def now() -> str:
    return datetime.now(timezone.utc).isoformat()

def uid() -> str:
    return str(uuid.uuid4())

def _canonical(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")

def _sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

class NexiraStore:
    """SQLite prototype. Actor ownership is checked; actor IDs are not authentication."""
    def __init__(self, database: str | Path):
        self.database = str(database)
        if self.database != ":memory:":
            Path(self.database).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.database)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("PRAGMA secure_delete=ON")
        self.db.execute("PRAGMA journal_mode=WAL")
        self._migrate()

    def close(self):
        self.db.close()

    @contextmanager
    def _tx(self):
        with self.db:
            yield

    def _migrate(self):
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS schema_meta(version INTEGER NOT NULL);
        INSERT INTO schema_meta(version) SELECT 1 WHERE NOT EXISTS(SELECT 1 FROM schema_meta);
        CREATE TABLE IF NOT EXISTS memory_spaces(
          id TEXT PRIMARY KEY, owner_id TEXT NOT NULL, project_id TEXT, participant_id TEXT,
          label TEXT NOT NULL, created_at TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'active');
        CREATE TABLE IF NOT EXISTS consents(
          id TEXT PRIMARY KEY, owner_id TEXT NOT NULL, space_id TEXT NOT NULL REFERENCES memory_spaces(id),
          subject_id TEXT NOT NULL, source_scope TEXT NOT NULL, purpose TEXT NOT NULL,
          allowed_operations TEXT NOT NULL, granted_at TEXT NOT NULL, expires_at TEXT,
          revoked_at TEXT, status TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS sources(
          id TEXT PRIMARY KEY, space_id TEXT NOT NULL REFERENCES memory_spaces(id),
          source_type TEXT NOT NULL, source_ref TEXT, captured_at TEXT NOT NULL,
          consent_id TEXT NOT NULL REFERENCES consents(id), content_hash TEXT NOT NULL,
          status TEXT NOT NULL DEFAULT 'active');
        CREATE TABLE IF NOT EXISTS memories(
          id TEXT PRIMARY KEY, space_id TEXT NOT NULL REFERENCES memory_spaces(id),
          memory_type TEXT NOT NULL, epistemic_status TEXT NOT NULL, content TEXT NOT NULL,
          confidence REAL, confidence_basis TEXT, occurred_at TEXT, recorded_at TEXT NOT NULL,
          created_by TEXT NOT NULL, consent_id TEXT NOT NULL REFERENCES consents(id),
          current_version INTEGER NOT NULL DEFAULT 1, lifecycle_status TEXT NOT NULL DEFAULT 'active');
        CREATE TABLE IF NOT EXISTS memory_sources(
          memory_id TEXT NOT NULL REFERENCES memories(id), source_id TEXT NOT NULL REFERENCES sources(id),
          role TEXT NOT NULL, PRIMARY KEY(memory_id, source_id));
        CREATE TABLE IF NOT EXISTS memory_versions(
          memory_id TEXT NOT NULL REFERENCES memories(id), version INTEGER NOT NULL,
          content TEXT NOT NULL, epistemic_status TEXT NOT NULL, reason TEXT NOT NULL,
          actor_id TEXT NOT NULL, created_at TEXT NOT NULL, PRIMARY KEY(memory_id, version));
        CREATE TABLE IF NOT EXISTS audit_events(
          id TEXT PRIMARY KEY, actor_id TEXT NOT NULL, space_id TEXT NOT NULL,
          operation TEXT NOT NULL, target_id TEXT, timestamp TEXT NOT NULL,
          result TEXT NOT NULL, metadata_minimized TEXT NOT NULL);
        CREATE VIRTUAL TABLE IF NOT EXISTS memory_fts USING fts5(memory_id UNINDEXED, space_id UNINDEXED, content);
        CREATE TABLE IF NOT EXISTS derived_artifacts(
          id TEXT PRIMARY KEY, space_id TEXT NOT NULL REFERENCES memory_spaces(id),
          kind TEXT NOT NULL, memory_ids TEXT NOT NULL, source_ids TEXT NOT NULL,
          content_hash TEXT NOT NULL, payload BLOB, status TEXT NOT NULL DEFAULT 'active',
          created_at TEXT NOT NULL, invalidated_at TEXT);
        """)
        columns = {row[1] for row in self.db.execute("PRAGMA table_info(derived_artifacts)")}
        if "payload" not in columns:
            self.db.execute("ALTER TABLE derived_artifacts ADD COLUMN payload BLOB")
        self.db.commit()

    def _space(self, space_id, actor):
        row = self.db.execute("SELECT * FROM memory_spaces WHERE id=? AND owner_id=? AND status='active'", (space_id, actor)).fetchone()
        if not row:
            raise PermissionError("space_not_found_or_forbidden")
        return row

    def _audit(self, actor, space, op, target, metadata=None):
        self.db.execute("INSERT INTO audit_events VALUES(?,?,?,?,?,?,?,?)",
            (uid(), actor, space, op, target, now(), "success", json.dumps(metadata or {}, sort_keys=True)))

    def create_space(self, owner_id, label, project_id=None, participant_id=None):
        if not owner_id.strip() or not label.strip():
            raise ValueError("owner_and_label_required")
        sid = uid()
        with self._tx():
            self.db.execute("INSERT INTO memory_spaces VALUES(?,?,?,?,?,?, 'active')",
                (sid, owner_id, project_id, participant_id, label, now()))
            self._audit(owner_id, sid, "create_space", sid)
        return sid

    def grant_consent(self, space_id, actor, subject_id, source_scope, purpose, allowed_operations, expires_at=None):
        self._space(space_id, actor)
        if not all([subject_id, source_scope, purpose]) or not allowed_operations:
            raise ValueError("consent_fields_required")
        cid = uid()
        with self._tx():
            self.db.execute("INSERT INTO consents VALUES(?,?,?,?,?,?,?,?,?,NULL,'active')",
                (cid, actor, space_id, subject_id, source_scope, purpose, json.dumps(sorted(set(allowed_operations))), now(), expires_at))
            self._audit(actor, space_id, "grant_consent", cid)
        return cid

    def _valid_consent(self, consent_id, space_id, actor, operation):
        c = self.db.execute("SELECT * FROM consents WHERE id=? AND space_id=? AND owner_id=? AND status='active'",
                            (consent_id, space_id, actor)).fetchone()
        if not c or c["revoked_at"] or (c["expires_at"] and c["expires_at"] <= now()):
            raise PermissionError("valid_consent_required")
        if operation not in json.loads(c["allowed_operations"]):
            raise PermissionError("consent_operation_not_allowed")
        return c

    def add_source(self, space_id, actor, consent_id, source_type, content, source_ref=None):
        self._space(space_id, actor)
        if source_type not in SOURCE_TYPES:
            raise ValueError("invalid_source_type")
        self._valid_consent(consent_id, space_id, actor, "ingest")
        sid = uid()
        digest = hashlib.sha256(content.encode()).hexdigest()
        with self._tx():
            self.db.execute("INSERT INTO sources VALUES(?,?,?,?,?,?,?,'active')",
                (sid, space_id, source_type, source_ref, now(), consent_id, digest))
            self._audit(actor, space_id, "add_source", sid, {"source_type": source_type, "content_hash": digest})
        return sid

    def remember(self, space_id, actor, consent_id, source_id, content, memory_type="fact",
                 epistemic_status="reported", confidence=None, confidence_basis=None, occurred_at=None):
        self._space(space_id, actor)
        self._valid_consent(consent_id, space_id, actor, "remember")
        if epistemic_status not in EPISTEMIC:
            raise ValueError("invalid_epistemic_status")
        if not isinstance(content, str) or not content.strip():
            raise ValueError("content_required")
        if confidence is not None and not 0 <= float(confidence) <= 1:
            raise ValueError("confidence_out_of_range")
        source = self.db.execute("SELECT * FROM sources WHERE id=? AND space_id=? AND status='active' AND consent_id=?",
                                 (source_id, space_id, consent_id)).fetchone()
        if not source:
            raise PermissionError("active_source_in_same_space_required")
        mid = uid()
        stamp = now()
        with self._tx():
            self.db.execute("INSERT INTO memories VALUES(?,?,?,?,?,?,?,?,?,?,?,1,'active')",
                (mid, space_id, memory_type, epistemic_status, content, confidence, confidence_basis, occurred_at, stamp, actor, consent_id))
            self.db.execute("INSERT INTO memory_sources VALUES(?,?, 'supports')", (mid, source_id))
            self.db.execute("INSERT INTO memory_versions VALUES(?,?,?,?,'initial',?,?)", (mid, 1, content, epistemic_status, actor, stamp))
            self.db.execute("INSERT INTO memory_fts VALUES(?,?,?)", (mid, space_id, content))
            self._audit(actor, space_id, "remember", mid)
        return mid

    def retrieve(self, query, space_id, actor, limit=20):
        self._space(space_id, actor)
        if not query.strip():
            return []
        rows = self.db.execute("""SELECT m.*, s.id source_id, s.source_type, s.source_ref,
            s.captured_at, s.content_hash, c.allowed_operations
            FROM memory_fts f JOIN memories m ON m.id=f.memory_id
            JOIN memory_sources ms ON ms.memory_id=m.id JOIN sources s ON s.id=ms.source_id
            JOIN consents c ON c.id=m.consent_id
            WHERE memory_fts MATCH ? AND f.space_id=? AND m.lifecycle_status='active'
              AND s.status='active' AND c.status='active' AND c.revoked_at IS NULL
            ORDER BY m.recorded_at DESC LIMIT ?""",
            (query.replace('"', '""'), space_id, min(max(int(limit), 1), 100))).fetchall()
        results = []
        for row in rows:
            if "read" not in json.loads(row["allowed_operations"]):
                continue
            item = dict(row)
            item["is_confirmed_fact"] = item["epistemic_status"] == "verified"
            results.append(item)
        with self._tx():
            self._audit(actor, space_id, "retrieve", None, {"result_count": len(results)})
        return results

    def correct(self, memory_id, actor, replacement, reason, epistemic_status=None):
        row = self.db.execute("SELECT * FROM memories WHERE id=? AND lifecycle_status='active'", (memory_id,)).fetchone()
        if not row:
            raise KeyError("memory_not_found")
        self._space(row["space_id"], actor)
        self._valid_consent(row["consent_id"], row["space_id"], actor, "correct")
        status = epistemic_status or row["epistemic_status"]
        if status not in EPISTEMIC or not replacement.strip() or not reason.strip():
            raise ValueError("correction_fields_required")
        version = row["current_version"] + 1
        stamp = now()
        with self._tx():
            self.db.execute("INSERT INTO memory_versions VALUES(?,?,?,?,?,?,?)",
                (memory_id, version, replacement, status, reason, actor, stamp))
            self.db.execute("UPDATE memories SET content=?,epistemic_status=?,current_version=? WHERE id=?",
                (replacement, status, version, memory_id))
            self.db.execute("DELETE FROM memory_fts WHERE memory_id=?", (memory_id,))
            self.db.execute("INSERT INTO memory_fts VALUES(?,?,?)", (memory_id, row["space_id"], replacement))
            self._audit(actor, row["space_id"], "correct", memory_id, {"version": version, "reason": reason})
        return version

    def revoke_consent(self, consent_id, actor):
        c = self.db.execute("SELECT * FROM consents WHERE id=? AND owner_id=?", (consent_id, actor)).fetchone()
        if not c:
            raise PermissionError("consent_not_found_or_forbidden")
        with self._tx():
            self.db.execute("UPDATE consents SET status='revoked',revoked_at=? WHERE id=?", (now(), consent_id))
            self.db.execute("UPDATE sources SET status='revoked' WHERE consent_id=?", (consent_id,))
            self.db.execute("DELETE FROM memory_fts WHERE memory_id IN (SELECT id FROM memories WHERE consent_id=?)", (consent_id,))
            self.db.execute("UPDATE memories SET lifecycle_status='deletion_pending' WHERE consent_id=?", (consent_id,))
            self._audit(actor, c["space_id"], "revoke_consent", consent_id)
        return self.db.execute("SELECT COUNT(*) FROM memories WHERE consent_id=? AND lifecycle_status='deletion_pending'",
                               (consent_id,)).fetchone()[0]

    def purge_revoked_consent(self, consent_id, actor):
        """Permanently remove memory/source content derived under a revoked consent; retain a minimal audit tombstone."""
        c = self.db.execute("SELECT * FROM consents WHERE id=? AND owner_id=? AND status='revoked'",
                            (consent_id, actor)).fetchone()
        if not c:
            raise PermissionError("revoked_consent_required")
        space_id = c["space_id"]
        with self._tx():
            memory_ids = [r["id"] for r in self.db.execute("SELECT id FROM memories WHERE consent_id=?", (consent_id,))]
            source_ids = [r["id"] for r in self.db.execute("SELECT id FROM sources WHERE consent_id=?", (consent_id,))]
            for mid in memory_ids:
                self.db.execute("DELETE FROM memory_fts WHERE memory_id=?", (mid,))
                self.db.execute("DELETE FROM memory_sources WHERE memory_id=?", (mid,))
                self.db.execute("DELETE FROM memory_versions WHERE memory_id=?", (mid,))
            memory_set, source_set = set(memory_ids), set(source_ids)
            artifacts = self.db.execute("SELECT id,memory_ids,source_ids FROM derived_artifacts WHERE space_id=? AND status='active'", (space_id,)).fetchall()
            for artifact in artifacts:
                linked_memories = set(json.loads(artifact["memory_ids"]))
                linked_sources = set(json.loads(artifact["source_ids"]))
                if linked_memories.intersection(memory_set) or linked_sources.intersection(source_set):
                    self.db.execute("UPDATE derived_artifacts SET status='invalidated',invalidated_at=?,payload=NULL WHERE id=?", (now(), artifact["id"]))
            self.db.execute("DELETE FROM memories WHERE consent_id=?", (consent_id,))
            self.db.execute("DELETE FROM sources WHERE consent_id=?", (consent_id,))
            self._audit(actor, space_id, "purge_revoked_consent", consent_id,
                        {"memories_purged": len(memory_ids), "sources_purged": len(source_ids)})
        self.db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        return {"memories_purged": len(memory_ids), "sources_purged": len(source_ids), "audit_retained": True}

    def delete_memory(self, memory_id, actor):
        row = self.db.execute("SELECT * FROM memories WHERE id=? AND lifecycle_status='active'", (memory_id,)).fetchone()
        if not row:
            return False
        self._space(row["space_id"], actor)
        self._valid_consent(row["consent_id"], row["space_id"], actor, "delete")
        with self._tx():
            self.db.execute("DELETE FROM memory_fts WHERE memory_id=?", (memory_id,))
            artifacts = self.db.execute("SELECT id,memory_ids FROM derived_artifacts WHERE space_id=? AND status='active'", (row["space_id"],)).fetchall()
            for artifact in artifacts:
                if memory_id in json.loads(artifact["memory_ids"]):
                    self.db.execute("UPDATE derived_artifacts SET status='invalidated',invalidated_at=?,payload=NULL WHERE id=?", (now(), artifact["id"]))
            self.db.execute("DELETE FROM memory_sources WHERE memory_id=?", (memory_id,))
            self.db.execute("DELETE FROM memory_versions WHERE memory_id=?", (memory_id,))
            self.db.execute("DELETE FROM memories WHERE id=?", (memory_id,))
            self._audit(actor, row["space_id"], "delete_memory", memory_id)
        self.db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        return True

    @staticmethod
    def generate_backup_key() -> bytes:
        """Generate a 256-bit key. The caller must store it separately and securely."""
        return AESGCM.generate_key(bit_length=256)

    def register_derived_artifact(self, space_id, actor, kind, memory_ids, source_ids, content_hash, payload=None):
        self._space(space_id, actor)
        memory_ids, source_ids = sorted(set(memory_ids)), sorted(set(source_ids))
        if not kind.strip() or not (memory_ids or source_ids):
            raise ValueError("artifact_lineage_required")
        if payload is not None:
            payload = bytes(payload)
            actual_content_hash = hashlib.sha256(payload).hexdigest()
            if content_hash and not hmac.compare_digest(actual_content_hash, content_hash):
                raise ValueError("artifact_payload_hash_mismatch")
            content_hash = actual_content_hash
        if not content_hash:
            raise ValueError("artifact_content_hash_required")
        for mid in memory_ids:
            row = self.db.execute("SELECT 1 FROM memories WHERE id=? AND space_id=? AND lifecycle_status='active'", (mid, space_id)).fetchone()
            if not row: raise ValueError("artifact_memory_lineage_invalid")
        for sid in source_ids:
            row = self.db.execute("SELECT 1 FROM sources WHERE id=? AND space_id=? AND status='active'", (sid, space_id)).fetchone()
            if not row: raise ValueError("artifact_source_lineage_invalid")
        artifact_id = uid()
        with self._tx():
            self.db.execute("INSERT INTO derived_artifacts(id,space_id,kind,memory_ids,source_ids,content_hash,payload,status,created_at,invalidated_at) VALUES(?,?,?,?,?,?,?,'active',?,NULL)",
                (artifact_id, space_id, kind, json.dumps(memory_ids), json.dumps(source_ids), content_hash, payload, now()))
            self._audit(actor, space_id, "register_derived_artifact", artifact_id, {"kind": kind})
        return artifact_id

    def list_invalidated_artifacts(self, space_id, actor):
        self._space(space_id, actor)
        return [dict(r) for r in self.db.execute(
            "SELECT id,kind,memory_ids,source_ids,content_hash,status,created_at,invalidated_at FROM derived_artifacts WHERE space_id=? AND status='invalidated' ORDER BY invalidated_at",
            (space_id,))]

    def purge_invalidated_artifact_record(self, artifact_id, actor):
        row = self.db.execute("SELECT * FROM derived_artifacts WHERE id=? AND status='invalidated'", (artifact_id,)).fetchone()
        if not row: return False
        self._space(row["space_id"], actor)
        with self._tx():
            self.db.execute("DELETE FROM derived_artifacts WHERE id=?", (artifact_id,))
            self._audit(actor, row["space_id"], "purge_derived_artifact_record", artifact_id)
        return True

    def backup_encrypted_to(self, destination, key: bytes):
        """AES-256-GCM encrypted SQLite backup; plaintext staging is short-lived and mode 0600."""
        if len(key) != 32: raise ValueError("aes256_key_must_be_32_bytes")
        destination = Path(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        fd, plain_name = tempfile.mkstemp(prefix="nexira-plain-", suffix=".sqlite", dir=str(destination.parent))
        os.close(fd)
        try:
            meta = self.backup_to(plain_name)
            plaintext = Path(plain_name).read_bytes()
            nonce = secrets.token_bytes(12)
            aad = b"NEXIRA-ENC-BACKUP-v1"
            ciphertext = AESGCM(key).encrypt(nonce, plaintext, aad)
            temporary = destination.with_name(destination.name + ".tmp")
            try:
                temporary.write_bytes(aad + nonce + ciphertext)
                os.replace(temporary, destination)
            finally:
                try: temporary.unlink()
                except FileNotFoundError: pass
            return {"path": str(destination), "sha256": _sha256_file(destination),
                    "bytes": destination.stat().st_size, "encryption": "AES-256-GCM",
                    "integrity": "authenticated", "plaintext_backup_sha256": meta["sha256"]}
        finally:
            try: os.remove(plain_name)
            except FileNotFoundError: pass

    @staticmethod
    def restore_encrypted_backup(source, destination, key: bytes, expected_sha256: str):
        """Authenticate encrypted archive, then verify and atomically restore SQLite."""
        if len(key) != 32: raise ValueError("aes256_key_must_be_32_bytes")
        source = Path(source)
        actual_hash = _sha256_file(source)
        if not expected_sha256 or not hmac.compare_digest(actual_hash, expected_sha256):
            raise ValueError("encrypted_backup_sha256_mismatch")
        blob = source.read_bytes()
        aad = b"NEXIRA-ENC-BACKUP-v1"
        if not blob.startswith(aad) or len(blob) < len(aad) + 12 + 16:
            raise ValueError("encrypted_backup_format_invalid")
        nonce = blob[len(aad):len(aad)+12]
        plaintext = AESGCM(key).decrypt(nonce, blob[len(aad)+12:], aad)
        destination = Path(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        fd, plain_name = tempfile.mkstemp(prefix="nexira-restore-", suffix=".sqlite", dir=str(destination.parent))
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(plaintext)
            plain_hash = _sha256_file(plain_name)
            result = NexiraStore.restore_backup(plain_name, destination, plain_hash)
            result.update({"encryption": "AES-256-GCM", "authenticated": True})
            return result
        finally:
            try: os.remove(plain_name)
            except FileNotFoundError: pass

    def export_space(self, space_id, actor):
        self._space(space_id, actor)
        denied = self.db.execute("""SELECT 1 FROM memories m JOIN consents c ON c.id=m.consent_id
            WHERE m.space_id=? AND m.lifecycle_status='active' AND c.status='active'
            AND c.revoked_at IS NULL AND c.allowed_operations NOT LIKE '%"export"%' LIMIT 1""", (space_id,)).fetchone()
        if denied:
            raise PermissionError("export_consent_required")
        payload = {
            "schema_version": 1,
            "space": dict(self.db.execute("SELECT * FROM memory_spaces WHERE id=?", (space_id,)).fetchone()),
            "memories": [dict(r) for r in self.db.execute("SELECT * FROM memories WHERE space_id=? AND lifecycle_status='active'", (space_id,))],
            "sources": [dict(r) for r in self.db.execute("SELECT * FROM sources WHERE space_id=? AND status='active'", (space_id,))],
            "memory_sources": [dict(r) for r in self.db.execute("""SELECT ms.* FROM memory_sources ms
                JOIN memories m ON m.id=ms.memory_id WHERE m.space_id=?""", (space_id,))],
            "versions": [dict(r) for r in self.db.execute("""SELECT v.* FROM memory_versions v
                JOIN memories m ON m.id=v.memory_id WHERE m.space_id=?""", (space_id,))],
            "derived_artifacts": [dict(r) for r in self.db.execute(
                "SELECT id,space_id,kind,memory_ids,source_ids,content_hash,status,created_at,invalidated_at FROM derived_artifacts WHERE space_id=? AND status IN ('active','reference_only')", (space_id,))]
        }
        payload["manifest_sha256"] = hashlib.sha256(_canonical(payload)).hexdigest()
        return payload

    def export_encrypted_to(self, space_id, actor, destination, key: bytes):
        """Write an authenticated encrypted portable export; plaintext exists only in memory."""
        if len(key) != 32: raise ValueError("aes256_key_must_be_32_bytes")
        plaintext = self.export_json(space_id, actor).encode("utf-8")
        nonce = secrets.token_bytes(12)
        aad = b"NEXIRA-ENC-EXPORT-v1"
        ciphertext = AESGCM(key).encrypt(nonce, plaintext, aad)
        destination = Path(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        fd, temporary_name = tempfile.mkstemp(prefix="nexira-export-", suffix=".tmp", dir=str(destination.parent))
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(aad + nonce + ciphertext)
            os.replace(temporary_name, destination)
        finally:
            try: os.remove(temporary_name)
            except FileNotFoundError: pass
        return {"path": str(destination), "sha256": _sha256_file(destination),
                "bytes": destination.stat().st_size, "encryption": "AES-256-GCM",
                "integrity": "authenticated"}

    def import_encrypted_space(self, source, actor, label, allowed_operations, key: bytes,
                               expected_sha256: str, project_id=None, participant_id=None):
        """Authenticate encrypted portable export, then validate its inner manifest and import."""
        if len(key) != 32: raise ValueError("aes256_key_must_be_32_bytes")
        source = Path(source)
        actual_hash = _sha256_file(source)
        if not expected_sha256 or not hmac.compare_digest(actual_hash, expected_sha256):
            raise ValueError("encrypted_export_sha256_mismatch")
        blob = source.read_bytes()
        aad = b"NEXIRA-ENC-EXPORT-v1"
        if not blob.startswith(aad) or len(blob) < len(aad) + 12 + 16:
            raise ValueError("encrypted_export_format_invalid")
        nonce = blob[len(aad):len(aad)+12]
        plaintext = AESGCM(key).decrypt(nonce, blob[len(aad)+12:], aad)
        return self.import_space(plaintext.decode("utf-8"), actor, label, allowed_operations,
                                 project_id, participant_id)

    def export_json(self, space_id, actor):
        return json.dumps(self.export_space(space_id, actor), ensure_ascii=False, sort_keys=True, indent=2)

    def import_space(self, exported, actor, label, allowed_operations, project_id=None, participant_id=None):
        """Import an authenticated-by-hash export into a new space with a fresh explicit consent."""
        payload = json.loads(exported) if isinstance(exported, str) else dict(exported)
        supplied_hash = payload.pop("manifest_sha256", None)
        actual_hash = hashlib.sha256(_canonical(payload)).hexdigest()
        if not supplied_hash or not hmac.compare_digest(str(supplied_hash), actual_hash):
            raise ValueError("export_manifest_integrity_failed")
        if payload.get("schema_version") != 1:
            raise ValueError("unsupported_export_schema")
        for key in ("space", "memories", "sources", "memory_sources", "versions"):
            if key not in payload:
                raise ValueError("export_missing_" + key)
        space = self.create_space(actor, label, project_id, participant_id)
        consent = self.grant_consent(space, actor, actor, "verified_export_import",
            "restore user-selected NEXIRA export", allowed_operations)
        source_map = {}
        memory_map = {}
        with self._tx():
            for source in payload["sources"]:
                new_id = uid()
                source_map[source["id"]] = new_id
                self.db.execute("INSERT INTO sources VALUES(?,?,?,?,?,?,?,'active')",
                    (new_id, space, "imported_record", source.get("source_ref") or source["id"],
                     source.get("captured_at") or now(), consent, source["content_hash"]))
            for memory in payload["memories"]:
                new_id = uid()
                memory_map[memory["id"]] = new_id
                self.db.execute("INSERT INTO memories VALUES(?,?,?,?,?,?,?,?,?,?,?,?,'active')",
                    (new_id, space, memory["memory_type"], memory["epistemic_status"], memory["content"],
                     memory.get("confidence"), memory.get("confidence_basis"), memory.get("occurred_at"),
                     memory.get("recorded_at") or now(), actor, consent, int(memory.get("current_version", 1))))
                self.db.execute("INSERT INTO memory_fts VALUES(?,?,?)", (new_id, space, memory["content"]))
            for link in payload["memory_sources"]:
                if link["memory_id"] in memory_map and link["source_id"] in source_map:
                    self.db.execute("INSERT INTO memory_sources VALUES(?,?,?)",
                        (memory_map[link["memory_id"]], source_map[link["source_id"]], link["role"]))
            for version in payload["versions"]:
                if version["memory_id"] in memory_map:
                    self.db.execute("INSERT INTO memory_versions VALUES(?,?,?,?,?,?,?)",
                        (memory_map[version["memory_id"]], version["version"], version["content"],
                         version["epistemic_status"], version["reason"], actor, version["created_at"]))
            imported_artifacts = 0
            for artifact in payload.get("derived_artifacts", []):
                linked_memories = [memory_map[mid] for mid in json.loads(artifact["memory_ids"]) if mid in memory_map]
                linked_sources = [source_map[sid] for sid in json.loads(artifact["source_ids"]) if sid in source_map]
                if not linked_memories and not linked_sources:
                    continue
                self.db.execute("INSERT INTO derived_artifacts(id,space_id,kind,memory_ids,source_ids,content_hash,payload,status,created_at,invalidated_at) VALUES(?,?,?,?,?,?,NULL,'reference_only',?,NULL)",
                    (uid(), space, artifact["kind"], json.dumps(linked_memories),
                     json.dumps(linked_sources), artifact["content_hash"], now()))
                imported_artifacts += 1
            self._audit(actor, space, "import_space", space,
                        {"memories_imported": len(memory_map), "sources_imported": len(source_map),
                         "derived_artifacts_imported": imported_artifacts})
        return {"space_id": space, "consent_id": consent, "memories_imported": len(memory_map),
                "sources_imported": len(source_map), "derived_artifacts_imported": imported_artifacts,
                "manifest_sha256": supplied_hash}

    def backup_to(self, destination):
        """Create a consistent SQLite online backup and verify its integrity and digest."""
        destination = Path(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        target = sqlite3.connect(str(destination))
        try:
            self.db.backup(target)
            check = target.execute("PRAGMA integrity_check").fetchone()[0]
            if check != "ok":
                raise sqlite3.DatabaseError("backup_integrity_check_failed:" + str(check))
        finally:
            target.close()
        return {"path": str(destination), "sha256": _sha256_file(destination),
                "bytes": destination.stat().st_size, "integrity": "ok"}

    @staticmethod
    def restore_backup(source, destination, expected_sha256):
        """Validate a complete backup, stage it beside the target, then atomically replace."""
        source = Path(source)
        destination = Path(destination)
        if not source.is_file():
            raise FileNotFoundError("backup_not_found")
        actual_hash = _sha256_file(source)
        if not expected_sha256 or not hmac.compare_digest(actual_hash, expected_sha256):
            raise ValueError("backup_sha256_mismatch")
        probe = sqlite3.connect("file:" + str(source.resolve()) + "?mode=ro", uri=True)
        try:
            integrity = probe.execute("PRAGMA integrity_check").fetchone()[0]
            if integrity != "ok":
                raise sqlite3.DatabaseError("backup_integrity_check_failed:" + str(integrity))
            tables = {r[0] for r in probe.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            required = {"memory_spaces", "consents", "sources", "memories", "memory_sources",
                        "memory_versions", "audit_events", "schema_meta", "derived_artifacts", "memory_fts"}
            if not required.issubset(tables):
                raise sqlite3.DatabaseError("backup_schema_incomplete")
            violations = probe.execute("PRAGMA foreign_key_check").fetchall()
            if violations:
                raise sqlite3.DatabaseError("backup_foreign_key_check_failed")
            schema_version = probe.execute("SELECT MAX(version) FROM schema_meta").fetchone()[0]
            if schema_version != 1:
                raise sqlite3.DatabaseError("backup_schema_version_unsupported")
        finally:
            probe.close()
        destination.parent.mkdir(parents=True, exist_ok=True)
        fd, temporary_name = tempfile.mkstemp(prefix=destination.name + ".restore-", suffix=".tmp",
                                               dir=str(destination.parent))
        os.close(fd)
        try:
            src = sqlite3.connect("file:" + str(source.resolve()) + "?mode=ro", uri=True)
            dst = sqlite3.connect(temporary_name)
            try:
                src.backup(dst)
                if dst.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                    raise sqlite3.DatabaseError("restored_database_integrity_failed")
                if dst.execute("PRAGMA foreign_key_check").fetchall():
                    raise sqlite3.DatabaseError("restored_database_foreign_key_check_failed")
                restored_tables = {r[0] for r in dst.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                if not required.issubset(restored_tables):
                    raise sqlite3.DatabaseError("restored_database_schema_incomplete")
            finally:
                dst.close()
                src.close()
            os.replace(temporary_name, destination)
        finally:
            try:
                os.remove(temporary_name)
            except FileNotFoundError:
                pass
        return {"path": str(destination), "sha256": _sha256_file(destination),
                "bytes": destination.stat().st_size, "integrity": "ok", "foreign_keys": "ok",
                "schema": "complete"}

    def audit_log(self, space_id, actor):
        self._space(space_id, actor)
        return [dict(r) for r in self.db.execute(
            "SELECT * FROM audit_events WHERE space_id=? ORDER BY timestamp", (space_id,))]
