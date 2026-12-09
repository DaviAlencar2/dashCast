# US04 — Reportar mensagem ofensiva

## O QUE

Permitir que um participante reporte uma mensagem do chat para que a moderação
identifique o conteúdo e seu autor na transmissão.

## QUEM

Participantes autenticados que conseguem ler uma mensagem podem reportá-la.
O dono e os moderadores do canal consultam os reportes da transmissão, conforme
a autorização da [US09](../us09/SPEC.md).

## POR QUE

O reporte permite que o espectador sinalize um possível problema de conduta e
que a equipe localize a mensagem sem depender de copiar seu texto.

## COMO

A ação **Reportar** é exibida junto da mensagem. A sala e o feed HTMX usam o
mesmo fragmento HTML para apresentar o botão e manter o link do reporte para
a mensagem, inclusive no caso de um Super Chat. O servidor identifica quem
reportou pela sessão e confere se a mensagem pertence à transmissão da rota.
Cada pessoa pode registrar um reporte por mensagem. Repetir a ação recupera
o reporte já registrado.

O app `apps.reportes` mantém a entidade de reporte e consulta as mensagens do
app `apps.chat`. A autorização de consulta usa a mesma regra de moderação do
canal implementada pela US09.

Na sala, pessoas autorizadas encontram **Mensagens reportadas**. A consulta
mostra o texto, o autor, quem reportou e o horário do reporte. O link **Ver no
chat** aparece enquanto a mensagem estiver visível no feed. Após a exclusão
pela US07, o painel preserva o reporte e exibe **Mensagem excluída** no lugar
do link. O servidor verifica a permissão do canal a cada consulta, inclusive
para quem acessa a URL diretamente.

Reportar preserva a mensagem no chat. A exclusão pertence à US07.
A ação de reportar fica disponível no histórico para participantes autenticados
que conseguem ler a mensagem. A consulta também pode ser aberta após a live.

## Critérios de aceitação

1. Uma pessoa autenticada reporta uma mensagem existente e recebe confirmação.
2. O reporte registra a mensagem e a pessoa da sessão. Repetir o envio
   da mesma pessoa preserva um único registro.
3. O dono ou um moderador autorizado do canal pode identificar a mensagem
   reportada. A listagem é limitada à transmissão escolhida.
4. Uma pessoa sem permissão naquele canal, inclusive após ter a moderação
   revogada, tem a consulta recusada pelo servidor.
5. A rota de reporte aceita POST com CSRF e recusa mensagens de outra
   transmissão sem gravar dados.
6. Após a exclusão de uma mensagem pela moderação, o reporte continua
   identificável no painel e informa que a mensagem foi excluída. As outras
   mensagens reportadas que estão visíveis mantêm o link para o chat.
