# Registro de decisões arquiteturais

## ADR-0001 — Repositório próprio para NEXA INTERCONECT
**Estado:** aceito como organização inicial.  
**Decisão:** usar este repositório como espaço principal da arquitetura e documentação da NEXA INTERCONECT.  
**Motivo:** permitir fundação limpa sem reescrever ou fundir os projetos existentes.  
**Consequência:** produtos continuam em seus repositórios e limites próprios.

## ADR-0002 — Integração por contratos
**Estado:** proposta para validação.  
**Decisão:** integrar por APIs, adaptadores e eventos versionados.  
**Motivo:** reduzir acoplamento e facilitar substituição de fornecedores.  
**Consequência:** contratos, compatibilidade e testes tornam-se requisitos obrigatórios.

## ADR-0003 — Segurança e autonomia por escopo
**Estado:** princípio aprovado para o desenho.  
**Decisão:** permissões mínimas e autonomia granular por ferramenta/operação.  
**Motivo:** limitar impacto de falhas e abuso.  
**Consequência:** ações sensíveis exigem aprovação e trilha de auditoria.

## ADR-0004 — Tecnologia sem prematuridade
**Estado:** aceito.  
**Decisão:** não fixar stack definitiva antes de inventário e provas de conceito.  
**Motivo:** evitar custo e incompatibilidade desnecessários.  
**Consequência:** tecnologias citadas são candidatas, não decisões de implementação.
