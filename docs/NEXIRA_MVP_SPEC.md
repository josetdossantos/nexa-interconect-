# NEXIRA — Especificação do MVP de Memória

**Versão:** 0.1.0-proposta  
**Data:** 2026-12-15  
**Estado:** especificação para implementação e teste local; não é serviço implantado.

## 1. Objetivo do MVP

Construir um motor de memória pessoal e de projetos que permita registrar, organizar, recuperar, corrigir, exportar e excluir informações com proveniência explícita.

A primeira entrega deve funcionar localmente, sem servidor pago, sem sincronização automática e sem importar conversas ou contas sem autorização específica. O foco é continuidade confiável, não uma IA autônoma.

## 2. Escopo da versão 0.1

### Incluído
- Banco SQLite local.
- Espaços de memória separados por proprietário, projeto e participante.
- Registros com fonte, data, tipo epistemológico e confiança.
- Correções versionadas sem sobrescrita silenciosa.
- Busca textual determinística; busca semântica fica atrás de uma interface opcional e só entra após benchmark local.
- Recuperação com referência aos registros que sustentam a resposta.
- Consentimento granular por fonte e finalidade.
- Revogação de consentimento.
- Exportação em JSON e anexos referenciados por hash.
- Exclusão controlada, incluindo índice de busca e anexos gerenciados.
- Log de auditoria local para operações sensíveis.
- Migrações de esquema versionadas e backup local.

### Fora do escopo
- PostgreSQL, pgvector ou armazenamento de objetos remoto.
- Sincronização cloud ou multi-dispositivo.
- Importação automática de histórico de chat, Gmail, WhatsApp ou outros conectores.
- Gravação contínua de áudio, vídeo, tela ou localização.
- Reconhecimento de voz/identidade biométrica.
- Diagnóstico, aconselhamento clínico ou inferência de emoções/traumas.
- Agentes que alterem ou excluam memórias por conta própria.
- Compartilhamento entre projetos sem autorização explícita.

## 3. Modelo de dados mínimo

### `memory_spaces`
- `id` (UUID)
- `owner_id`
- `project_id` (opcional)
- `participant_id` (opcional)
- `label`
- `created_at`
- `status`

### `sources`
- `id`
- `space_id`
- `source_type` (user_statement, document, connector, assistant_generated, imported_record)
- `source_ref` (referência local, não URL aberta por padrão)
- `captured_at`
- `consent_id`
- `content_hash`
- `status`

### `memories`
- `id`
- `space_id`
- `memory_type` (fact, preference, decision, task, event, hypothesis, opinion, summary)
- `epistemic_status` (reported, documented, verified, inferred, hypothetical, opinion)
- `content`
- `confidence` (0–1, opcional; não substitui justificativa)
- `confidence_basis`
- `occurred_at` (opcional)
- `recorded_at`
- `valid_from`, `valid_to` (opcionais)
- `created_by`
- `consent_id`
- `current_version`
- `lifecycle_status` (active, superseded, deletion_pending, deleted)

### `memory_sources`
Relaciona memórias e fontes, com papel da fonte (supports, contradicts, context_only).

### `memory_versions`
Guarda versões e motivo da correção. Uma correção cria nova versão; não altera a versão anterior em silêncio.

### `consents`
- `id`
- `subject_id`
- `source_scope`
- `purpose`
- `allowed_operations`
- `granted_at`
- `expires_at` (opcional)
- `revoked_at` (opcional)
- `status`

### `audit_events`
- `id`
- `actor_id`
- `space_id`
- `operation` (create, read, correct, export, revoke, delete, restore)
- `target_id`
- `timestamp`
- `result`
- `correlation_id`
- `metadata_minimized`

## 4. Regras de proveniência

1. **Relato do usuário:** guardar como relato, não como fato externo automaticamente verificado.
2. **Documento:** guardar a identificação do arquivo, página/trecho quando disponível e hash do conteúdo.
3. **Testemunho de terceiro:** identificar como testemunho e respeitar o escopo/consentimento aplicável.
4. **Fato verificado:** exige evidência rastreável e regra explícita de verificação; a IA não pode atribuir esse status por confiança subjetiva.
5. **Inferência:** deve apontar quais memórias/fontes a sustentam, trazer justificativa e permanecer marcada como inferência.
6. **Hipótese/opinião:** nunca aparece como lembrança factual.
7. **Conteúdo gerado pelo assistente:** não vira memória persistente automaticamente. A captura exige regra de opt-in ou confirmação explícita.

## 5. Fluxos funcionais

### Criar memória
1. Identificar espaço e titular.
2. Validar permissão e consentimento para a fonte/finalidade.
3. Validar conteúdo, tipo e classificação epistemológica.
4. Registrar fonte e hash quando aplicável.
5. Criar memória e vínculo com a fonte.
6. Registrar evento de auditoria.

### Recuperar memória
1. Receber consulta e espaço autorizado.
2. Aplicar isolamento antes da busca.
3. Recuperar registros relevantes.
4. Retornar conteúdo, status epistemológico, data, confiança e fontes.
5. Se não houver evidência suficiente, retornar "não encontrado" ou "incerto"; nunca preencher lacunas inventando lembranças.

### Corrigir
1. Exigir titular ou operador autorizado.
2. Criar nova versão com motivo e autor.
3. Marcar a anterior como superseded, preservando histórico conforme retenção.
4. Atualizar índices e registrar auditoria.

### Revogar fonte
1. Marcar consentimento como revogado.
2. Bloquear novas leituras e ingestões daquela fonte.
3. Invalidar caches/índices derivados.
4. Informar quais memórias dependem da fonte.
5. Permitir revisão e exclusão pelo titular.

### Excluir
1. Confirmar identidade e escopo do pedido.
2. Remover conteúdo ativo e anexos sob gestão do motor.
3. Remover embeddings/índices/caches derivados.
4. Manter somente tombstone mínimo se necessário para comprovar execução e impedir reimportação, sem reter o conteúdo apagado.
5. Registrar resultado e informar limitações de cópias externas que o motor não controla.

## 6. API local de referência

A implementação pode começar como biblioteca/CLI local, com interfaces equivalentes a:

- `create_space(input, actor)`
- `grant_consent(input, actor)`
- `revoke_consent(consent_id, actor)`
- `add_source(input, actor)`
- `remember(input, actor)`
- `retrieve(query, space_id, actor)`
- `correct(memory_id, replacement, reason, actor)`
- `export_space(space_id, actor)`
- `delete_memory(memory_id, actor)`
- `delete_space(space_id, actor)`
- `audit_log(space_id, actor)`

Cada função deve retornar resultado tipado, identificador, estado e erros previsíveis. A interface gráfica pode vir depois.

## 7. Segurança mínima do protótipo

- SQLite em diretório local privado do usuário, não em pasta pública/sincronizada por padrão.
- Permissões de arquivo restritas conforme o sistema operacional.
- Não guardar tokens de conectores no banco de memória.
- Não registrar conteúdo sensível em logs.
- Backup local cifrado antes de qualquer migração destrutiva.
- Testes de isolamento com dois usuários, dois projetos e dois participantes.
- Nenhuma consulta deve aceitar `space_id` arbitrário sem verificar titularidade.
- Exportação exige ação explícita e mostra destino/escopo.
- Revogação deve ter efeito imediato na camada de acesso.

A criptografia do arquivo SQLite pode ser adicionada com biblioteca revisada. Se não houver solução de criptografia disponível no ambiente de protótipo, documentar claramente a limitação e não armazenar dados sensíveis reais.

## 8. Migração futura

Após o MVP local passar todos os critérios:
- PostgreSQL para dados transacionais;
- pgvector apenas se busca semântica superar a busca textual em benchmark documentado;
- armazenamento de objetos para anexos, com hashes e política de retenção;
- API autenticada, isolamento por tenant e auditoria central;
- backups criptografados e restauração testada;
- Docker para portabilidade.

A migração deve preservar IDs, proveniência, versões, consentimentos e logs aplicáveis. Nenhum provedor será contratado sem estimativa de custo, análise de segurança e aprovação explícita.

## 9. Critérios de aceitação do MVP

| ID | Critério | Resultado exigido |
|---|---|---|
| NEX-MEM-01 | Criar e recuperar memória local | 100% dos casos de teste básicos passam |
| NEX-MEM-02 | Proveniência | Toda memória retornada aponta fonte, data e classificação |
| NEX-MEM-03 | Fato vs inferência | Inferência nunca retorna como fato confirmado |
| NEX-MEM-04 | Isolamento | Nenhum acesso cruzado entre espaços/participantes |
| NEX-MEM-05 | Correção versionada | Nova versão substitui a atual sem sobrescrita silenciosa |
| NEX-MEM-06 | Consentimento | Fonte sem consentimento válido não é ingerida |
| NEX-MEM-07 | Revogação | A fonte revogada deixa de ser acessível e seus derivados são tratados |
| NEX-MEM-08 | Exclusão | Conteúdo e derivados gerenciados são removidos; resultado auditado |
| NEX-MEM-09 | Exportação | Exportação legível e reimportável preserva IDs/proveniência |
| NEX-MEM-10 | Recuperação sem evidência | Sistema se abstém em vez de inventar |
| NEX-MEM-11 | Persistência | Reiniciar processo mantém dados válidos |
| NEX-MEM-12 | Integridade | Backup e restauração passam teste automatizado |

### Casos negativos obrigatórios
- Consentimento expirado/revogado.
- Tentativa de ler espaço de outro participante.
- Fonte ausente ou hash divergente.
- Payload malformado.
- Correção por ator sem permissão.
- Exclusão de memória já excluída.
- Recuperação com consulta ambígua ou sem fonte.
- Falha durante gravação e recuperação do backup.

## 10. Critério de conclusão

O MVP só será declarado funcional quando houver:
1. código versionado;
2. testes automatizados reproduzíveis;
3. relatório de execução com versão e ambiente;
4. demonstração local de criar, recuperar, corrigir, exportar, revogar e excluir;
5. verificação de isolamento e casos negativos;
6. documentação das limitações.

A especificação, sozinha, não equivale a implementação.
