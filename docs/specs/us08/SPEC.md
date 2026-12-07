# Iniciar transmissão - US08

## O QUE

Deve ser possível iniciar uma transmissão referente a um canal no sistema, configurando seus dados.

## QUEM

O usuário deve conseguir iniciar lives referentes unicamente ao seu canal.
A autorização deve seguir os relacionamentos definidos em [AUTORIZACAO.md](../AUTORIZACAO.md).

## POR QUE

Para que uma transmissão seja iniciada e o sistema possa oferecer a completude de suas funcionalidades principais relacionadas ao chat.

## COMO

Streamer deve entrar na tela do seu canal, visualizar um botão de iniciar live e clicar nele.
Em seguida deve preencher as informações referentes a transmissão, encontradas em [TRANSMISSAO.md](../TRANSMISSAO.md), deve confirmar o preenchimento e então a transmissão deve ser criada e iniciada.

## Critérios de aceitação

1. Apenas uma transmissão ativa por vez. Caso o canal já possua uma ativa, a rota de iniciar transmissão deve redirecionar ao painel do canal com um aviso, sem exibir o formulário nem criar outra sessão, tanto no acesso direto quanto na tentativa de envio.
2. Transmissão deve começar no modo selecionado pelo usuário (slow ou normal).
3. Caso seja selecionado modo slow deve ser solicitado o tempo de maneira opcional.
4. Quando preenchido, o tempo do slow deve seguir as regras de [TRANSMISSAO.md](../TRANSMISSAO.md). Valores inválidos devem ser recusados, informando o erro e sem iniciar a transmissão.
