# Research baseline — padrões e referências

**Data da consulta:** 2026-12-12  
**Objetivo:** transformar pesquisa externa em requisitos verificáveis, não em dependência automática de fornecedor.

## 1. Segurança de MCP — prioridade máxima

A orientação OWASP para MCP destaca riscos de tool poisoning, alteração maliciosa de definições (rug pull), shadowing entre servidores, confused deputy, exfiltração por ferramentas legítimas, permissões excessivas, replay e prompt injection em resultados.

Controles adotados como requisitos da NEXA:
- Menor privilégio por servidor, ferramenta, usuário e recurso.
- Credenciais distintas por servidor; preferir tokens curtos e escopos mínimos.
- Validar autenticação e autorização em toda chamada.
- Validar audience do token para o servidor MCP correto; nunca repassar token do cliente para API upstream.
- Inspecionar e versionar schemas completos de ferramentas; calcular hash de definições revisadas e exigir revisão se mudarem.
- Tratar descrições, schemas e resultados de ferramentas como conteúdo não confiável.
- Validar entradas e saídas, restringir URLs de fetch e impedir SSRF.
- Isolar servidores locais em sandbox, com acesso mínimo a arquivos e rede.
- Limitar taxa, tempo, volume e custo por tenant.
- Exigir consentimento explícito para conectar e reconsentimento quando capacidades mudarem.
- Fazer policy check no código confiável no momento da execução; hints de read-only não são controle de segurança.
- Registrar invocações com parâmetros minimizados e dados sensíveis redigidos.

Referências:
- OWASP MCP Security Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html
- MCP Security Best Practices: https://modelcontextprotocol.io/docs/tutorials/security/security_best_practices
- OWASP Top 10 for Agentic Applications 2026: https://genai.owasp.org/top-10-for-agentic-applications-2026/

## 2. Riscos de agentes

O OWASP Top 10 for Agentic Applications 2026 inclui goal hijack, tool misuse, identity/privilege abuse, supply-chain vulnerabilities, unexpected code execution, memory/context poisoning, insecure inter-agent communication, cascading failures, human-agent trust exploitation e rogue agents.

Requisitos derivados:
- Agente não é principal de segurança privilegiado por padrão.
- Identidade delegada deve ser limitada por tarefa e expirar.
- Comunicação entre agentes deve validar identidade, origem, esquema e autorização.
- Memória deve preservar proveniência e permitir correção/expiração; recuperação não torna conteúdo confiável.
- Planos longos precisam de limites de passos, orçamento, timeout, circuit breaker e aprovação em checkpoints.
- Ferramentas de execução de código devem operar isoladas e sem segredos por padrão.

## 3. Observabilidade

Adotar OpenTelemetry para traces, métricas e logs correlacionados. Usar convenções semânticas existentes quando disponíveis, inclusive GenAI, sem inventar atributos incompatíveis. Não registrar prompts, argumentos ou resultados sensíveis por padrão; aplicar minimização, redaction, amostragem e retenção definida.

Referências:
- OpenTelemetry Semantic Conventions: https://opentelemetry.io/docs/specs/semconv/
- OpenTelemetry GenAI conventions: https://opentelemetry.io/docs/specs/semconv/gen-ai/

## 4. Serpstat como conector candidato — não decisão de compra

A página oficial de preços consultada informa que API e integração MCP aparecem em planos pagos compatíveis. A página lista Individual a US$50/mês, Team a US$100/mês, Team x2 a US$169/mês e Agency a US$410/mês, com variações de limites e cobrança. Os valores podem mudar e dependem de modalidade/termos; confirmar diretamente antes de qualquer contratação.

Decisão: não contratar nem armazenar token nesta fase. Antes de piloto, comparar:
- utilidade concreta para Conecta RP e presença digital dos projetos;
- custo por consulta e por resultado útil;
- limites, retenção, cobertura geográfica e direitos de uso;
- alternativa por dados públicos e outros fornecedores;
- política de tratamento dos dados enviados ao serviço.

Referência: https://serpstat.com/page/plans-pricing/

## 5. Critério de adoção

Uma tecnologia só entra na arquitetura quando existir: caso de uso, alternativa comparada, custo estimado, threat model, contrato de dados, teste em sandbox, plano de saída e aprovação do responsável.
