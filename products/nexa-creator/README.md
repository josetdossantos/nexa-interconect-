# NEXA CREATOR — Fundação do produto

**Estado:** especificação inicial registrada; implementação ainda não iniciada.  
**Versão:** 0.1.0  
**Data:** 2026-12-21  
**Repositório:** NEXA INTERCONECT  
**Branch:** `feat/nexa-creator-foundation`

## 1. Propósito

NEXA CREATOR é uma camada de criação assistida por comandos em linguagem natural. Seu objetivo é converter descrições humanas em planos estruturados, arquivos de projeto, configurações e tarefas verificáveis para criação de jogos 2D/3D e planejamento de produções de mangá/anime.

O produto não pretende substituir um motor de jogo. Ele coordena ferramentas especializadas e mantém os projetos portáveis, auditáveis e independentes.

## 2. Estratégia sem Replit e sem dependência paga

O Replit não é requisito do projeto e não será usado como ambiente de desenvolvimento, hospedagem ou execução. A arquitetura deve evitar dependência de créditos, assinatura, cartão, API paga ou fornecedor único.

A base de trabalho será:
- Repositório GitHub já existente do NEXA INTERCONECT, em branch isolada.
- Código-fonte aberto e arquivos exportáveis.
- Aplicação web estática/local-first para o primeiro MVP.
- GitHub Pages apenas como opção de demonstração/documentação pública estática, observadas suas políticas e limites; não como backend SaaS.
- Godot 4.8 como motor de jogo, sem substituí-lo.
- Editor Godot Android já disponível ao usuário, somente para testes leves e sem exigir alterações perigosas no telefone.
- Acode ou outro editor Android é opcional, não obrigatório e não deve exigir compra.

## 3. Relação com o ecossistema

- **NEXA INTERCONECT:** governança, identidade, permissões, auditoria e contratos de integração.
- **NEXA CREATOR:** interface e orquestração da criação.
- **Godot 4.8:** motor inicial para jogos, sujeito a testes de compatibilidade por plataforma.
- **Ninja Shobu:** primeiro projeto-piloto 3D. O projeto existente deve ser inventariado e preservado; não sobrescrever arquivos nem substituir APK estável.
- **NEXA STUDIO (nome de trabalho):** fluxo de planejamento de mangá/anime e organização de produção; não é, nesta fase, um renderizador completo de vídeo.

Produtos e repositórios existentes permanecem separados. Integração por contratos explícitos e versões identificadas.

## 4. Princípios obrigatórios

1. Orçamento inicial zero: priorizar ferramentas gratuitas e código aberto; serviço pago ou chave comercial não é pré-requisito.
2. Android-first para interface e fluxos leves, mas não prometer que um celular de entrada renderizará mundos complexos ou episódios longos.
3. Local-first: o usuário mantém os arquivos; nenhum envio de projeto a terceiros sem consentimento.
4. Portabilidade: exportar especificações e arquivos em formatos abertos.
5. Evidência antes de declarar sucesso: diferenciar planejado, gerado, importado, executado e testado.
6. Segurança: não executar código arbitrário gerado por IA sem revisão, sandbox e aprovação explícita.
7. Preservação: nenhuma alteração destrutiva em repositórios, projetos, APKs ou dados existentes.
8. Sem alegar geração de modelos 3D, animações, voz ou vídeo quando apenas um roteiro/arquivo de configuração foi produzido.

## 5. MVP — primeira entrega

### Modo Jogo
- Caixa de comando em português.
- Formulário/brief estruturado editável: gênero, plataforma, direção de arte, mundo, personagens, câmera, controles, combate, inimigos, missões, áudio e perfil de desempenho.
- Gerador determinístico de especificação JSON e estrutura inicial de projeto Godot.
- Pastas organizadas para cenas, scripts, recursos, personagens, mundos, áudio e documentação.
- Modelos GDScript simples e comentados, sem alegar que são um jogo completo.
- Validador de campos e checklist de importação/teste.
- Histórico de comandos exportável.

### Modo Anime
- Bíblia da série e ficha de continuidade por personagem.
- Temporada, episódio, roteiro, lista de cenas, storyboard textual, enquadramentos, diálogos, notas de voz e checklist de produção.
- Exportação em Markdown/JSON.
- Não alegar renderização de episódio ou consistência visual automática sem pipeline de ativos e renderização real.

### Presets iniciais
- Ninja Shobu: 3D action RPG, fantasia japonesa, Android como alvo de desempenho leve.
- Capitã NEXA: ficção científica/aventura espacial; preservar identidade e cânone próprios.
- Presets são pontos de partida editáveis, não fontes de verdade que sobrescrevem documentos canônicos.

## 6. Arquitetura evolutiva

1. Interface estática e motor de templates local.
2. Exportador de pacote Godot 4.8.
3. Plugin/editor Godot para importar a especificação e criar cenas/recursos básicos.
4. Adaptadores opcionais para ferramentas livres de modelagem, rigging, animação e áudio.
5. Integração com modelos de IA somente quando houver opção gratuita/local ou autorização explícita para serviço externo.
6. Pipeline de validação e renderização para vídeo, em máquina adequada, com revisão humana.

## 7. Limites técnicos

- Uma página estática pode criar/editar/exportar arquivos no navegador, mas não executa automaticamente o editor Godot nem oferece backend persistente.
- GitHub Pages hospeda conteúdo estático e não deve ser usado como backend de software como serviço.
- O editor Godot para Android existe, mas está em estágio experimental/early access e tem limitações de interface e desempenho.
- Geração de jogo completo exige ativos, scripts, integração, execução e testes reais.
- Vídeo longo de anime exige pipeline de produção, ativos consistentes, renderização, áudio, armazenamento e revisão; um roteiro/storyboard não equivale a um episódio pronto.

## 8. Critérios de aceite do MVP

- Abre em navegador móvel moderno sem conta paga.
- Funciona sem chave de API.
- Permite criar, editar, salvar/exportar especificações.
- Exporta pacote inicial Godot com README e estrutura verificável.
- Exibe claramente o que é plano, arquivo gerado e teste realizado.
- Não substitui nem altera o projeto Ninja Shobu existente.
- Testes básicos de validação passam e instruções de uso são claras.

## 9. Fora do escopo inicial

- Hospedagem de backend 24/7.
- Renderização em nuvem gratuita ilimitada.
- Geração automática de modelos 3D profissionais.
- Episódios longos totalmente finalizados com um único comando.
- Execução irrestrita de scripts gerados por IA.
- Dependência de Replit, créditos pagos ou APIs comerciais.

## 10. Próxima sequência

1. Construir a aplicação web local-first sem dependências pagas.
2. Validar exportação e importação de um projeto Godot vazio/seguro.
3. Criar um cenário demonstrativo procedural simples.
4. Testar no Godot 4.8 e registrar evidências.
5. Só então integrar o piloto Ninja Shobu, após inventário do projeto existente.
