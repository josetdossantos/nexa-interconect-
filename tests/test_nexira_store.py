import hashlib, json, tempfile, unittest
from unittest.mock import patch
from pathlib import Path
from nexira.store import NexiraStore

OPS=["ingest","remember","correct","read","export","delete"]
class NexiraStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.db_path=self.root/"memory.sqlite"
        self.store=NexiraStore(self.db_path)
        self.actor="owner-1"
        self.space=self.store.create_space(self.actor,"Projeto teste")
        self.consent=self.store.grant_consent(self.space,self.actor,self.actor,"manual","memory",OPS)
        self.source=self.store.add_source(self.space,self.actor,self.consent,"user_statement","A decisão foi documentada.")
    def tearDown(self):
        try: self.store.close()
        except Exception: pass
        self.tmp.cleanup()
    def test_create_retrieve_with_provenance(self):
        mid=self.store.remember(self.space,self.actor,self.consent,self.source,"A decisão foi documentada.")
        result=self.store.retrieve("documentada",self.space,self.actor)
        self.assertEqual(result[0]["id"],mid); self.assertEqual(result[0]["source_id"],self.source)
        self.assertEqual(result[0]["epistemic_status"],"reported")
    def test_inference_is_not_confirmed_fact(self):
        self.store.remember(self.space,self.actor,self.consent,self.source,"Talvez seja verdade","fact","inferred")
        self.assertFalse(self.store.retrieve("Talvez",self.space,self.actor)[0]["is_confirmed_fact"])
    def test_space_isolation(self):
        other=self.store.create_space("other","Privado")
        with self.assertRaises(PermissionError): self.store.retrieve("decisão",other,self.actor)
    def test_correction_is_versioned(self):
        mid=self.store.remember(self.space,self.actor,self.consent,self.source,"Versão inicial")
        self.assertEqual(self.store.correct(mid,self.actor,"Versão corrigida","correção do titular"),2)
        self.assertEqual(self.store.retrieve("corrigida",self.space,self.actor)[0]["current_version"],2)
    def test_revocation_blocks_retrieval(self):
        self.store.remember(self.space,self.actor,self.consent,self.source,"Memória revogável")
        self.store.revoke_consent(self.consent,self.actor)
        self.assertEqual(self.store.retrieve("revogável",self.space,self.actor),[])
    def test_export_and_audit(self):
        self.store.remember(self.space,self.actor,self.consent,self.source,"Exportável")
        self.assertEqual(len(self.store.export_space(self.space,self.actor)["memories"]),1)
        self.assertTrue(self.store.audit_log(self.space,self.actor))
    def test_delete_requires_consent_and_removes_content(self):
        restricted_space=self.store.create_space(self.actor,"Sem permissão de exclusão")
        restricted_consent=self.store.grant_consent(restricted_space,self.actor,self.actor,"manual","read only",["ingest","remember","read"])
        restricted_source=self.store.add_source(restricted_space,self.actor,restricted_consent,"user_statement","não apagar")
        restricted_memory=self.store.remember(restricted_space,self.actor,restricted_consent,restricted_source,"Memória protegida")
        with self.assertRaises(PermissionError): self.store.delete_memory(restricted_memory,self.actor)
        mid=self.store.remember(self.space,self.actor,self.consent,self.source,"Apagar isto")
        self.assertTrue(self.store.delete_memory(mid,self.actor))
        self.assertEqual(self.store.retrieve("Apagar",self.space,self.actor),[])
    def test_no_consent_no_ingestion(self):
        self.store.revoke_consent(self.consent,self.actor)
        with self.assertRaises(PermissionError):
            self.store.add_source(self.space,self.actor,self.consent,"user_statement","bloqueado")
    def test_read_scope_is_required(self):
        space=self.store.create_space(self.actor,"Somente ingestão")
        consent=self.store.grant_consent(space,self.actor,self.actor,"manual","ingest-only",["ingest","remember"])
        source=self.store.add_source(space,self.actor,consent,"user_statement","segredo")
        self.store.remember(space,self.actor,consent,source,"memória sem leitura")
        self.assertEqual(self.store.retrieve("leitura",space,self.actor),[])
    def test_persistence_after_reopen(self):
        self.store.remember(self.space,self.actor,self.consent,self.source,"Persistência confirmada")
        self.store.close()
        reopened=NexiraStore(self.db_path)
        try: self.assertEqual(reopened.retrieve("Persistência",self.space,self.actor)[0]["content"],"Persistência confirmada")
        finally: reopened.close()
    def test_revoked_consent_can_be_permanently_purged(self):
        self.store.remember(self.space,self.actor,self.consent,self.source,"Apagar definitivamente")
        self.store.revoke_consent(self.consent,self.actor)
        result=self.store.purge_revoked_consent(self.consent,self.actor)
        self.assertEqual(result["memories_purged"],1)
        self.assertEqual(result["sources_purged"],1)
        self.assertEqual(self.store.db.execute("SELECT COUNT(*) FROM memories WHERE consent_id=?",(self.consent,)).fetchone()[0],0)
        self.assertEqual(self.store.db.execute("SELECT COUNT(*) FROM sources WHERE consent_id=?",(self.consent,)).fetchone()[0],0)
        self.assertTrue(any(e["operation"]=="purge_revoked_consent" for e in self.store.audit_log(self.space,self.actor)))
    def test_export_import_round_trip_and_tamper_detection(self):
        mid=self.store.remember(self.space,self.actor,self.consent,self.source,"Memória para transportar")
        self.store.correct(mid,self.actor,"Memória corrigida para transportar","correção")
        self.store.register_derived_artifact(self.space,self.actor,"summary",[mid],[self.source],hashlib.sha256(b"private derived bytes").hexdigest(),payload=b"private derived bytes")
        archive=self.store.export_json(self.space,self.actor)
        imported=self.store.import_space(archive,self.actor,"Restaurado",OPS)
        self.assertEqual(imported["memories_imported"],1)
        self.assertEqual(imported["derived_artifacts_imported"],1)
        self.assertNotIn("private derived bytes",archive)
        imported_artifact=self.store.db.execute("SELECT * FROM derived_artifacts WHERE space_id=?",(imported["space_id"],)).fetchone()
        self.assertIsNotNone(imported_artifact)
        self.assertEqual(imported_artifact["status"],"reference_only")
        self.assertIsNone(imported_artifact["payload"])
        self.assertNotIn(mid,json.loads(imported_artifact["memory_ids"]))
        result=self.store.retrieve("corrigida",imported["space_id"],self.actor)
        self.assertEqual(result[0]["content"],"Memória corrigida para transportar")
        self.assertEqual(result[0]["current_version"],2)
        changed=json.loads(archive); changed["memories"][0]["content"]="conteúdo adulterado"
        with self.assertRaises(ValueError): self.store.import_space(changed,self.actor,"Adulterado",OPS)
    def test_derived_artifact_is_invalidated_after_source_purge(self):
        mid=self.store.remember(self.space,self.actor,self.consent,self.source,"Base de derivação")
        artifact=self.store.register_derived_artifact(self.space,self.actor,"summary",[mid],[self.source],hashlib.sha256(b"derived private").hexdigest(),payload=b"derived private")
        self.store.revoke_consent(self.consent,self.actor)
        self.store.purge_revoked_consent(self.consent,self.actor)
        pending=self.store.list_invalidated_artifacts(self.space,self.actor)
        self.assertEqual([item["id"] for item in pending],[artifact])
        stored=self.store.db.execute("SELECT payload FROM derived_artifacts WHERE id=?",(artifact,)).fetchone()
        self.assertIsNone(stored["payload"])
        self.assertTrue(self.store.purge_invalidated_artifact_record(artifact,self.actor))
        self.assertEqual(self.store.list_invalidated_artifacts(self.space,self.actor),[])
    def test_encrypted_export_round_trip_and_tamper_detection(self):
        self.store.remember(self.space,self.actor,self.consent,self.source,"Export privado confidencial")
        key=NexiraStore.generate_backup_key()
        archive=self.root/"memory-export.nxenc"
        meta=self.store.export_encrypted_to(self.space,self.actor,archive,key)
        self.assertNotIn(b"Export privado confidencial",archive.read_bytes())
        imported=self.store.import_encrypted_space(archive,self.actor,"Export restaurado",OPS,key,meta["sha256"])
        restored=self.store.retrieve("confidencial",imported["space_id"],self.actor)
        self.assertEqual(restored[0]["content"],"Export privado confidencial")
        tampered=bytearray(archive.read_bytes()); tampered[-1] ^= 1
        archive.write_bytes(tampered)
        with self.assertRaises(ValueError):
            self.store.import_encrypted_space(archive,self.actor,"Export adulterado",OPS,key,meta["sha256"])

    def test_encrypted_backup_round_trip_and_wrong_key(self):
        self.store.remember(self.space,self.actor,self.consent,self.source,"Conteúdo protegido por AES")
        key=NexiraStore.generate_backup_key()
        archive=self.root/"memory.nxenc"
        meta=self.store.backup_encrypted_to(archive,key)
        self.assertEqual(meta["encryption"],"AES-256-GCM")
        self.assertNotIn(b"SQLite format 3",archive.read_bytes())
        restored=self.root/"encrypted-restored.sqlite"
        result=NexiraStore.restore_encrypted_backup(archive,restored,key,meta["sha256"])
        self.assertTrue(result["authenticated"])
        copy=NexiraStore(restored)
        try: self.assertEqual(copy.retrieve("AES",self.space,self.actor)[0]["content"],"Conteúdo protegido por AES")
        finally: copy.close()
        with self.assertRaises(Exception):
            NexiraStore.restore_encrypted_backup(archive,self.root/"wrong-key.sqlite",b"x"*32,meta["sha256"])
    def test_encrypted_backup_tamper_is_rejected(self):
        key=NexiraStore.generate_backup_key()
        archive=self.root/"tamper.nxenc"
        meta=self.store.backup_encrypted_to(archive,key)
        raw=bytearray(archive.read_bytes()); raw[-1] ^= 1; archive.write_bytes(raw)
        with self.assertRaises(ValueError):
            NexiraStore.restore_encrypted_backup(archive,self.root/"tampered.sqlite",key,meta["sha256"])

    def test_backup_interruption_preserves_previous_archive_and_cleans_plaintext(self):
        key=NexiraStore.generate_backup_key()
        archive=self.root/"stable-backup.nxenc"
        archive.write_bytes(b"previous-good-archive")
        with patch.object(self.store,"backup_to",side_effect=RuntimeError("simulated_power_loss")):
            with self.assertRaises(RuntimeError):
                self.store.backup_encrypted_to(archive,key)
        self.assertEqual(archive.read_bytes(),b"previous-good-archive")
        self.assertEqual(list(self.root.glob("nexira-plain-*")),[])
        self.assertEqual(list(self.root.glob("stable-backup.nxenc.tmp")),[])

    def test_restore_rejects_incomplete_sqlite_without_touching_destination(self):
        damaged=self.root/"incomplete.sqlite"
        damaged.write_bytes(b"not-a-complete-sqlite-backup")
        expected=hashlib.sha256(damaged.read_bytes()).hexdigest()
        destination=self.root/"production.sqlite"
        destination.write_bytes(b"known-good-destination")
        with self.assertRaises(Exception):
            NexiraStore.restore_backup(damaged,destination,expected)
        self.assertEqual(destination.read_bytes(),b"known-good-destination")
        self.assertEqual(list(self.root.glob("production.sqlite.restore-*")),[])

    def test_encrypted_restore_authentication_failure_preserves_destination(self):
        key=NexiraStore.generate_backup_key()
        archive=self.root/"auth-failure.nxenc"
        meta=self.store.backup_encrypted_to(archive,key)
        raw=bytearray(archive.read_bytes())
        raw[-1] ^= 0x40
        archive.write_bytes(raw)
        expected=hashlib.sha256(archive.read_bytes()).hexdigest()
        destination=self.root/"must-survive.sqlite"
        destination.write_bytes(b"known-good-destination")
        with self.assertRaises(Exception):
            NexiraStore.restore_encrypted_backup(archive,destination,key,expected)
        self.assertEqual(destination.read_bytes(),b"known-good-destination")
        self.assertEqual(list(self.root.glob("nexira-restore-*")),[])

    def test_restore_backup_reopens_with_fts_and_foreign_keys(self):
        mid=self.store.remember(self.space,self.actor,self.consent,self.source,"Restaurar índice e relações")
        backup=self.root/"verified.sqlite"
        meta=self.store.backup_to(backup)
        destination=self.root/"reopened.sqlite"
        result=NexiraStore.restore_backup(backup,destination,meta["sha256"])
        self.assertEqual(result["foreign_keys"],"ok")
        self.assertEqual(result["schema"],"complete")
        copy=NexiraStore(destination)
        try:
            restored=copy.retrieve("relações",self.space,self.actor)
            self.assertEqual(restored[0]["id"],mid)
            self.assertEqual(copy.db.execute("PRAGMA foreign_key_check").fetchall(),[])
        finally:
            copy.close()

    def test_backup_restore_and_hash_verification(self):
        self.store.remember(self.space,self.actor,self.consent,self.source,"Backup verificável")
        backup=self.root/"nexira.backup.sqlite"
        meta=self.store.backup_to(backup)
        restored=self.root/"restored.sqlite"
        result=NexiraStore.restore_backup(backup,restored,meta["sha256"])
        self.assertEqual(result["integrity"],"ok")
        copy=NexiraStore(restored)
        try: self.assertEqual(copy.retrieve("verificável",self.space,self.actor)[0]["content"],"Backup verificável")
        finally: copy.close()
        with self.assertRaises(ValueError): NexiraStore.restore_backup(backup,restored,"0"*64)

if __name__=="__main__": unittest.main()
