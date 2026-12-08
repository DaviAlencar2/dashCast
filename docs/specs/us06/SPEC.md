# Configurar slow mode - US06

## O QUE

Deve ser possível configurar o tempo do modo lento do chat, limitando a
frequência de envio de mensagens pelos espectadores na transmissão.

## QUEM

O moderador do canal pode configurar o tempo do modo lento. A autorização
deve seguir os relacionamentos definidos em
[AUTORIZACAO.md](../AUTORIZACAO.md), com a permissão de moderação da
[US09](../us09/SPEC.md).

## POR QUE

Para reduzir a velocidade das mensagens em momentos de pico da transmissão.

## COMO

O moderador deve conseguir configurar o intervalo do modo lento do chat.
A localização da ação e os detalhes da interface permanecem em aberto.

A transmissão já possui os modos normal e slow e um campo de tempo, conforme
[TRANSMISSAO.md](../TRANSMISSAO.md) e a [US08](../us08/SPEC.md). As definições
existentes desse campo são: minutos inteiros, preenchimento opcional, mínimo
de 1 quando preenchido e ausência de limite máximo de negócio. Frações são
recusadas, conforme a implementação existente da transmissão.

O documento de transmissão descreve o tempo vazio como slow
"infinitamente". O significado desse estado para o envio de mensagens e sua
relação com a configuração feita pelo moderador permanecem em aberto, como
já registrado na [US01](../us01/SPEC.md).

Com o modo lento em vigor, uma nova mensagem do espectador deve ser recusada
antes de decorrido o intervalo definido. Após o intervalo, o modo lento deve
deixar de impedir o envio, observadas as demais regras do chat.

Conforme a [divisão de responsabilidades](../../historias-de-usuario.md),
Arthur mantém a configuração na transmissão; Davi integra sua leitura e a
recusa ao fluxo de envio. O contrato do cálculo do intervalo permanece em aberto.

## Critérios de aceitação

1. Um moderador consegue configurar o intervalo do modo lento da transmissão, com permissão verificada no canal correspondente.
2. Uma permissão de moderação de outro canal não autoriza a configuração.
3. O intervalo configurado passa a ser considerado pelo envio de mensagens da US01; o momento em que uma alteração começa a valer permanece em aberto.
4. Uma nova mensagem enviada pelo espectador antes de decorrido o intervalo é recusada com mensagem compreensível, sem gravação.
5. Depois de decorrido o intervalo, o modo lento deixa de impedir o próximo envio, observadas as demais regras do chat.
6. As regras já definidas para o campo de tempo da transmissão são preservadas; a relação desse campo com a configuração do moderador depende das respostas abaixo.

## Pontos em aberto

As perguntas abaixo aguardam definição do Arthur; não estabelecem regras.

1. **Campo e unidade:** a configuração do moderador usará diretamente o campo existente em minutos ou haverá outra definição? Como ela se relacionará com a configuração inicial da US08? `Mesmo campo. Vai atualizar esas configuração inicial.`
2. **Tempo vazio:** o que significa slow "infinitamente" para o envio? Como esse estado será configurado e apresentado? `Slow mode sem fim programado. Slow ativado sem tempo.`
3. **Ativação e desativação:** o moderador poderá alternar entre os modos normal e slow ou apenas alterar o tempo? Como será feita essa operação? `Poderá alternar entre os modos, streamer também. Haverá uma opção no gerenciamento da live para mudar o modo.`
4. **Permissões adicionais:** o streamer também poderá alterar essa configuração? Streamer e moderadores estarão sujeitos ao intervalo no envio? `Sim e sim.`
5. **Contagem:** qual mensagem inicia a contagem do intervalo? Tentativas recusadas alteram essa contagem? Como funciona a primeira mensagem do espectador? `A contagem deve ser por espectador. Tentativas recusadas não devem reiniciar contagem. A primeira inicia a contagem dele.`
6. **Limite temporal:** qual será a regra no instante exato em que o intervalo se completar? `Poderá ser enviada a mensagem.`
7. **Alteração durante a live:** a mudança afeta os espectadores que já estão aguardando? A contagem será preservada, reiniciada ou tratada de outra forma? `Afeta. Reinicia.`
8. **Estado da transmissão:** em quais estados da live a configuração poderá ser alterada? O que acontece com a contagem ao desativar e reativar o modo lento?
9. **Interface e avisos:** onde ficará a configuração, como o modo vigente será mostrado e o aviso de recusa informará o tempo restante?
10. **Integração e simultaneidade:** como será feita a consulta da configuração e da mensagem usada na contagem? Como tratar envios simultâneos e alterações simultâneas do intervalo?

Os critérios que dependem dessas respostas deverão ser detalhados após a definição.
