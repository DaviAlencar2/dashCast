# US03 — Enviar Super Chat

## O QUE

Permitir que o espectador envie uma mensagem destacada durante a transmissão.
Ela aparece na ordem do feed, com fundo diferenciado, e ganha uma vaga
temporária no carrossel no topo da sala.

## QUEM

Participantes que podem enviar mensagens de acordo com a
[US01](../us01/SPEC.md) e a [US02](../us02/SPEC.md) também podem enviar
Super Chats. No chat restrito, o envio exige assinatura ativa do canal.
Ao iniciar a live, o streamer define quantos Super Chats cada pessoa pode
enviar naquela transmissão. O padrão é um envio por não assinante e dois por
assinante ativo do canal. O valor zero desativa o Super Chat para aquele grupo.

## POR QUE

Destacar um comentário dá a ele mais visibilidade para quem acompanha a live.
O limite de vagas mantém a conversa visível quando chegam muitos destaques.

## QUANDO

O feed exibe o Super Chat assim que ele é enviado, inclusive enquanto aguarda
uma vaga. O carrossel admite até três destaques por transmissão e os recebe
por ordem de envio. Cada mensagem ocupa sua vaga por 30 segundos a partir da
entrada no carrossel. Ao expirar, sai do carrossel e continua na posição
original do feed, com o fundo diferenciado.

O fim da live encerra a exibição no carrossel. As mensagens ficam no histórico
da conversa, na ordem em que foram enviadas.

O Super Chat usa uma unidade do limite no momento do envio. A fila e a
expiração no carrossel não devolvem essa unidade. Uma nova live começa com
uma nova contagem por pessoa.

## COMO

O formulário da sala oferece a opção de enviar um Super Chat pelo mesmo fluxo
usado para mensagens comuns, incluindo as recusas por timeout e modo lento.
O servidor registra na mensagem o horário de entrada no carrossel. A
atribuição da próxima vaga acontece na mesma
transação que grava a mensagem. A duração fixa permite calcular o fim da vaga
a partir do horário de entrada.

O servidor verifica a assinatura ativa do canal no envio e conta todos os
Super Chats que a pessoa já enviou naquela live. Quando o limite é atingido,
o servidor recusa o Super Chat com um aviso. As mensagens comuns seguem as
regras de envio da sala.

A cada dois segundos, o HTMX solicita ao Django as mensagens posteriores ao
último ID recebido, os destaques ativos e o estado da sala. A resposta HTML
acrescenta as mensagens ao feed e atualiza o carrossel e a moderação. O relógio
do servidor define quais destaques estão ativos para quem já está na sala e
para quem acabou de entrar.

## Critérios de aceitação

1. O envio válido aparece no feed com fundo diferenciado, sem recarregar a
   sala de quem acompanha a transmissão.
2. Os três primeiros Super Chats podem ficar visíveis juntos no topo. O quarto
   fica visível no feed enquanto aguarda sua vez.
3. Ao completar 30 segundos, a vaga fica disponível para a próxima mensagem.
   Cada destaque tem seu próprio horário de entrada e de saída.
4. A entrada e a saída do carrossel são visíveis na próxima atualização da sala,
   inclusive quando nenhuma mensagem nova chega. Os horários são os mesmos para
   quem está na sala e para quem abre a página depois.
5. A sala preserva a posição de cada Super Chat no feed e no histórico. Tentativas
   sem permissão de envio recebem a recusa prevista pelas regras do chat.
6. O streamer pode iniciar a live com os limites padrão ou informar outros
   valores inteiros a partir de zero. Lives abertas com o padrão permitem um
   Super Chat por não assinante e dois por assinante ativo do canal.
7. O servidor aplica o limite configurado para a pessoa, inclusive quando o
   destaque anterior já saiu do carrossel. A recusa não registra mensagem e
   uma nova transmissão começa com a contagem zerada.
