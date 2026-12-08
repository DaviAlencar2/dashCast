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

O streamer deve conseguir selecionar um espectador e conceder ou revogar sua
permissão de moderação no canal. A localização das ações e a forma de seleção
permanecem em aberto.

Após a concessão, o usuário deve poder executar as ações de moderação naquele
canal. Após a revogação, deve perder essa permissão. A autorização deve ser
verificada no servidor, respeitando o escopo do canal.

Um espectador com timeout ativo no canal não pode receber permissão de
moderador nesse canal. O streamer deve aguardar a expiração ou remover o
timeout antes de conceder a permissão, conforme a [US05](../us05/SPEC.md).

A consulta dessa permissão será usada nas operações de
[timeout](../us05/SPEC.md), [slow mode](../us06/SPEC.md), reporte e exclusão
de mensagens, conforme a [divisão de responsabilidades](../../historias-de-usuario.md).
O formato da consulta e a representação do vínculo permanecem em aberto.

## Critérios de aceitação

1. O dono do canal consegue conceder permissão de moderação a um espectador, conforme a elegibilidade ainda a definir.
2. O dono do canal consegue revogar a permissão concedida.
3. Tentativas de gerenciar a moderação de um canal por quem não é seu dono são recusadas, sem alterar as permissões.
4. Após a concessão, a autorização permite as operações de moderação previstas para aquele canal; após a revogação, essas operações deixam de ser autorizadas por esse vínculo.
5. Ser moderador de um canal não concede permissão de moderação em outro.
6. Conceder moderação a um espectador com timeout ativo naquele canal é recusado, sem conceder a permissão. Após a expiração ou remoção, a punição deixa de impedir a concessão, observadas as demais regras de elegibilidade.

## Pontos em aberto

As perguntas abaixo aguardam definição do Arthur; não estabelecem regras.

1. **Elegibilidade:** qualquer conta poderá ser escolhida ou o espectador precisará ter participado do canal? Como identificar essa participação?
2. **Próprio streamer:** será possível conceder o vínculo de moderador ao dono do canal? Como tratar essa tentativa?
3. **Repetição:** como tratar a concessão a quem já é moderador e a revogação de quem não possui o vínculo?
4. **Usuário inexistente:** como será feita a busca e qual será o comportamento quando o usuário informado não existir?
5. **Estado da transmissão:** o gerenciamento exige uma live ativa ou poderá ser feito independentemente dela?
6. **Interface e avisos:** onde ficarão as ações, como os moderadores serão listados e haverá confirmação ou notificação para concessão e revogação?
7. **Alcance das permissões:** haverá diferenciação de permissões entre moderadores? Além de aplicar e remover timeout, já definidos na US05, quais poderes de moderação o streamer terá por ser dono, independentemente de um vínculo de moderador?
8. **Mudança durante operações:** como tratar uma revogação enquanto uma ação de moderação estiver em andamento? Qual será o comportamento das telas já abertas?
9. **Dados e integração:** como representar o vínculo, em qual app ficará e qual será o contrato de consulta por usuário e canal? Será necessário registrar histórico de concessões e revogações?
10. **Vários canais:** o documento de transmissão menciona moderação de várias transmissões. Um mesmo usuário poderá acumular vínculos de moderador em canais diferentes? Haverá limites para a quantidade de moderadores por canal?

Os critérios que dependem dessas respostas deverão ser detalhados após a definição.
