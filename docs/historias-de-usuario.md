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

**Aceitação.** O intervalo configurado pelo moderador passa a valer para o envio de mensagens na transmissão. Depois de decorrido o intervalo, o modo lento libera o próximo envio.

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

### Pontos de integração

- **Envio e ciclo da live (US1, US8 e US10).** Combinar como o chat identifica a transmissão e consulta seu estado. Integrar a abertura da sala, o envio de mensagens durante a live e o bloqueio de novos envios após o encerramento, com preservação do histórico.
- **Envio e restrições (US1, US5 e US6).** Combinar como o chat consulta o timeout ativo e o intervalo do modo lento. Validar juntos o envio permitido e as duas recusas, com uma mensagem compreensível ao espectador.
- **Mensagens e permissões (US4, US7 e US9).** Combinar como o chat identifica os moderadores do canal. Validar a entrega do reporte à moderação e verificar que, após a revogação da permissão, o usuário perde a capacidade de excluir mensagens naquele canal.

## Documentos consultados

[Proposta do DashCast](dashcast-especificacao.md) · [Checklist, seção 3](CHECKLIST.md) · [Conceito do sistema](SPEC-GERAL.md) · [Padrão SDD](PADRAO-SDD.md) · [Enunciado, seções 4 e 8](trabalho-final-especificacao.md)
