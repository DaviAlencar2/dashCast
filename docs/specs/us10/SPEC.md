# Encerrar transmissão - US10

## O QUE

Deve ser possível encerrar uma transmissão ativa referente a um canal no sistema, congelando o chat para novas mensagens e arquivando o histórico da conversa.

## QUEM

O usuário deve conseguir encerrar lives referentes unicamente ao seu canal.
A autorização deve seguir os relacionamentos definidos em [AUTORIZACAO.md](../AUTORIZACAO.md).

## POR QUE

Para que o streamer possa finalizar a sessão de interação com seu público, impedindo novos envios no chat e preservando as mensagens da transmissão encerrada.

## COMO

Streamer deve entrar na tela do seu canal, visualizar um botão de encerrar live referente à transmissão ativa e clicar nele.
Em seguida a transmissão deve ser encerrada, registrando o momento do encerramento conforme [TRANSMISSAO.md](../TRANSMISSAO.md).
O chat deve deixar de aceitar novas mensagens e seu histórico deve ser arquivado, mantendo as mensagens vinculadas à transmissão encerrada.
Se a transmissão já estiver encerrada ou não houver transmissão ativa, o sistema deve informar a situação e recusar a operação, preservando o primeiro registro de encerramento e sem alterar os dados existentes.

## Critérios de aceitação

1. Apenas o dono do canal pode encerrar sua transmissão. Tentativas de outros usuários devem ser recusadas, informando a falta de permissão e sem alterar a transmissão ou as mensagens.
2. Ao encerrar uma transmissão ativa, ela deve deixar de estar ao vivo e ter o momento do encerramento registrado.
3. Após o encerramento, tentativas de envio de novas mensagens devem ser recusadas, informando que a transmissão foi encerrada e sem salvar a mensagem.
4. As mensagens existentes devem ser preservadas e continuar vinculadas à transmissão encerrada, compondo o histórico arquivado da conversa.
5. O encerramento deve permitir iniciar outra transmissão no mesmo canal, conforme a [US08](../us08/SPEC.md), mantendo o histórico anterior vinculado à sessão encerrada.
6. Tentativas de encerrar uma transmissão já encerrada ou sem transmissão ativa devem informar a situação e ser recusadas, sem criar ou sobrescrever registros de encerramento e preservando o primeiro horário registrado.
