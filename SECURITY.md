# Política de segurança

## Não publique
- Tokens, API keys, senhas, certificados ou chaves privadas.
- Dados pessoais, informações de clientes ou dumps de produção.
- Arquivos de configuração com segredos.
- Logs que exponham sessões ou identificadores sensíveis.

## Relato de vulnerabilidade
Não abra issue pública com detalhes exploráveis. Contate o mantenedor por canal privado disponível no perfil do repositório e forneça descrição, impacto, passos mínimos de reprodução e versão afetada. Não inclua dados de terceiros.

## Controles mínimos antes de produção
- Revisão de permissões e modelo de ameaças.
- Dependências fixadas e verificadas.
- Segredos em vault/secret manager.
- MFA para contas privilegiadas.
- Logs sem segredos e com retenção definida.
- Rate limiting, timeout e proteção contra replay.
- Backups testados e plano de resposta a incidentes.
- Testes de autorização negativa e isolamento entre tenants.

## Resposta a incidente
Conter o acesso afetado, revogar credenciais, preservar evidências, avaliar exposição, corrigir a causa, testar a correção e comunicar partes afetadas conforme obrigações legais.
