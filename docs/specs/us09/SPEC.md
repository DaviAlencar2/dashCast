# Gerenciar moderadores - US09

## O QUE

Deve ser possível conceder e revogar permissões de moderação a espectadores
de um canal.

## QUEM

O streamer deve conseguir gerenciar as permissões de moderação do próprio
canal. A autorização deve seguir os relacionamentos definidos em
[AUTORIZACAO.md](../AUTORIZACAO.md), sem usar papéis Django.

Conforme [TRANSMISSAO.md](../TRANSMISSAO.md), o canal possui uma lista de
moderadores. A permissão de moderação é vinculada ao canal correspondente.

## POR QUE

Para que o streamer possa delegar o controle de conduta do chat a membros
de confiança da comunidade.

## COMO

O painel do streamer deve oferecer uma listagem de usuários que seguem seu
canal, com busca para selecionar quem receberá permissão de moderação.
Seguir e assinar são vínculos distintos: possuir assinatura não é o critério
de elegibilidade para receber moderação. A listagem de moderadores deve
mostrar as ações disponíveis sobre cada vínculo.
Seguidores que já são moderadores continuam identificados na listagem de
seguidores, mas não aparecem como candidatos nem recebem botão de concessão.
O painel do canal concentra seguidores e moderadores; espectadores, timeout
e configuração de slow mode ficam na sala do chat.

O gerenciamento não exige transmissão ativa. Somente o dono do canal pode
conceder ou revogar moderação. A tentativa de conceder ao próprio dono é
recusada, pois ele já pode executar as ações de moderação e gerenciar os
moderadores sem receber esse vínculo.

Conceder a quem já é moderador ou revogar de quem não possui a permissão
deve ser recusado, preservando os vínculos existentes.

Após a concessão, o usuário deve poder executar as ações de moderação naquele
canal. Após a revogação, deve perder essa permissão. A autorização deve ser
verificada no servidor, respeitando o escopo do canal.

Não há diferenciação de poderes entre os moderadores. Um mesmo usuário pode
moderar vários canais, e não há limite de negócio para a quantidade de
moderadores por canal.

O vínculo de moderação deve ser uma entidade em `apps.transmissoes`,
relacionando usuário, canal e data e hora da concessão. Não deve haver
histórico de concessões e revogações desse vínculo. Os relacionamentos de
seguimento e moderação estão em [TRANSMISSAO.md](../TRANSMISSAO.md).

Concessão e revogação devem gerar notificação semelhante à da US05: aviso
por SSE recebido por HTMX no template, após a confirmação da operação no banco.

Um espectador com timeout ativo no canal não pode receber permissão de
moderador nesse canal. O streamer deve aguardar a expiração ou remover o
timeout antes de conceder a permissão, conforme a [US05](../us05/SPEC.md).

A consulta dessa permissão será usada nas operações de
[timeout](../us05/SPEC.md), [slow mode](../us06/SPEC.md), reporte e exclusão
de mensagens, conforme a [divisão de responsabilidades](../../historias-de-usuario.md).
As consultas devem considerar o dono ou o vínculo de moderação atual do
usuário naquele canal.

## Critérios de aceitação

1. O dono do canal consegue selecionar um seguidor pela listagem com busca no painel e conceder permissão de moderação. Não é necessário que esse seguidor possua assinatura.
2. O dono do canal consegue revogar a permissão concedida.
3. Tentativas de gerenciar a moderação de um canal por quem não é seu dono são recusadas, sem alterar as permissões.
4. Após a concessão, a autorização permite as operações de moderação previstas para aquele canal; após a revogação, essas operações deixam de ser autorizadas por esse vínculo.
5. Ser moderador de um canal não concede permissão de moderação em outro.
6. Conceder moderação a um espectador com timeout ativo naquele canal é recusado, sem conceder a permissão. Após a expiração ou remoção, a punição deixa de impedir a concessão, observadas as demais regras de elegibilidade.
7. Concessão ao próprio dono, concessão repetida, concessão a quem não segue o canal e revogação sem vínculo são recusadas sem alterar permissões.
8. Concessão e revogação funcionam sem transmissão ativa. Um usuário pode moderar vários canais, sem limite de negócio para o número de moderadores por canal.
9. O vínculo registra a data e hora da concessão em `apps.transmissoes`. Sua revogação retira o vínculo, sem manter histórico de concessões e revogações.
10. A concessão e a revogação confirmadas no banco geram uma notificação por SSE e HTMX. Uma operação recusada ou desfeita não gera aviso de sucesso.
