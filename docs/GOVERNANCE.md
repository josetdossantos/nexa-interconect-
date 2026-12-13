# Governança e regras de mudança

## Autoridade e responsabilidade
- Proprietário do produto aprova escopo, orçamento, publicação e operações de risco.
- Responsável técnico documenta decisões e evidências.
- Agentes e automações operam somente dentro de permissões delegadas.
- Mudanças relevantes devem ter issue, revisão e plano de reversão.

## Regras
1. Nenhuma exclusão, migração, merge ou mudança de visibilidade sem autorização específica.
2. Nenhum gasto, assinatura ou consumo pago sem aprovação.
3. Nenhum dado pessoal ou segredo em repositório público.
4. Nenhum agente com acesso amplo por conveniência.
5. Toda ação com efeito externo deve ter autor, finalidade, autorização e resultado registrados.
6. Incidentes suspendem o fluxo afetado até avaliação.
7. Mudanças de arquitetura são registradas em ADR.

## Autonomia
- L0 observar.
- L1 pesquisar e planejar.
- L2 preparar alterações em branch/ambiente isolado.
- L3 executar ações aprovadas e reversíveis.
- L4 coordenar agentes dentro de políticas.
- L5 automação supervisionada, com limites, alertas e interrupção.

O nível é concedido por integração e tipo de operação, não globalmente a um agente.
