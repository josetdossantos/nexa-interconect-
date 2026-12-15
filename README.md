# NEXA INTERCONECT
**Um universo. Todas as conexões. Inteligência em movimento.**

NEXA INTERCONECT é a iniciativa de construir um ecossistema modular que conecta pessoas, aplicações, serviços, dados e agentes de IA por interfaces explícitas, seguras, auditáveis e substituíveis.

> **Estado atual:** fundação documental inicial. Este repositório começou vazio. Os documentos descrevem arquitetura e plano; não afirmam que serviços ou aplicativos estejam implementados.

## Objetivos
- Oferecer uma experiência central por meio da futura **NEXA ONE**.
- Conectar sistemas por meio da **NEXA CONNECT**.
- Compartilhar capacidades comuns pelo **Ecosystem Core**.
- Coordenar modelos e agentes por uma camada de inteligência intercambiável.
- Preservar a independência, os dados e os ciclos de entrega dos produtos integrantes.

## Princípios
1. Segurança e privacidade desde o desenho.
2. Menor privilégio e autorização explícita.
3. Padrões abertos e portabilidade.
4. Modularidade e substituição de fornecedores.
5. Evidência antes de declarar sucesso.
6. Isolamento entre projetos e organizações.
7. Acessibilidade, transparência e sustentabilidade.

## Mapa do repositório
- `docs/`: visão, arquitetura, governança, decisões e roteiro.
- `architecture/`: limites e contratos dos módulos.
- `integrations/`: padrões e adaptadores externos.
- `agents/`: especificação de agentes.
- `security/`: requisitos e controles.
- `infrastructure/`: ambientes e operação.
- `tests/`: estratégia de qualidade.

## Documentos centrais
- [Documento Técnico Central](docs/MASTER_TECHNICAL_BLUEPRINT.md) — arquitetura, princípios, limites, segurança, fases e estado confirmado.
- [NEXIRA MVP — Especificação](docs/NEXIRA_MVP_SPEC.md) — memória local-first, proveniência, consentimento, correção, exportação, revogação e exclusão.
- [Matriz de Entregas e Aceitação](docs/DELIVERY_ACCEPTANCE_MATRIX.md) — critérios objetivos para NEXA, NEXIRA e Ninja Shobu.
- [Situação atual](STATUS.md) — inventário e evidências anteriores.
- [Roadmap](docs/ROADMAP.md) — fases de construção.

## Primeiro componente executável
O repositório já contém um policy engine de referência com negação por padrão em `src/policy-engine.mjs`, nove testes automatizados e CI em `.github/workflows/core-ci.yml`. Ele demonstra regras de grants exatos, expiração e aprovações independentes. Não é ainda um serviço de identidade/autorização de produção; consulte [docs/POLICY_ENGINE.md](docs/POLICY_ENGINE.md).

## Produtos relacionados
NEXORA, Nexus Shobu, Ninja Shobu, Conecta RP, PRATIQUE/VISORUM e ICGC permanecem produtos/projetos distintos. Este repositório não os incorpora nem altera seus códigos. Integrações futuras exigirão contratos e autorização próprios.

## Segurança
Não publique tokens, senhas, chaves privadas, dados pessoais, dumps de produção ou credenciais. Consulte [SECURITY.md](SECURITY.md).

## Licença
Nenhuma licença de código foi escolhida nesta etapa. Até que uma decisão explícita seja tomada, não presuma permissão para reutilizar, redistribuir ou explorar comercialmente o conteúdo.

## NEXIRA local MVP

Initial Python 3.10+ / SQLite implementation (standard library only). Run from the repository root:

```sh
python3 -m unittest discover -s tests -v
```

See [implementation status](docs/NEXIRA_IMPLEMENTATION_STATUS.md) and [local usage/security notes](nexira/README.md). This alpha is not approved for sensitive personal data.
