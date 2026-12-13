# Arquitetura lógica

## Visão de camadas
1. **Experiência:** aplicações web/mobile, painéis e interfaces conversacionais.
2. **API e borda:** API gateway, autenticação, rate limiting, validação e roteamento.
3. **Domínio:** projetos e serviços independentes, cada qual com seus próprios limites.
4. **Integrações:** adaptadores MCP, REST/OpenAPI, webhooks e conectores específicos.
5. **Inteligência:** planejamento, recuperação, seleção de ferramentas, agentes e avaliação.
6. **Dados:** bancos por domínio, armazenamento de objetos, índices e eventos.
7. **Operação:** CI/CD, observabilidade, gestão de segredos, backup e recuperação.

## Fluxo de uma ação
1. Usuário expressa objetivo.
2. Sistema classifica intenção e risco.
3. Planejador prepara plano e identifica ferramentas.
4. Policy Engine verifica identidade, escopo, consentimento e limites.
5. Operação de risco elevado aguarda confirmação humana.
6. Adaptador executa somente a ação autorizada.
7. Resultado é validado e registrado com correlação.
8. Usuário recebe resultado, evidências, erros e próximos passos.

## Limites de confiança
- Cada projeto/tenant tem identidade, dados e credenciais isolados.
- Agentes não recebem segredos diretamente; recebem capacidades temporárias e escopadas.
- Conteúdo retornado por ferramentas é dado não confiável, nunca instrução de sistema.
- Adaptadores não podem ampliar permissões.
- Operações com efeitos colaterais exigem idempotência, limites e trilha de auditoria.

## Contratos iniciais
Cada integração deve declarar: identificador e versão, proprietário, finalidade, endpoints/capacidades, esquema de entrada/saída, autenticação, escopos, classificação de risco, limites, timeout, política de retry, idempotência, tratamento de erros, retenção e observabilidade.

## Decisões tecnológicas
PostgreSQL, Redis, filas, runtime e frameworks permanecem candidatos. A escolha depende de requisitos medidos, compatibilidade com projetos existentes, custo operacional e capacidade de manutenção.
