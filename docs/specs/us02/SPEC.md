# US02 — Participar de chat restrito

## O QUE

Aplicar a restrição de envio no chat configurado para apenas assinantes.

## QUEM

Um participante autenticado pode enviar se possuir uma assinatura ativa
do canal da transmissão. A leitura do feed continua disponível aos
participantes autenticados.

## POR QUE

O canal pode reservar o envio de mensagens para quem possui assinatura ativa.

## COMO

Usar o tipo `Transmissao.Tipo.ASSINANTES` da [transmissão](../TRANSMISSAO.md).
Cada assinatura liga usuário e canal, com um estado por vínculo. Nesta etapa,
o estado é configurado pela administração do Django para demonstrar o fluxo.
O servidor confere o vínculo a cada tentativa de envio.

## Critérios de aceitação

1. A assinatura ativa do canal permite o envio na sessão restrita.
2. Assinatura ausente, cancelada, aguardando pagamento ou ativa apenas em outro canal recusa o envio com aviso e sem gravação.
3. O chat de tipo normal permite envio sem assinatura, observadas as demais regras da [US01](../us01/SPEC.md).
