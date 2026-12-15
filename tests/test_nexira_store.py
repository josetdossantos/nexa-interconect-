import tempfile, unittest
from pathlib import Path
from nexira.store import NexiraStore

class NexiraStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.store=NexiraStore(Path(self.tmp.name)/"memory.sqlite")
        self.actor="owner-1"
        self.space=self.store.create_space(self.actor,"Projeto teste")
        self.consent=self.store.grant_consent(self.space,self.actor,self.actor,"manual","memory",["ingest","remember","correct","read","export"])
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
    def test_delete_removes_content(self):
        mid=self.store.remember(self.space,self.actor,self.consent,self.source,"Apagar isto")
        self.assertTrue(self.store.delete_memory(mid,self.actor))
        self.assertEqual(self.store.retrieve("Apagar",self.space,self.actor),[])
    def test_no_consent_no_ingestion(self):
        self.store.revoke_consent(self.consent,self.actor)
        with self.assertRaises(PermissionError): self.store.add_source(self.space,self.actor,self.consent,"user_statement","bloqueado")
    def test_read_scope_is_required(self):
        space=self.store.create_space(self.actor,"Somente ingestão")
        consent=self.store.grant_consent(space,self.actor,self.actor,"manual","ingest-only",["ingest","remember"])
        source=self.store.add_source(space,self.actor,consent,"user_statement","segredo")
        self.store.remember(space,self.actor,consent,source,"memória sem leitura")
        self.assertEqual(self.store.retrieve("leitura",space,self.actor),[])
    def test_persistence_after_reopen(self):
        self.store.remember(self.space,self.actor,self.consent,self.source,"Persistência confirmada")
        db_path=self.store.database; self.store.close()
        reopened=NexiraStore(db_path)
        try: self.assertEqual(reopened.retrieve("Persistência",self.space,self.actor)[0]["content"],"Persistência confirmada")
        finally: reopened.close()
if __name__=="__main__": unittest.main()
