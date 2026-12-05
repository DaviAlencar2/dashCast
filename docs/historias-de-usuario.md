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

Cada integrante assume a spec, a implementação e os testes das suas cinco histórias. A sequência abaixo permite desenvolver em paralelo e indica quando conferir o comportamento entre as entregas.

| Etapa | Davi Leite Alencar Bezerra | Arthur Felipe Araujo da Silva | Verificação em conjunto |
| --- | --- | --- | --- |
| 1 | US8 · Iniciar transmissão | US9 · Conceder e revogar moderação | Identificar o canal da sessão e verificar em qual canal a permissão vale. |
| 2 | US1 · Enviar mensagem | US5 · Aplicar timeout e US6 · Configurar modo lento | Exercitar o envio permitido e cada impedimento no chat da mesma transmissão. |
| 3 | US2 · Participar de chat restrito e US3 · Enviar super chat | US4 · Reportar mensagem e US7 · Excluir mensagem | Conferir o acesso por assinatura, a visibilidade do destaque, a chegada do reporte e a retirada da mensagem do feed. |
| 4 | US10 · Encerrar transmissão | Revisar o fluxo de moderação com Davi | Encerrar uma live com conversa, verificar o bloqueio de novos envios e a preservação do histórico. |

Davi acompanha a transmissão da abertura ao arquivamento. Arthur acompanha as permissões e a atuação da moderação sobre o chat. Os dois ficam responsáveis por histórias com recusas explícitas. Nos testes de recusa, conferir a mensagem apresentada e que a operação recusada não alterou os dados.

## Documentos consultados

[Proposta do DashCast](dashcast-especificacao.md) · [Checklist, seção 3](CHECKLIST.md) · [Conceito do sistema](SPEC-GERAL.md) · [Padrão SDD](PADRAO-SDD.md) · [Enunciado, seções 4 e 8](trabalho-final-especificacao.md)
