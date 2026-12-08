# Configurar slow mode - US06

## O QUE

Deve ser possível ativar e desativar o modo lento de uma transmissão e
configurar quanto tempo ele permanecerá ativo. Enquanto estiver ativo,
cada usuário deve aguardar 10 segundos entre mensagens.

## QUEM

O streamer e os moderadores do canal podem configurar o modo lento.
Streamer e moderadores também estão sujeitos ao intervalo entre mensagens.
A autorização deve seguir os relacionamentos definidos em
[AUTORIZACAO.md](../AUTORIZACAO.md), com a permissão de moderação da
[US09](../us09/SPEC.md).

## POR QUE

Para reduzir a velocidade das mensagens em momentos de pico da transmissão.

## COMO

O painel de gerenciamento da live, dentro da sala do chat, deve oferecer um botão para configurar o
modo lento e um status visual simples indicando o modo vigente. Essa
configuração somente pode ser alterada enquanto a transmissão estiver ativa.

A transmissão já possui os modos normal e slow e um campo de tempo, conforme
[TRANSMISSAO.md](../TRANSMISSAO.md) e a [US08](../us08/SPEC.md). A configuração
do moderador ou streamer deve atualizar esse mesmo campo: ele representa a
duração até o modo lento desligar, em minutos inteiros, com preenchimento
opcional, mínimo de 1 quando preenchido e sem máximo de negócio. Frações
devem ser recusadas. Sem duração, o modo lento permanece ativo sem fim programado.

O intervalo entre mensagens é fixo de 10 segundos e não é o campo de duração
do modo lento. A contagem é por usuário e transmissão. A primeira mensagem
permitida inicia a contagem do usuário; tentativas recusadas não a reiniciam.

Antes de completar 10 segundos, uma nova mensagem deve ser recusada sem
gravação. No instante exato de completar o intervalo, o envio já é permitido,
observadas as demais regras do chat. A mensagem de recusa não precisa exibir
o tempo restante.

Alterar ou reativar o modo lento afeta os participantes que já estavam
aguardando: todos devem esperar 10 segundos a partir da alteração, inclusive
quem ainda não enviou mensagens. A duração até o modo desligar também
recomeça nessa alteração. Depois dessa espera, cada envio permitido inicia
a próxima contagem individual. Desativar o modo lento retira essa restrição;
reativá-lo inicia uma nova contagem.

A concorrência entre configuração e envio deve ser coordenada por advisory
locks do PostgreSQL, de modo que a configuração e a contagem consideradas
na validação correspondam ao estado aplicado pela operação.

Conforme a [divisão de responsabilidades](../../historias-de-usuario.md),
Arthur mantém a configuração e seus marcos temporais na transmissão; Davi
integra sua leitura e a recusa ao fluxo de envio da [US01](../us01/SPEC.md).

## QUANDO

O modo lento fica vigente após sua ativação, até ser desativado ou até
decorrer a duração configurada. Sem duração, continua vigente até a
desativação ou o encerramento da transmissão. Uma alteração ou reativação
reinicia o prazo de vigência e a espera de 10 segundos dos participantes.

## Critérios de aceitação

1. O streamer ou um moderador consegue alternar os modos normal e slow e configurar a duração do modo lento pelo painel de gerenciamento de uma transmissão ativa.
2. Uma permissão de moderação de outro canal não autoriza a configuração.
3. A configuração atualiza o mesmo campo de duração usado na US08: aceita minutos inteiros a partir de 1, sem máximo de negócio, ou campo vazio para manter o modo sem fim programado. Frações são recusadas sem alterar a configuração.
4. Com o modo lento vigente, cada usuário, inclusive streamer e moderadores, deve respeitar 10 segundos entre mensagens. Uma tentativa antecipada é recusada sem gravação e sem reiniciar a contagem.
5. Ao completar exatamente os 10 segundos, o próximo envio pode ocorrer, observadas as demais regras do chat. Usuários diferentes mantêm contagens individuais.
6. Alterar ou reativar o modo lento reinicia sua duração e obriga todos os participantes a esperar 10 segundos a partir dessa alteração, substituindo a contagem anterior.
7. Ao decorrer a duração configurada ou ao desativar o modo lento, ele deixa de restringir o envio. Sem duração, não há desligamento programado.
8. A interface mostra o modo vigente por um status visual. As recusas são compreensíveis e não precisam informar o tempo restante.
9. Tentativas de alterar a configuração de uma transmissão encerrada são recusadas sem modificar seus dados.
10. Envios e alterações simultâneas são coordenados por advisory locks e não permitem ignorar o intervalo nem aplicar uma configuração desatualizada.
