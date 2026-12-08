# Aplicar timeout - US05

## O QUE

Deve ser possível silenciar um espectador no chat por um período definido ou
permanentemente, impedindo seus envios no canal enquanto o timeout estiver ativo.

## QUEM

O streamer e qualquer moderador do canal podem aplicar e remover timeouts.
A aplicação deve ser recusada se o alvo for o streamer ou outro moderador
daquele canal. O moderador também não pode silenciar a si próprio.
A autorização deve seguir os relacionamentos definidos em
[AUTORIZACAO.md](../AUTORIZACAO.md), com a permissão de moderação da
[US09](../us09/SPEC.md).

## POR QUE

Para impedir que espectadores que violaram as regras continuem enviando
mensagens no chat enquanto a punição estiver ativa.

## COMO

Deve haver uma listagem dos espectadores participantes da live, com busca pelo
nome do usuário, a partir da qual o streamer ou moderador possa aplicar timeout.
A ação também deve estar disponível ao clicar em um usuário diretamente no
chat enquanto as mensagens são exibidas.

Ao abrir a interface de timeout, deve ser apresentado um pequeno formulário
apenas com o tempo da punição. A duração é opcional, em minutos inteiros, sem
valor padrão e sem limites de negócio. Não informar duração significa aplicar
uma punição permanente. Os limites técnicos de representação e a precisão
necessária para a remoção permanecem em aberto.

Para aplicar timeout, o canal deve possuir uma transmissão ativa e o
espectador deve estar participando dela. Não deve ser possível selecionar
um espectador que não participa da transmissão.

A presença deve ser representada por uma entidade que relaciona usuário,
transmissão e última confirmação, com um único registro por par usuário e
transmissão. Ao entrar na transmissão, o registro deve ser criado ou atualizado.
As consultas periódicas do feed feitas pelo navegador devem renovar a última
confirmação, inclusive para quem apenas acompanha as mensagens.
A presença é válida dentro de uma janela após essa confirmação. A referência
informada é de 5 segundos; o valor foi apresentado como exemplo e permanece
pendente de confirmação definitiva. Uma presença vencida deixa de satisfazer
a condição de participação para aplicar timeout.

O sistema deve verificar a permissão no canal e recusar os alvos protegidos.
Não deve ser possível reaplicar timeout a um espectador que já possua um
ativo naquele canal. As recusas devem apresentar uma mensagem compreensível
ao usuário. O espectador deve receber um toast informando que levou um timeout.
O aviso deve ser entregue por Server-Sent Events (SSE), recebido por HTMX e
sua extensão SSE no template, somente depois da confirmação da transação do
timeout no banco. Uma transação desfeita ou com erro não deve emitir o aviso.
O transporte e a apresentação do aviso não substituem a validação do envio
no servidor.

O timeout deve ser uma entidade no app `apps.transmissoes`, conforme
[TRANSMISSAO.md](../TRANSMISSAO.md), vinculado ao usuário e ao canal, e não
somente à transmissão em que foi aplicado. O encerramento da live não limita
seu escopo: ele continua sujeito à duração definida ou à remoção.

Enquanto a punição estiver ativa no canal, o envio de mensagens da
[US01](../us01/SPEC.md) deve ser recusado, sem gravar a mensagem.
O servidor deve consultar os timeouts do usuário naquele canal ao tentar
enviar uma mensagem e verificar se existe algum ativo.

Qualquer moderador do canal ou o streamer pode remover o timeout, inclusive
quando permanente, sem exigir transmissão ativa. A punição deve ser preservada
no histórico, desativada: a remoção deve preencher ou alterar a duração de
modo que `criação + duração` corresponda ao momento da remoção. Uma punição
já expirada ou removida não pode ser removida novamente.
Após a remoção ou o término da punição, ela deixa de impedir o envio,
permanecendo aplicáveis as demais regras do chat.

Um espectador com timeout ativo no canal não pode receber permissão de
moderador naquele canal. É necessário aguardar a expiração ou remover a
punição antes da concessão, conforme a [US09](../us09/SPEC.md).

Conforme a [divisão de responsabilidades](../../historias-de-usuario.md),
Arthur mantém a entidade de timeout e sua consulta no app de transmissões;
Davi integra essa consulta ao fluxo de envio. O formato desse contrato
permanece em aberto.

A proteção de concorrência deve usar advisory locks transacionais do
PostgreSQL para o par usuário e canal. Antes de verificar as condições e
gravar, a operação deve adquirir o lock correspondente. Aplicações para o
mesmo par aguardam e reavaliam o estado após obter o lock, impedindo duas
punições ativas. Pares de canais diferentes não devem compartilhar esse lock.
Remoção, concessão de moderação e envio devem coordenar as regras de timeout
pelo mesmo par, dentro da transação correspondente. O lock independe de já
existir um timeout e é liberado ao terminar a transação.

## QUANDO

A duração começa a contar a partir do momento em que o timeout é salvo.
Para uma punição com duração definida, o servidor deve verificar no envio
se o prazo já passou: `criação + duração <= horário atual` indica que o
timeout expirou e deixou de estar ativo. A conversão da duração considera
a unidade de minutos.

No instante exato da igualdade, o timeout já está expirado.
Um timeout permanente não expira pelo decurso de tempo e pode ser removido
por um moderador do canal ou pelo streamer.

## Critérios de aceitação

1. O streamer ou um moderador do canal consegue localizar um participante da live pela listagem com busca por nome e abrir a ação de timeout. A mesma ação pode ser aberta ao clicar no usuário no chat.
2. O formulário permite informar minutos inteiros, sem limites de negócio nem valor padrão; deixar a duração vazia representa punição permanente.
3. A aplicação exige transmissão ativa no canal e participação do espectador nessa transmissão. A tentativa sem essas condições é recusada, sem aplicar a punição.
4. A autorização para aplicar ou remover timeout é verificada no canal da operação. Uma permissão de moderação de outro canal não autoriza a ação.
5. Tentativas de aplicar timeout ao streamer, a outro moderador do canal ou a si próprio como moderador são recusadas com mensagem compreensível, sem aplicar a punição.
6. A tentativa de reaplicar timeout enquanto o espectador já possui um ativo naquele canal é recusada, sem substituir a punição existente.
7. O espectador recebe um toast por SSE, tratado por HTMX no template, após a confirmação do timeout no banco. Falha ou rollback da transação não gera o aviso.
8. O timeout é vinculado ao usuário e ao canal. Enquanto estiver ativo, impede o envio nesse canal, inclusive em uma nova transmissão.
9. A duração começa no salvamento. Quando o horário atual alcança ou ultrapassa criação mais duração, a consulta feita no envio considera o timeout expirado e ele deixa de bloquear a mensagem, observadas as demais regras do chat.
10. Um timeout permanente continua bloqueando o envio até ser removido, independentemente do tempo decorrido.
11. Qualquer moderador do canal ou o streamer consegue remover um timeout ativo, inclusive permanente e sem live ativa. O registro é preservado com duração ajustada para terminar no instante da remoção. Nova remoção de punição expirada ou já removida é recusada.
12. A concessão de moderação a um espectador com timeout ativo naquele canal é recusada. Após a expiração ou remoção, essa punição deixa de impedir a concessão, observadas as demais regras da US09.
13. A entrada e as consultas do feed mantêm um único registro de presença por usuário e transmissão, atualizando a última confirmação. Usuários com presença vencida não são elegíveis para aplicação de timeout.
14. Duas aplicações simultâneas para o mesmo usuário e canal são coordenadas por advisory lock transacional, inclusive na primeira criação. Se a primeira punição ainda estiver ativa, a segunda aplicação é recusada.
15. A aplicação em um canal não adquire o mesmo advisory lock de aplicações em outro canal. A coordenação com remoção, concessão de moderação e envio preserva as regras de timeout do par usuário e canal.

## Pontos em aberto

As perguntas abaixo aguardam definição do Arthur; não estabelecem regras.

1. **Precisão e persistência da duração:** como conciliar a entrada em minutos inteiros com a alteração da duração para uma remoção que pode ocorrer após poucos segundos? Qual será a representação técnica, sem criar limites de negócio, e o histórico precisa preservar também a duração originalmente aplicada?
2. **Presença:** a janela definitiva será de 5 segundos? No instante exato do limite ela ainda será válida? Em qual app ficará a entidade, como tratar múltiplas abas e qual será o destino dos registros antigos? A busca será por nome completo ou nome de usuário?
3. **Remoção:** é necessário que o espectador esteja presente para remover a punição, mesmo sem exigir live ativa? Como a interface localizará punições ativas fora de uma transmissão?
4. **Avisos e interface:** o que o toast mostrará além da informação de punição? Onde ficará a listagem de espectadores? Como SSE tratará reconexões, avisos perdidos e repetição do mesmo aviso? Como o evento será compartilhado entre os workers do servidor?
5. **Contrato:** qual será o formato da consulta de timeout ativo usada pelo envio e como a entidade disponibilizará esse estado?
6. **Chave do advisory lock:** qual será o mapeamento estável do par usuário e canal, considerando os IDs de 64 bits do projeto, para evitar conflitos entre pares diferentes? Como será organizada a aquisição dos demais locks necessários às permissões e ao estado da live?

Os critérios que dependem dessas respostas deverão ser detalhados após a definição.
