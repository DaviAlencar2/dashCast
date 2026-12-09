# US07 — Excluir mensagem inadequada

## O QUE

Permitir que a moderação retire uma mensagem comum ou um Super Chat da
conversa durante a transmissão.

## QUEM

O dono do canal e os moderadores com permissão atual naquele canal, conforme
a [US09](../us09/SPEC.md).

## POR QUE

Retirar conteúdo inadequado do feed que os espectadores acompanham ao vivo.

## COMO

A ação **Excluir** aparece ao lado da mensagem durante a live. O POST exige
CSRF. O servidor verifica se a mensagem pertence à sessão da rota e se a
pessoa pode moderar o canal. A exclusão registra o horário e preserva a
mensagem no banco para manter referências como os reportes da US04.

Quem abre a sala vê apenas as mensagens visíveis, também no histórico. Para
quem já acompanha a live, a atualização HTMX indica quais itens anteriores
devem sair do feed. A resposta JSON fornece os mesmos identificadores no
campo `excluidas`, de acordo com o cursor do cliente.

Ao excluir um Super Chat, o servidor tira o destaque ou a reserva de vaga e
reorganiza os destaques que ainda aguardam. Cada mensagem que já entrou
mantém seu horário original. A exclusão mantém a contagem de envios na cota
da [US03](../us03/SPEC.md).

## Critérios de aceitação

1. O dono e moderadores do canal conseguem excluir uma mensagem da sessão
   ativa. Repetir a operação preserva o primeiro horário de exclusão.
2. Espectadores e moderadores de outro canal recebem uma recusa. A
   autorização deixa de valer após a revogação do vínculo.
3. Uma mensagem de outra sessão e uma live já encerrada são recusadas.
4. A mensagem some para quem já está na sala na próxima atualização e
   para quem abre a sala depois. As demais mensagens continuam no feed.
5. Um Super Chat excluído sai do carrossel ou da fila. Uma vaga liberada é
   destinada ao próximo da fila, que tem direito aos 30 segundos completos.

## Verificação da interface

Abra a mesma live em duas sessões, com o dono do canal e um espectador. Com
um rascunho no formulário do espectador, exclua uma mensagem pela sessão do
dono. A próxima atualização deve retirar apenas a mensagem selecionada e
preservar o rascunho. Envie um Super Chat e repita a exclusão enquanto ele
estiver no carrossel. As duas exibições da mensagem devem desaparecer.
