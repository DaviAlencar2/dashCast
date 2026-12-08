# DashCast — Histórias de usuário e proposta de divisão

A proposta e o checklist contêm as mesmas dez histórias. A proposta descreve a intenção do usuário e explicita quatro recusas. O checklist detalha resultados observáveis, mas deixa o objetivo de cada usuário implícito. Este documento reúne as duas perspectivas. O conceito geral descreve os papéis e o padrão SDD orienta a escrita das specs.

Há uma divergência de vocabulário na proposta. A descrição do moderador menciona “apenas seguidores”, enquanto a US2 e o checklist exigem assinatura ativa no canal. Para a US2, vale o critério explícito de assinantes. A existência de um modo separado para seguidores fica em aberto.

## US1 — Enviar mensagem no chat

Como espectador, quero enviar uma mensagem no chat da transmissão ao vivo, para interagir em tempo real com o streamer e com os demais participantes.

**Aceitação.** A mensagem enviada aparece para os participantes da transmissão em tempo real. Verificar separadamente as duas recusas de envio.

**Recusa 1.** O envio da mensagem é recusado se o espectador enviar uma nova mensagem antes de decorrido o intervalo definido pelo modo lento (slow mode) da transmissão ou se ele estiver sob punição ativa (timeout).

## US2 — Participar de chat restrito

Como espectador, quero participar do chat em salas com restrição de acesso, para dialogar em debates exclusivos para apoiadores do canal.

**Aceitação.** No modo apenas assinantes, uma assinatura ativa no canal permite o envio, respeitadas as regras da US1. Uma assinatura de outro canal não satisfaz esse requisito.

**Recusa 2.** O envio da mensagem é recusado quando o chat estiver configurado como “modo apenas assinantes” e o espectador não possuir uma assinatura ativa do respectivo canal.

## US3 — Enviar super chat

Como espectador, quero enviar uma mensagem destacada (super chat), para garantir maior visibilidade ao meu comentário fixado no topo do chat durante a transmissão.

**Aceitação.** O comentário enviado como super chat fica destacado e fixado no topo do chat da transmissão.

## US4 — Reportar mensagem ofensiva

Como espectador, quero reportar uma mensagem ofensiva para a equipe de moderação, para alertar sobre violações de conduta na transmissão.

**Aceitação.** A equipe de moderação consegue identificar a mensagem que o espectador reportou.

## US5 — Aplicar timeout

Como moderador, quero silenciar temporariamente (timeout) um espectador no chat, para impedir temporariamente que usuários que violaram as regras continuem enviando mensagens.

**Aceitação.** Enquanto o timeout estiver ativo, o espectador fica impedido de enviar mensagens. Verificar as recusas para os dois alvos protegidos.

**Recusa 3.** A aplicação do silenciamento é recusada se o usuário alvo for o próprio streamer ou outro moderador do canal.

## US6 — Configurar slow mode

Como moderador, quero configurar o tempo do modo lento (slow mode) do chat, para reduzir a velocidade das mensagens em momentos de pico da transmissão.

**Aceitação.** O streamer ou moderador configura a duração do modo lento na transmissão. Enquanto vigente, o intervalo entre mensagens é fixo de 10 segundos por usuário. Ao completar esse intervalo, o próximo envio é permitido. Alterar ou reativar o modo reinicia sua duração e exige nova espera de 10 segundos para todos, conforme a [spec da US06](specs/us06/SPEC.md).

## US7 — Excluir mensagem inadequada

Como moderador, quero excluir uma mensagem inadequada do chat, para que ela deixe de ser visível no feed dos demais espectadores da live.

**Aceitação.** Após a exclusão, os demais espectadores deixam de ver a mensagem no feed da live.

## US8 — Iniciar transmissão

Como streamer, quero iniciar uma nova sessão de transmissão ao vivo com chat integrado, para abrir a sala de bate-papo e interagir com minha comunidade.

**Aceitação.** A abertura disponibiliza a sala de chat da transmissão. Uma tentativa de abertura duplicada mantém apenas a sessão já ativa no canal.

**Recusa 4.** A abertura da transmissão é recusada se o streamer já possuir outra sessão de transmissão com status “ao vivo” em andamento no mesmo canal.

## US9 — Gerenciar moderadores

Como streamer, quero conceder ou revogar permissões de moderação a um espectador do meu canal, para delegar o controle de conduta do chat a membros de confiança da comunidade.

**Aceitação.** Após a concessão, o espectador pode executar ações de moderação naquele canal. Após a revogação, perde essa permissão.

## US10 — Encerrar transmissão

Como streamer, quero encerrar a sessão de transmissão ao vivo, para congelar o chat para novas mensagens e arquivar o histórico da conversa.

**Aceitação.** Ao encerrar a sessão, o chat deixa de aceitar novas mensagens e o histórico da conversa fica arquivado.

## Divisão proposta

A divisão segue a sugestão do Arthur. Davi assume o fluxo das mensagens no chat, do envio à exclusão. Arthur assume o ciclo da transmissão e as regras de moderação. Cada integrante responde pela spec, pela interface, pelas regras de negócio e pelos testes das suas cinco histórias. Os pontos são estimativas iniciais de esforço relativo para revisão após o detalhamento das specs.

| Davi Leite Alencar Bezerra | Pontos | Arthur Felipe Araujo da Silva | Pontos |
| --- | ---: | --- | ---: |
| US1 · Enviar mensagem no chat | 8 | US5 · Aplicar timeout | 5 |
| US2 · Participar de chat restrito | 5 | US6 · Configurar modo lento | 3 |
| US3 · Enviar super chat | 3 | US8 · Iniciar transmissão | 5 |
| US4 · Reportar mensagem ofensiva | 2 | US9 · Gerenciar moderadores | 3 |
| US7 · Excluir mensagem inadequada | 2 | US10 · Encerrar transmissão | 4 |
| **Total** | **20** | **Total** | **20** |

### Ordem de implementação

A primeira entrega integrada é a **US8 do Arthur + o envio básico da US1 do Davi**. A US1 começa assim que houver uma transmissão aberta para associar à mensagem. O aceite completo da US1 vem depois de ligar o envio ao timeout da US5 e ao modo lento da US6.

| Etapa | Arthur | Davi | Dependência ou teste em conjunto |
| --- | --- | --- | --- |
| 1 · Abrir a live | Implementar **US8** com a base de canal e transmissão. Com o canal disponível, implementar **US9** para conceder, consultar e revogar moderação. | Preparar os testes de envio usando o contrato da transmissão. | A US8 entrega o ID da live e a consulta do seu estado. A US9 entrega a consulta de permissão por usuário e canal. |
| 2 · Enviar e configurar | Com **US8 e US9**, implementar **US5** (timeout) e **US6** (modo lento). A **US10** pode começar assim que a US8 entrar. | Com **US8**, implementar o envio e o feed da **US1**. Com **US5 e US6**, completar as validações do envio. | Abrir uma live, enviar de um navegador e ver a mensagem em outro. Depois verificar as duas recusas de envio e, com a US10, o bloqueio após o encerramento e a preservação do histórico. |
| 3 · Completar o chat | Revisar com Davi os pontos em que o chat consome as permissões e o estado da transmissão. | Implementar **US2** sobre o envio da US1. Em seguida, ligar a **US3** ao mesmo fluxo de envio. Com mensagens da **US1** e permissões da **US9**, implementar **US4** (reportar) e **US7** (excluir). | Conferir assinatura no canal e destaque no feed. Conferir que o reporte chega à moderação, que a exclusão some também em outro navegador e que a permissão revogada impede ação no canal. |

US4 e US7 podem avançar assim que as duas bases estiverem disponíveis, na ordem que for mais conveniente para Davi. A US10 pode ter suas regras testadas junto à US8. O aceite de congelamento do chat e arquivamento usa mensagens reais da US1.

### Contratos e arquivos compartilhados

| Responsável | Implementa e mantém | Interface que o outro usa |
| --- | --- | --- |
| Arthur | `Canal`, `Transmissao`, permissões por canal e timeout. Também mantém os campos de estado da live e de configuração do chat no modelo de transmissão. | ID, canal e estado da transmissão, modo apenas assinantes, intervalo do modo lento, timeout ativo e permissão de moderador naquele canal. |
| Davi | `Mensagem`, `Reporte`, vínculo de assinatura para a US2, envio, consulta do feed e interface do chat. | Fluxo de envio e consulta das mensagens que Arthur precisa exercitar para validar restrições e encerramento. |

- Na US8, Arthur publica a base de canal e transmissão com suas migrations antes de Davi ligar `Mensagem` à live. Na US2, Davi acrescenta o vínculo de assinatura depois da migration de `Canal` e combina com Arthur o campo de modo restrito na transmissão.
- Arthur altera a política e o estado de moderação. Davi concentra a leitura desses dados e as recusas no fluxo de envio. O teste integrado da US1 combina as duas partes com registros reais.
- Quando duas histórias precisarem alterar o mesmo arquivo ou criar migrations no mesmo app, integrem primeiro a alteração da história da qual a outra depende. Atualizem a segunda branch a partir dessa base antes de gerar sua migration.

## Documentos consultados

[Proposta do DashCast](dashcast-especificacao.md) · [Checklist, seção 3](CHECKLIST.md) · [Conceito do sistema](SPEC-GERAL.md) · [Padrão SDD](PADRAO-SDD.md) · [Enunciado, seções 4 e 8](trabalho-final-especificacao.md)
