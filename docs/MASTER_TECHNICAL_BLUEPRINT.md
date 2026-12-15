# NEXA INTERCONECT — Documento Técnico Central

**Versão:** 0.1-draft  
**Data:** 2026-12-15  
**Estado:** proposta consolidada para revisão; não representa implantação em produção.

## 1. Propósito e limites

NEXA INTERCONECT é um ecossistema modular para conectar pessoas, projetos, aplicações, serviços, dados e agentes de IA por interfaces explícitas, seguras, auditáveis e substituíveis.

A NEXA coordena capacidades comuns; ela não absorve a identidade, os dados, a autoria, os repositórios ou o ciclo de entrega dos projetos integrantes. Cada projeto continua independente e só se integra por contrato documentado e autorização explícita.

Este documento é a referência técnica central. Especificações de componentes, ADRs e implementações mais detalhadas podem complementá-lo, mas não devem contradizê-lo silenciosamente.

## 2. Princípios obrigatórios

1. **Evidência antes de declarar sucesso:** distinguir planejado, código existente, teste automatizado, teste integrado, teste em dispositivo e produção.
2. **Menor privilégio:** negar por padrão; conceder apenas operações, recursos e prazos específicos.
3. **Consentimento explícito e revogável:** nenhuma importação de histórico, conexão de conta, sincronização ou ação externa por suposição.
4. **Isolamento:** projetos, organizações, participantes e espaços de memória não compartilham dados por padrão.
5. **Portabilidade:** formatos documentados, exportação e possibilidade de substituir fornecedor/infraestrutura.
6. **Segurança desde o desenho:** segredos fora do código; criptografia em trânsito e em repouso; auditoria de operações sensíveis.
7. **Supervisão humana:** ações externas, destrutivas ou de alto impacto exigem aprovação humana adequada.
8. **Orçamento zero na fase inicial:** desenvolver e testar localmente antes de contratar hospedagem, APIs ou serviços pagos.
9. **Preservação:** nenhuma migração destrutiva, exclusão ou substituição de versão estável sem autorização específica.
10. **Transparência epistemológica:** separar relato, documento, fato verificado, inferência, hipótese e opinião.

## 3. Mapa lógico

```text
Pessoa / Operador
       |
NEXA ONE — experiência e painel
       |
NEXA CONNECT — contratos e adaptadores
       |
Ecosystem Core
  | identidade e sessões
  | Policy Engine
  | tarefas e eventos
  | auditoria e observabilidade
  | catálogo de integrações
       |
Serviços especializados
  | NEXIRA — memória e proveniência
  | orquestração de modelos/agentes
  | busca e indexação
       |
Projetos independentes
  | Ninja Shobu
  | PRATIQUE / VISORUM
  | NEXORA
  | ICGC
  | Conecta RP
  | demais projetos autorizados
```

O desenho é lógico. Os blocos ainda planejados não devem ser apresentados como serviços implantados.

## 4. Limites dos componentes

### NEXA ONE
Interface de conversa, pesquisa, histórico, painel de tarefas e visualização de permissões. Deve apresentar a origem dos dados usados em respostas e distinguir ações sugeridas de ações efetivamente executadas.

### NEXA CONNECT
Camada de adaptadores. Cada integração declara: identificador, proprietário, finalidade, escopos, operações, classificação de risco, esquema de entrada/saída, limites, timeout, política de repetição e método de revogação.

### Ecosystem Core
Serviços comuns mínimos:
- identidade autenticada e sessões;
- avaliação de políticas;
- registro de integrações;
- trilha de auditoria;
- tarefas/eventos com correlação;
- gestão de consentimentos e revogações.

### NEXIRA
Subsistema de memória pessoal e de projeto. Mantém registros, fontes, proveniência, correções versionadas, escopos de acesso e ciclo de vida. Não é uma memória global compartilhada automaticamente.

### Orquestração de IA
Seleciona modelos/ferramentas dentro das permissões concedidas. Não recebe credenciais irrestritas e não executa ações fora de escopo. Respostas geradas não viram fatos ou memórias confirmadas sem regra explícita de captura.

## 5. Identidade, autorização e isolamento

- Identidade autenticada é estabelecida fora do Policy Engine; o chamador não pode inventar `principal_id`.
- Grants são específicos para principal, integração, ferramenta, operação, escopo e expiração.
- Leitura exige grant exato.
- Escrita exige aprovação independente vinculada ao identificador da solicitação.
- Ação destrutiva exige dois aprovadores distintos do solicitante.
- Toda decisão deve ser aplicada na fronteira confiável imediatamente antes da execução.
- Cada consulta e mutação deve carregar um contexto de tenant/projeto/participante e verificar autorização no servidor, não apenas na interface.
- Revogar consentimento bloqueia novos acessos e invalida credenciais/autorizações relacionadas; não basta ocultar dados na tela.

O Policy Engine existente é uma implementação de referência pura. Ele não autentica, não persiste grants, não assina aprovações e não protege sozinho a fronteira de execução. Não deve ser usado como único controle de produção.

## 6. Dados, memória e proveniência

Toda memória persistida deve conter, no mínimo:
- identificador imutável;
- espaço/tenant e proprietário;
- conteúdo e tipo;
- fonte(s) e identificadores das fontes;
- autor/participante e papel;
- data de ocorrência e data de registro;
- classificação epistemológica: relato, documento, fato verificado, inferência, hipótese ou opinião;
- nível de confiança e justificativa;
- consentimento/escopo aplicável;
- versão, estado e relação com correções;
- política de retenção e estado de exclusão.

Uma inferência nunca pode ser promovida silenciosamente a fato. Uma correção cria nova versão e preserva a trilha anterior enquanto a retenção legal e o pedido do titular permitirem. Exclusão deve remover ou tornar irrecuperável o conteúdo e seus derivados conforme política documentada, incluindo índices e anexos.

## 7. Segurança e privacidade

- TLS para tráfego remoto; criptografia em repouso para banco, backups e anexos.
- Segredos em variáveis de ambiente/secret manager; nunca em repositório, APK, log ou prompt.
- Logs com minimização de dados; não registrar conteúdo sensível desnecessário.
- Auditoria para leitura/exportação/alteração/exclusão de dados pessoais e mudanças de permissão.
- Proteção contra replay, abuso de taxa, payloads malformados e acesso cruzado entre projetos.
- Backups criptografados com restauração testada.
- Exportação e exclusão devem incluir anexos, embeddings, caches e réplicas dentro dos limites técnicos e legais.
- Dados de terceiros exigem base legítima e escopo de acesso; consentimento de um participante não autoriza automaticamente dados de outra pessoa.
- A primeira versão não deve coletar dados de saúde, biometria, voz ou localização por padrão.

## 8. Arquitetura de implantação por fases

### Fase 0 — preservação e inventário
Inventariar repositórios, branches, pipelines, artefatos, documentos, dependências e riscos. Nenhum merge ou migração destrutiva.

### Fase 1 — memória local e contratos
Executar NEXIRA localmente com SQLite, testes reproduzíveis, exportação e exclusão. Fixar contratos de dados e APIs.

### Fase 2 — integração de leitura
Conectar dois sistemas de demonstração com leitura somente, escopos mínimos, logs e revogação.

### Fase 3 — serviço multiusuário
Somente após a fase local: avaliar PostgreSQL, pgvector, API autenticada, armazenamento de objetos, backups criptografados e isolamento multi-tenant.

### Fase 4 — NEXA ONE
Fluxo de conversa, busca de memória com fontes, aprovação de ações e painel de permissões.

### Fase 5 — agentes e expansão
Agentes especializados, avaliação contínua, limites de custo e integração progressiva de projetos.

Não contratar hospedagem nem serviços pagos antes de existir prova local de valor, custo estimado e aprovação explícita.

## 9. Estado confirmado em 2026-12-15

### NEXA INTERCONECT
- Repositório público com fundação documental inicial.
- Policy Engine de referência em `src/policy-engine.mjs`.
- Nove testes automatizados no arquivo de testes.
- CI observada com execução concluída com sucesso no commit `ea605adfb08fda390a84d4a7e5d4260f33dd21cb`.
- Não há, neste repositório, NEXA ONE funcional, NEXA CONNECT operacional, serviço de identidade, banco de produção, orquestrador ou monitoramento implantado.

### NEXIRA
- Há decisão anterior de prototipar localmente com SQLite antes de contratar infraestrutura.
- Há registro anterior de um protótipo 0.1 e de 8/8 testes reportados; o código-fonte desse protótipo não foi localizado no repositório NEXA durante esta revisão. O resultado histórico não foi reproduzido nesta auditoria e não é certificado aqui.
- PostgreSQL + pgvector + armazenamento de objetos permanecem uma arquitetura candidata para etapa posterior, não infraestrutura contratada ou implantada.

### Ninja Shobu
- A auditoria técnica da branch `recovery/enemy-world-integration-0.6` encontrou testes headless e exportação QA Android aprovados.
- A branch está 45 commits à frente de `main`; não foi mesclada.
- Os testes não comprovam experiência completa, desempenho em aparelho ou todos os comportamentos previstos. A revisão de lacunas deve acompanhar a matriz de aceitação.

## 10. Decisões arquiteturais pendentes

1. Definir política de licença e publicação do repositório público.
2. Definir o modelo de identidade/autenticação antes de integração real.
3. Aprovar taxonomia de dados e retenção.
4. Aprovar formato de exportação/importação da memória.
5. Definir limites de tamanho, anexos e quotas do MVP.
6. Definir se e quando a memória poderá sincronizar entre dispositivos.
7. Definir critérios objetivos para promover uma memória a "fato verificado".
8. Revisar ameaça, segurança e obrigações LGPD antes de qualquer dado pessoal real.

## 11. Critério de maturidade

Um componente só pode ser classificado como **implementado** quando houver código versionado, teste reproduzível e limitações documentadas. Como **validado** exige teste integrado e evidência observada. Como **pronto para produção** exige autenticação, autorização, isolamento, auditoria, segurança operacional, recuperação, monitoramento e revisão humana/ jurídica aplicável.
