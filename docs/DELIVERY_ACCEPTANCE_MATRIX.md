# Matriz de Entregas e Critérios de Aceitação

**Data:** 2026-12-15  
**Estado:** baseline de auditoria e critérios propostos.

## 1. Estados padronizados

- **Planejado:** escopo descrito, sem implementação verificada.
- **Em desenvolvimento:** há código ou artefato em construção, mas critérios não passaram integralmente.
- **Testado:** teste automatizado ou manual passou; declarar exatamente qual teste.
- **Validado:** fluxo integrado reproduzido no ambiente-alvo, com evidência e limitações.
- **Entregue:** pacote/documentação final identificado por versão, hash, origem, data e procedimento de validação.
- **Bloqueado:** dependência, risco ou defeito impede avanço seguro.
- **Desconhecido:** não há evidência suficiente para classificar.

Não usar "pronto", "completo" ou "perfeito" sem os critérios correspondentes.

## 2. NINJA SHOBU — revisão técnica de 2026-12-15

### Evidências observadas
- Branch auditada: `recovery/enemy-world-integration-0.6`.
- Comparação com `main`: 45 commits à frente; nenhuma mesclagem observada.
- Commit de metadados QA: `352ea1ed5899833df4be86c2e9ae4f1eeade53b8`.
- Pipeline Godot declara nove jobs de teste headless independentes.
- Pipeline Android exportou artefato QA ARM64 de 55.763.413 bytes.
- SHA-256 informado pela API do artefato: `3279d1fdd106ddf80c87098c17337ce120f06a1d27b37bae1e0c93100578eb78`.
- Pacote QA: `com.ninjashobu.game3d.qa20261212`, versionCode 6, versionName `0.0.6-qa`.
- Assinatura é temporária de debug; não é chave de release.
- O artefato é de depuração e sua existência não prova instalação ou execução em aparelho.

### Achados técnicos e lacunas

| ID | Achado | Impacto | Próxima prova necessária |
|---|---|---|---|
| NS-01 | `_build_enemy()` é chamado em `_ready()` antes de `_build_rpg_systems()`, onde o save restaura `village_quest_completed`. | Estado salvo pode não refletir o inimigo inicial criado; pode iniciar com Rival apesar de missão concluída. | Teste de cold start com save já concluído e verificação do inimigo carregado. |
| NS-02 | O teste de spawn força `village_quest_completed = true`, remove o inimigo e chama `_build_enemy()` diretamente. | Não comprova spawn natural a partir do fluxo do jogador, nem carregamento inicial ou respawn real. | Teste ponta a ponta sem manipular flags/instanciar métodos privados. |
| NS-03 | Catálogo e escalonamento são dados declarativos; o documento do catálogo afirma que IA real e comportamentos ainda não estão implementados. | Os 10 inimigos catalogados não equivalem a 10 inimigos jogáveis. | Cada arquétipo precisa de prefab, controlador, estados, ataque, dano, morte e loot testados. |
| NS-04 | `_update_enemy()` aplica perseguição e ataque corpo a corpo genéricos; não usa o campo `behavior` do perfil para selecionar IA. | Tengu, ranged, tank, assassin, boss etc. não exibem comportamento correspondente. | Testes de comportamento por arquétipo e evidência visual. |
| NS-05 | O fluxo de derrota agenda respawn do ID `rival`; o callback ignora os dados do spawn e reconstrói via `_build_enemy()`. | O respawn é específico e não orientado por catálogo/área de forma geral. | Testes com relógio controlado: 30 s normal, 300 s boss, cancelamento, duplicidade e saída/retorno de área. |
| NS-06 | Teste de respawn não foi localizado na matriz de nove testes. | A regra de 30 s existe no SpawnDirector, mas não há evidência de integração real da regra. | Cobertura unitária e integrada do SpawnDirector. |
| NS-07 | Teste touch verifica emissão de INT e DEF; não verifica joystick, look drag, ataque, esquiva, pulo, multitouch, rotação ou safe areas. | O overlay pode passar teste e ainda falhar na usabilidade real. | Testes sintéticos para cada sinal e teste manual Android. |
| NS-08 | O personagem humanoide e o cenário são montados proceduralmente com primitivas; README identifica o manequim como provisório. | Não corresponde ao acabamento artístico final desejado. | Modelos originais rigados, animações, materiais, efeitos e áudio, aprovados em revisão visual. |
| NS-09 | A cena principal tem um único Rival inicial; o catálogo é usado para Slime Broto em condição específica. | A experiência ainda não é um mundo com variedade de encontros. | Encontros de região e spawn de pelo menos dois arquétipos diferentes na vertical slice. |
| NS-10 | Testes verificam lógica e presença de nós, não qualidade visual, colisões em cenários variados, frame pacing, bateria ou temperatura. | CI verde não certifica experiência do jogador. | Teste manual em dispositivo físico, sessões repetidas e telemetria. |

### Conclusão Ninja Shobu

**Estado:** base de protótipo com CI e exportação QA aprovadas; experiência completa ainda não validada.

O conjunto atual comprova partes de lógica, catálogo, save/load, HUD/controles em nível de contrato e exportação. Não comprova a vertical slice final. Prioridades de correção:
1. corrigir/validar ordem de restauração do save e construção do mundo;
2. implementar spawn orientado por dados e ciclo real de respawn;
3. implementar IA específica por arquétipo;
4. completar testes touch e combate sem manipulação artificial de estado;
5. medir e validar no aparelho-alvo sem exigir instalação enquanto o dispositivo estiver instável;
6. substituir placeholders visuais gradualmente.

### Gate de aceitação para uma vertical slice
- [ ] Inicialização nova e continuação de save concluído produzem estado correto.
- [ ] Menu, início, retorno e derrota funcionam sem travar.
- [ ] Movimento, câmera, ataque, defesa, esquiva, salto e interação funcionam por toque.
- [ ] Pelo menos dois arquétipos distintos aparecem naturalmente e têm IA distinta.
- [ ] Ataques têm telegraph, hitbox, dano, feedback e cooldown reproduzíveis.
- [ ] Morte concede recompensa uma única vez.
- [ ] Respawn de inimigo comum ocorre após 30 s sem duplicação.
- [ ] Salvar/carregar preserva progressão e estado de mundo.
- [ ] Não há crash em vitória, derrota, reinício e transição.
- [ ] Desempenho, memória, aquecimento e consumo são medidos no aparelho-alvo.
- [ ] Arte e animações deixam de depender do manequim procedural para a entrega artística.

## 3. NEXA INTERCONECT — critérios

| ID | Entrega | Aceite |
|---|---|---|
| NEX-01 | Documento central | Limites, princípios, arquitetura, riscos, fases e estado real versionados |
| NEX-02 | Policy Engine | Testes negativos e positivos; identidade confiável vem de contexto autenticado |
| NEX-03 | Autenticação | Sessão, revogação, expiração, recuperação e MFA para acesso privilegiado |
| NEX-04 | Integração | Escopos mínimos, timeout, rate limit, logs, repetição segura e revogação |
| NEX-05 | Auditoria | Leitura/exportação/alteração/exclusão sensíveis registradas sem vazar conteúdo |
| NEX-06 | Isolamento | Testes cruzados entre projetos/tenants não acessam dados alheios |
| NEX-07 | Operação | Backup restaurado, monitoramento, resposta a incidente e custo documentado |

## 4. NEXIRA — critérios do MVP local

Usar os critérios NEX-MEM-01 a NEX-MEM-12 em `NEXIRA_MVP_SPEC.md`. A aprovação exige todos os critérios obrigatórios, inclusive casos negativos, exportação, revogação e exclusão de derivados.

**Nota de baseline:** existe relato histórico de protótipo SQLite 0.1 com 8/8 testes aprovados, mas o código não foi localizado no repositório NEXA nesta revisão. Reproduzir a execução antes de reutilizar ou declarar esse protótipo como atual.

## 5. Segurança do aparelho Android

- Não instalar builds experimentais no Moto G04s enquanto houver aquecimento, descarga anormal ou falha de WhatsApp/áudio.
- Não solicitar reinicialização, desbloqueio, alteração de sistema, limpeza de dados ou permissão adicional sem autorização específica.
- Testes de CI e exportação em nuvem não substituem validação física.
- Quando houver estabilidade e autorização, coletar métricas de sessão, FPS/frame time, memória, temperatura percebida e bateria, com duração e condições documentadas.

## 6. Pacote de evidência por entrega

Toda entrega de software deve incluir:
- nome do projeto e componente;
- versão e build;
- branch e commit;
- origem e data;
- hash SHA-256 do artefato;
- testes executados e resultados;
- ambiente/dispositivo-alvo;
- limitações conhecidas;
- validação de instalação/execução quando aplicável;
- procedimento de reversão e preservação da versão estável.

## 7. Regra de governança

Nenhum merge para `main`, publicação, contratação, compartilhamento de dados, conexão de conta ou ação destrutiva é presumido por este documento. Cada uma exige o nível de autorização correspondente.
