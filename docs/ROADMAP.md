# Roadmap de execução

## Fase 0 — Preservação e inventário
- Listar repositórios, branches, pipelines, artefatos, documentos e responsáveis.
- Classificar cada item: funcional verificado, parcial, planejado, quebrado ou desconhecido.
- Mapear dependências e componentes reutilizáveis.
- Não fazer merge, migração ou alteração destrutiva.

**Aceite:** inventário com links, evidências, riscos e responsáveis.

## Fase 1 — Arquitetura e segurança
- Aprovar limites de domínio, identidade, autorização e isolamento.
- Definir contratos de integração e modelo de auditoria.
- Criar threat model e política de dados.
- Definir licença/publicação.

**Aceite:** ADRs revisados, threat model e contratos versionados.

## Fase 2 — Prova de integração
- Selecionar dois sistemas com APIs documentadas e ambiente de teste.
- Começar por leitura somente.
- Implementar autenticação mínima, policy check, logs e rate limit.
- Testar sucesso, timeout, indisponibilidade, dados inválidos, revogação e repetição.

**Aceite:** testes reproduzíveis e evidências; sem credenciais em código.

## Fase 3 — Core mínimo
- Identidade e organizações.
- Policy Engine.
- Registro de integrações.
- Auditoria e correlação.
- Gestão de tarefas e eventos.

**Aceite:** API documentada, testes automatizados e isolamento demonstrado.

## Fase 4 — NEXA ONE inicial
- Conversação e pesquisa.
- Catálogo de ferramentas autorizadas.
- Aprovação de ações.
- Histórico e acompanhamento.
- Painel de conexões e permissões.

**Aceite:** fluxo ponta a ponta testado com ambiente de demonstração.

## Fase 5 — Agentes e expansão
- Agentes especializados com escopo delimitado.
- Avaliação de qualidade e segurança.
- Integração progressiva dos projetos.
- Métricas de custo, qualidade e confiabilidade.

**Aceite:** agentes não ultrapassam permissões; resultados avaliados e auditáveis.

## Priorização transversal
Respeitar a prioridade acordada: concluir PRATIQUE/VISORUM com artefatos verificáveis; corrigir Ninja Shobu após investigar a divergência entre código, APK e experiência real; avançar NEXA/NEXORA/Nexus Shobu/ICGC e Conecta RP conforme dependências e planos próprios. A criação deste repositório não substitui essas entregas.
