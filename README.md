# NEXA INTERCONECT

Arquitetura, política de integração e documentação do ecossistema NEXA.

## Documentos centrais

- [Blueprint técnico mestre](docs/MASTER_TECHNICAL_BLUEPRINT.md)
- [Especificação do MVP NEXIRA](docs/NEXIRA_MVP_SPEC.md)
- [Matriz de aceitação](docs/DELIVERY_ACCEPTANCE_MATRIX.md)

## NEXIRA local MVP

Protótipo inicial em Python 3.10+ e SQLite, sem dependências externas:

```sh
python3 -m unittest discover -s tests -v
```

Ver [nexira/README.md](nexira/README.md) para limites de segurança e uso. Não usar dados sensíveis nesta fase.
