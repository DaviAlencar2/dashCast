# US01 — Enviar mensagem no chat

## O QUE

Exibir o chat de cada transmissão e permitir o envio de mensagens durante a
sessão ao vivo. A primeira etapa entrega o envio e o feed compartilhado.

## QUEM

Participantes com conta autenticada podem abrir o chat. A sessão, o canal e o
autor são determinados pelo servidor. A regra para transmissões de assinantes
está na [US02](../us02/SPEC.md).

## POR QUE

A conversa permite que o público interaja com o streamer e com os outros
participantes da transmissão.

## COMO

A navegação lista as transmissões ao vivo. O painel do canal também dá acesso
ao chat da sessão ativa e ao histórico das sessões encerradas. O formulário
envia texto por POST com CSRF. Cada mensagem pertence a uma transmissão e
registra autor, texto e instante. O feed é exibido por ordem de gravação e o
navegador consulta novas mensagens em intervalos de dois segundos, sem recarregar
a página. Os envios e o encerramento são serializados pelo banco. Encerrar
bloqueia novos envios e preserva as mensagens da sessão.

## Critérios de aceitação

1. Uma mensagem válida aparece no feed da mesma transmissão para outros participantes sem recarregar a página.
2. Texto vazio, usuário anônimo e tentativa de enviar após o encerramento são recusados sem gravação.
3. O histórico encerrado permanece consultável. Uma nova sessão começa com seu próprio feed.
4. A implementação das recusas por timeout e slow mode depende da US05 e da US06. A US06 define intervalo fixo de 10 segundos por usuário enquanto o modo lento estiver vigente; o campo em minutos da transmissão define quanto tempo esse modo permanece ativo.
