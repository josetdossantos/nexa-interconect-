# Policy Engine — primeiro componente executável

## Escopo
Implementação de referência pura e sem dependências externas para demonstrar autorização por negação padrão.

## Regras atuais
- Grant precisa corresponder exatamente a principal, integração, ferramenta e operação.
- Grant expirado, ausente ou incompatível resulta em negação.
- Leitura autorizada exige grant exato.
- Escrita exige aprovação independente vinculada ao request ID.
- Operação destrutiva exige dois aprovadores distintos, diferentes do solicitante.
- Nível de risco desconhecido, entrada malformada ou ausência de grant resulta em negação.

## Limitações deliberadas
Este módulo não autentica usuários, não persiste grants, não assina aprovações, não protege contra adulteração do processo e não executa integrações. O chamador deve obter a identidade de um contexto autenticado e aplicar a decisão em uma fronteira confiável imediatamente antes da execução. Não usar como único controle de segurança em produção.

## Executar
Requer Node.js 20 ou superior:
- `npm run check`
- `npm test`

A CI executa os mesmos comandos em push e pull request para `main`.
