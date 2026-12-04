# Padrão de Spec

## Especificação do sistema (traduzido do [ZeeSpec](https://vishalmysore.github.io/zeespec/))

### Como usar este guia

As 60 perguntas ajudam a tornar explícitas as decisões sobre o sistema. O site
do ZeeSpec orienta a escrever em linguagem comum, como ao explicar o projeto a
um colega, sem exigir código ou esquemas de banco de dados. Veja a
[apresentação oficial do método](https://vishalmysore.github.io/zeespec/).

O site e o formulário apresentam as perguntas e uma descrição de cada dimensão,
mas não oferecem uma explicação individual detalhada de todas elas. A ajuda
abaixo é uma interpretação para facilitar o preenchimento, apoiada também nos
modelos e no guia do autor indicados nas fontes ao final desta seção.

- **Como responder:** explica o tipo de decisão que a pergunta procura.
- **No DashCast:** oferece exemplos e pontos a decidir, usando as histórias de
  [CHECKLIST.md](CHECKLIST.md) como contexto. Os exemplos não aprovam regras novas
  nem determinam entidades, campos ou arquitetura.
- Responda em [SPEC-GERAL.md](SPEC-GERAL.md), mantendo este arquivo como padrão
  de consulta. Quando a resposta variar entre entidades, papéis ou operações,
  enumere esses casos em vez de procurar uma frase que sirva para tudo.
- Se algo não se aplicar, escreva **“não se aplica”** e explique o motivo. Se
  faltar uma decisão, use **“a definir: ...”** e descreva a dúvida. Não invente
  integrações, prazos, limites ou regras para preencher uma lacuna.
- Uma resposta pode remeter a outra seção. Verifique se as referências e as
  regras continuam coerentes entre si; repetir uma regra com palavras diferentes
  pode criar contradições.

Por exemplo, “o sistema deve ser rápido” ainda deixa uma decisão em aberto.
Identifique qual operação precisa de retorno rápido e, quando necessário,
defina uma medida verificável. Não assuma um prazo numérico sem decisão do grupo.
Responder às 60 perguntas ajuda a encontrar lacunas, mas não garante correção
do código nem substitui critérios de aceitação e TDD.

### 1. O QUE — O que o sistema é

Pense nos conceitos do domínio, seus dados, relações e estados válidos. Aqui,
“entidade” significa algo que o sistema precisa representar; não obriga que cada
conceito vire um model separado.

1. O que o sistema faz?

   **Como responder:** descreva a finalidade prática e as capacidades principais
   em uma frase ou pequeno parágrafo. Deixe os detalhes para as outras respostas.

   **No DashCast:** pense na interação por chat durante transmissões e no
   controle desse chat por streamers e moderadores.

2. Quais são as principais entidades do sistema?

   **Como responder:** liste os conceitos principais e explique brevemente o
   que representam e como se relacionam.

   **No DashCast:** avalie usuário, canal, sessão de transmissão, mensagem,
   vínculo de moderação, assinatura, timeout e reporte. Decida como distinguir
   canal, transmissão e chat, sem assumir que são a mesma coisa.

3. O que pode existir no sistema?

   **Como responder:** descreva as combinações, relações e quantidades válidas.
   A pergunta 2 identifica as peças; esta explica como podem existir juntas.

   **No DashCast:** pense em mensagens associadas à conversa de uma transmissão
   e em moderadores vinculados a um canal. Explicite as relações e quantidades
   que o grupo realmente definiu.

4. O que não pode existir no sistema?

   **Como responder:** enumere situações inválidas, relações impossíveis e
   conceitos que foram explicitamente excluídos do escopo.

   **No DashCast:** a US8 já recusa duas sessões ao vivo no mesmo canal. Avalie
   também quais registros não fazem sentido sem seu usuário, canal ou
   transmissão correspondente.

5. Quais informações devem estar sempre presentes?

   **Como responder:** indique os dados obrigatórios de cada entidade e em qual
   momento são exigidos. Identifique a quem cada informação pertence.

   **No DashCast:** para uma mensagem, pense em autor, conversa e conteúdo.
   Para um timeout temporário, esclareça como será determinado seu término.

6. Quais informações são opcionais?

   **Como responder:** liste os dados que podem faltar e o significado dessa
   ausência. Registre valores padrão somente se já tiverem sido decididos.

   **No DashCast:** avalie se um reporte exige justificativa e se um canal tem
   descrição opcional. São pontos a decidir, não campos já exigidos.

7. Em quais estados cada entidade pode estar?

   **Como responder:** liste as situações relevantes ao longo da vida de cada
   entidade. Estado é uma condição atual; ação é o que pode mudá-la.

   **No DashCast:** pense em transmissão ao vivo ou encerrada, assinatura ativa
   ou inativa e timeout vigente ou terminado. Não acrescente estados sem
   necessidade nas histórias.

8. Quais alterações são permitidas?

   **Como responder:** descreva quais dados e estados podem mudar e sob quais
   condições. As permissões de cada papel podem ser detalhadas em QUEM.

   **No DashCast:** encerrar transmissão, alterar slow mode e conceder ou revogar
   moderação são mudanças previstas nas histórias.

9. Quais alterações não são permitidas?

   **Como responder:** identifique mudanças proibidas e transições que não podem
   acontecer. Diferencie um estado inválido de uma tentativa de chegar a ele.

   **No DashCast:** o histórico deve ser preservado no encerramento (US10).
   Defina também se uma transmissão encerrada pode ser reaberta e se mensagens
   podem ser editadas; o guia não decide essas regras.

10. O que nunca deve ser armazenado?

    **Como responder:** identifique dados cuja persistência é proibida, inclusive
    em logs. Diferencie dados desnecessários de dados que precisam de proteção.

    **No DashCast:** um exemplo de restrição é não guardar senhas em texto puro.
    A existência de super chat, por si só, não exige armazenar dados de cartão
    nem implementar pagamento real.

### 2. ONDE — Onde as coisas acontecem

“Onde” abrange navegador, servidor, banco, telas, interfaces e serviços externos,
além de localização geográfica. Pense em acesso, armazenamento e circulação de
dados.

1. De onde o sistema pode ser acessado?

   **Como responder:** indique meio de acesso, dispositivos relevantes e limites
   de rede. Separe acesso pela web de publicação na internet.

   **No DashCast:** esclareça o uso pelo navegador e o endereço da execução local
   com Compose. “De qualquer lugar” depende de hospedagem e rede; deploy público
   não é exigido pelo checklist.

2. Onde as ações são executadas: do lado do usuário ou do sistema?

   **Como responder:** explique onde acontece cada parte: interação no navegador,
   validação e processamento no servidor, persistência no banco ou execução
   automática. Dizer apenas quem solicita não esclarece esse ponto.

   **No DashCast:** o navegador solicita enviar uma mensagem; o servidor precisa
   conferir as regras de envio. Ocultar um botão não substitui essa verificação.

3. Para onde os dados podem ir?

   **Como responder:** descreva destinos permitidos: armazenamento, navegador,
   participantes de uma conversa e serviços externos. Trata-se do fluxo dos
   dados, além da entidade à qual pertencem.

   **No DashCast:** pense no conteúdo enviado ao feed de um chat e nos reportes
   disponibilizados à moderação responsável. Esclareça o que chega a cada destino.

4. Para onde os dados NÃO podem ir?

   **Como responder:** liste destinos e exposições proibidos, considerando telas,
   respostas, logs e integrações. Um dado necessário no servidor pode não poder
   aparecer no navegador de outro usuário.

   **No DashCast:** avalie dados de autenticação e informações restritas de
   moderação. Defina os limites entre canais; não suponha que todo dado de um
   canal é necessariamente privado.

5. Onde estão os limites do sistema?

   **Como responder:** delimite o que o produto resolve e o que pertence a outro
   serviço ou fica fora da entrega.

   **No DashCast:** esclareça se “transmissão” representa uma sessão com chat ou
   inclui transporte de vídeo. O checklist não estabelece streaming de vídeo
   nem pagamento real como obrigações.

6. Em quais pontos os sistemas externos se conectam?

   **Como responder:** se houver integrações, identifique serviço, interface de
   entrada ou saída e dados envolvidos. Se não houver, registre isso.

   **No DashCast:** não presuma conexão com Twitch, YouTube ou provedor de
   pagamentos por causa do tema. Só descreva conexões que façam parte do escopo
   decidido.

7. Onde o acesso é restrito?

   **Como responder:** identifique áreas, operações e dados protegidos e a
   verificação que controla o acesso. QUEM detalha os atores autorizados.

   **No DashCast:** pense nas operações de moderação e no envio em chat apenas
   para assinantes. Distingua permissão para visualizar de permissão para enviar.

8. Onde podem ocorrer falhas?

   **Como responder:** identifique os pontos do percurso de uma operação que
   podem parar de funcionar. Aqui se localiza a falha; COMO explica a reação.

   **No DashCast:** considere conexão do navegador com o servidor, gravação no
   banco e atualização das mensagens nos demais navegadores.

9. Em quais pontos o sistema deve sempre responder?

   **Como responder:** identifique os fluxos críticos que precisam de retorno
   claro de sucesso, recusa ou indisponibilidade. O guia do autor relaciona a
   pergunta a caminhos com compromisso de disponibilidade e tempo de resposta.
   Isso não significa prometer funcionamento mesmo sem rede.

   **No DashCast:** pense no envio de mensagem, aplicação de timeout e abertura
   de transmissão. Esclareça como o usuário percebe o resultado e registre metas
   de tempo somente se forem definidas.

10. Onde o comportamento muda de acordo com a localização?

    **Como responder:** diga se país, idioma, fuso ou ambiente de acesso alteram
    alguma regra ou apresentação. Se “localização” tiver outro sentido relevante
    no projeto, explique qual.

    **No DashCast:** “não muda conforme a localização geográfica” pode ser válido.
    Ainda vale esclarecer a apresentação de horários se houver usuários em fusos
    diferentes.

### 3. QUANDO — Quando as coisas acontecem

Pense em gatilhos, ordem, duração e validade. “Quando” pode ser “após uma ação
válida”, sem envolver uma data do calendário. Para criação, atualização e
exclusão, percorra as entidades relevantes.

1. Quando algo é criado?

   **Como responder:** identifique o evento que provoca cada criação e as
   condições que precisam ser satisfeitas antes de confirmá-la.

   **No DashCast:** relacione a criação de sessão ao pedido de iniciar transmissão
   e a de mensagem a um envio autorizado. Considere as recusas previstas antes
   de considerar a criação concluída.

2. Quando algo é atualizado?

   **Como responder:** diga quais ações ou acontecimentos provocam mudanças nos
   registros e em que momento elas passam a valer.

   **No DashCast:** pense na mudança de slow mode, revogação de moderação e
   encerramento de transmissão. Esclareça o efeito sobre a próxima ação do
   usuário afetado.

3. Quando algo é excluído?

   **Como responder:** indique os gatilhos de exclusão e diferencie apagar do
   banco, ocultar da interface e arquivar. Nem toda entidade precisa ser apagada.

   **No DashCast:** a US7 exige retirar a mensagem do feed; a US10 exige arquivar
   a conversa ao encerrar. A política de exclusão física precisa ser explicitada
   se ainda não estiver definida.

4. Quando um processo começa?

   **Como responder:** identifique o evento de início de um fluxo e suas
   condições de entrada. Um processo pode envolver várias ações e registros.

   **No DashCast:** pense em quando a sessão passa a aceitar interação ou começa
   a vigência de um timeout. Diferencie clicar no botão de confirmar a operação
   no sistema.

5. Quando um processo termina?

   **Como responder:** descreva o que caracteriza conclusão, cancelamento ou
   interrupção de um fluxo e quais efeitos precisam ocorrer juntos.

   **No DashCast:** encerrar a transmissão envolve bloquear novas mensagens e
   preservar o histórico. Para um timeout, esclareça o instante em que a restrição
   deixa de vigorar.

6. Quando o sistema deve responder imediatamente?

   **Como responder:** liste decisões que o usuário precisa conhecer na própria
   interação, antes de continuar. Defina uma meta concreta para “imediatamente”
   se houver exigência de desempenho.

   **No DashCast:** o envio deve informar recusa por timeout ou slow mode;
   iniciar uma segunda sessão ativa deve informar a recusa correspondente.

7. Quando o sistema pode responder depois?

   **Como responder:** identifique tarefas que podem terminar após o retorno
   inicial e diferencie aceitar um pedido de concluir seu processamento. Se não
   houver tarefas assim, diga isso.

   **No DashCast:** avalie se alguma atualização visual admite atraso. Não
   confirme que uma mensagem foi salva antes de sua gravação só para dar um
   retorno mais rápido.

8. Quando o sistema deve tentar novamente?

   **Como responder:** diferencie falha temporária de recusa definitiva. Defina
   quais tentativas podem ser repetidas, por quem e com quais limites, se houver.

   **No DashCast:** reconectar após perda de rede difere de reenviar uma mensagem
   sem saber se foi salva. Considere duplicação e não invente quantidade de
   tentativas.

9. Quando o sistema deve bloquear ações?

   **Como responder:** liste condições de estado, tempo e permissão que impedem
   executar uma operação naquele momento.

   **No DashCast:** considere timeout vigente, intervalo de slow mode ainda não
   cumprido, ausência de assinatura ativa no modo restrito e chat encerrado.
   Inclua a recusa de nova sessão quando já há uma ativa no canal.

10. Quando algo expira?

    **Como responder:** identifique o que tem validade limitada, quando começa
    a contagem e a condição exata de término. Diferencie expirar de apagar.

    **No DashCast:** pense em timeout e assinatura. Se houver duração para
    destaque de super chat ou sessão de login, explicite-a após decisão; essas
    durações não são estabelecidas por este guia.

### 4. QUEM — Quem pode agir

Mapeie papéis para ações, dados e escopo. Uma permissão pode valer apenas para o
próprio canal; não assuma que um papel concede os mesmos poderes em todo o
sistema.

1. Quem pode usar o sistema?

   **Como responder:** identifique os papéis e diga se pessoas sem autenticação
   podem usar alguma parte. Possuir conta não autoriza todas as operações.

   **No DashCast:** há Espectador, Moderador e Streamer. Esclareça se visitantes
   podem visualizar chats e se uma pessoa pode exercer papéis diferentes em
   canais distintos.

2. Quem pode visualizar o quê?

   **Como responder:** relacione cada papel aos dados que pode consultar,
   incluindo diferenças entre dados públicos, próprios e restritos.

   **No DashCast:** percorra mensagens, histórico, reportes e informações de
   conta. Distingua leitura e participação em chat apenas para assinantes;
   a recusa da US2 é sobre envio.

3. Quem pode criar entidades ou registros?

   **Como responder:** liste quais atores podem criar cada tipo de registro e
   em qual contexto. Inclua ações automáticas somente quando existirem.

   **No DashCast:** relacione mensagens e reportes ao espectador, timeouts ao
   moderador e início de transmissão ao streamer, respeitando o canal e as
   condições de cada história.

4. Quem pode atualizar entidades ou registros?

   **Como responder:** indique quem pode mudar cada informação. Poder alterar
   um aspecto de um registro não implica poder alterar todos os seus dados.

   **No DashCast:** o moderador configura slow mode; o streamer gerencia vínculos
   de moderação e encerra sua transmissão. Edição de mensagens exige decisão
   própria se fizer parte do escopo.

5. Quem pode excluir entidades ou registros?

   **Como responder:** identifique quem pode excluir, ocultar ou arquivar cada
   tipo de registro. Use o sentido de exclusão definido em QUANDO 3.

   **No DashCast:** excluir mensagem inadequada pertence à US7 do moderador.
   Não derive dessa permissão o direito de excluir contas, canais ou todo o
   histórico.

6. Quem não pode acessar determinados dados?

   **Como responder:** explicite proibições importantes de leitura, inclusive
   entre pessoas com o mesmo papel. Complementa a lista positiva de QUEM 2.

   **No DashCast:** avalie quem não pode consultar reportes de outro canal ou
   dados privados de outra conta. Registre a visibilidade efetivamente decidida.

7. Quem aprova ações importantes?

   **Como responder:** diga se existe aprovação por outra pessoa, quem decide
   e quais ações a exigem. Autorização para executar uma ação não implica um
   fluxo de aprovação separado.

   **No DashCast:** o streamer decide conceder moderação. Esclareça se reportes
   exigem análise antes de uma medida; não introduza aprovação automática ou
   dupla aprovação sem requisito.

8. Quem dispara os principais eventos?

   **Como responder:** identifique quem ou o que inicia cada mudança relevante:
   pessoa, passagem do tempo ou serviço externo. Não exige adotar uma arquitetura
   de eventos.

   **No DashCast:** o streamer solicita início e encerramento; o moderador aplica
   timeout. O fim da vigência do timeout pode decorrer do tempo, sem ação humana.

9. Quem é responsável pelas ações?

   **Como responder:** identifique a quem a ação é atribuída e quem responde por
   seus efeitos. Se precisar de rastreabilidade, esclareça quais informações de
   autoria precisam ser preservadas.

   **No DashCast:** diferencie autor da mensagem, pessoa que reportou e moderador
   que aplicou uma medida. Isso não exige, por si só, um sistema novo de auditoria.

10. Quem nunca deve ter permissão para agir?

    **Como responder:** enumere proibições de execução por ação, alvo e escopo.
    “Nunca” vale para a operação especificada, não necessariamente para qualquer
    uso do produto.

    **No DashCast:** o moderador não pode aplicar timeout ao streamer nem a outro
    moderador do canal (US5). Estar autenticado também não concede poderes de
    moderação em qualquer canal.

### 5. POR QUE — Por que as regras existem

Explique a finalidade das decisões anteriores. Relacione uma regra a um problema
concreto, sem criar uma justificativa fictícia nem transformar o exemplo de
outro produto em obrigação do DashCast.

1. Por que este sistema existe?

   **Como responder:** descreva o problema do público que o produto procura
   resolver e o benefício esperado. O QUE 1 descreve a capacidade; esta pergunta
   explica a necessidade.

   **No DashCast:** pense na necessidade de interação e organização das conversas
   durante transmissões e no apoio à moderação.

2. Por que cada funcionalidade existe?

   **Como responder:** associe cada funcionalidade a uma necessidade ou objetivo
   do usuário. Use os objetivos das histórias para evitar justificativas vagas.

   **No DashCast:** slow mode ajuda a controlar o ritmo; reportes chamam a atenção
   da moderação; gerenciar moderadores permite distribuir o controle do chat.

3. Por que determinadas ações são permitidas?

   **Como responder:** explique por que o ator autorizado precisa daquela
   capacidade para exercer seu papel. Relacione permissão, objetivo e escopo.

   **No DashCast:** permitir ao moderador remover mensagens viabiliza a função
   de moderação prevista na US7.

4. Por que determinadas ações são bloqueadas?

   **Como responder:** associe cada recusa ao dano, conflito ou violação que
   pretende evitar. Não basta repetir que a operação é proibida.

   **No DashCast:** explique o objetivo de impedir mensagens durante timeout e
   duas transmissões simultâneas no mesmo canal. Se o motivo de uma regra não
   estiver claro, registre a dúvida.

5. Por que alguns dados têm acesso restrito?

   **Como responder:** explique o prejuízo de uma exposição indevida e quem
   precisa da informação para cumprir sua função.

   **No DashCast:** pense em privacidade de conta e informações de moderação.
   A justificativa depende da política de acesso escolhida em QUEM e ONDE.

6. Por que as validações são necessárias?

   **Como responder:** associe cada verificação ao erro ou estado inválido que
   evita. Diferencie formato de entrada e regra de negócio quando necessário.

   **No DashCast:** verificar assinatura ativa sustenta o modo restrito; verificar
   o alvo do timeout sustenta as recusas da US5. Validações de conteúdo precisam
   dos limites efetivamente decididos.

7. Por que o momento em que algo acontece é importante?

   **Como responder:** explique consequências de fazer uma ação cedo, tarde ou
   fora de ordem. Relacione a resposta aos prazos e gatilhos de QUANDO.

   **No DashCast:** timeout e slow mode dependem do instante da tentativa de
   envio; conferir apenas na abertura da página pode usar uma condição que já
   mudou.

8. Por que algumas ações são irreversíveis?

   **Como responder:** para cada ação definida como irreversível, explique por
   que desfazê-la seria impossível ou incompatível com o produto. Se não houver
   essa definição, não invente uma.

   **No DashCast:** não conclua que excluir mensagem ou encerrar transmissão é
   irreversível só pelo nome. Esclareça a política de restauração e reabertura
   se essas possibilidades forem relevantes.

9. Por que essas restrições são impostas?

   **Como responder:** explique os motivos gerais dos limites: integridade,
   escopo, capacidade ou obrigações concretas. POR QUE 4 justifica uma recusa
   específica; aqui cabe a visão conjunta das restrições.

   **No DashCast:** relacione limites de atuação ao canal responsável e ao escopo
   aprovado. Não acrescente obrigações legais ou de retenção copiadas dos
   exemplos de biblioteca do ZeeSpec.

10. Por que o sistema deve falhar em vez de tentar adivinhar?

    **Como responder:** identifique decisões em que presumir um valor ou uma
    permissão produziria resultado indevido. “Falhar” pode significar recusar com
    explicação; não significa derrubar o sistema inteiro.

    **No DashCast:** se não for possível verificar a assinatura, não presuma que
    está ativa. Diferencie ausência de confirmação de assinatura comprovadamente
    inativa e defina a resposta de cada caso.

### 6. COMO — Como o sistema se comporta

Descreva resultados observáveis nos casos de sucesso, recusa e falha técnica.
Os modelos do CLI também usam COMO para escolhas de tecnologia, mas as dez
perguntas adotadas aqui se concentram no comportamento. Registre decisões
técnicas existentes quando forem necessárias para esclarecer esse comportamento.

1. Como o sistema responde às ações do usuário?

   **Como responder:** descreva resultado visível, alteração realizada e retorno
   em caso de recusa. Percorra os fluxos principais sem precisar listar todos os
   detalhes de implementação.

   **No DashCast:** no envio válido, explique como a mensagem passa a aparecer;
   no recusado, explique o aviso e a ausência de criação indevida.

2. Como o sistema se comporta quando faltam dados?

   **Como responder:** diferencie campo obrigatório ausente, informação opcional
   ausente e registro referenciado inexistente. Diga quando pedir correção, usar
   um padrão já definido ou recusar.

   **No DashCast:** pense em envio sem conteúdo ou para transmissão inexistente.
   Não crie silenciosamente uma transmissão ou um autor para completar o pedido.

3. Como o sistema lida com entradas inválidas?

   **Como responder:** descreva o que acontece quando há um valor informado,
   mas ele viola formato, faixa ou regra. Diga como corrigir o pedido e se alguma
   alteração foi realizada.

   **No DashCast:** avalie intervalo de slow mode fora da faixa que o grupo
   definir ou alvo de timeout proibido. A faixa numérica precisa ser decidida.

4. Como o sistema lida com erros?

   **Como responder:** descreva comunicação e diagnóstico: aviso compreensível,
   distinção entre causas e eventual registro técnico. Esta pergunta se sobrepõe
   à seguinte; mantenha a coerência.

   **No DashCast:** diferencie “envio bloqueado por timeout” de “não foi possível
   salvar a mensagem”. O usuário precisa compreender a situação sem receber
   detalhes internos ou credenciais.

5. Como o sistema se comporta quando algo falha?

   **Como responder:** descreva os efeitos durante a indisponibilidade de um
   componente ou interrupção de uma operação: o que continua funcionando e o
   que não pode ser considerado concluído.

   **No DashCast:** falha na gravação não confirma a mensagem. Falha na
   atualização do feed após a gravação precisa ser distinguida de mensagem
   não salva.

6. Como o sistema se recupera de uma falha?

   **Como responder:** descreva como voltar ao funcionamento: reconexão, nova
   consulta, tentativa manual ou automática e tratamento de alterações parciais.
   Não prometa recuperação que não foi definida.

   **No DashCast:** avalie como atualizar o feed após reconectar e verificar se
   uma mensagem já foi registrada antes de reenviá-la.

7. Como o sistema faz cumprir as regras?

   **Como responder:** explique onde as regras são verificadas e como uma
   operação proibida é impedida. Se houver várias interfaces de entrada, elas
   precisam respeitar as mesmas decisões.

   **No DashCast:** verifique papel, canal, timeout, slow mode e assinatura no
   servidor, mesmo diante de requisição feita sem usar os botões da tela.

8. Como o sistema evita comportamentos inesperados?

   **Como responder:** identifique repetições, ações simultâneas e sequências
   fora do esperado; descreva o resultado que deve permanecer previsível.
   Não basta responder “com testes”.

   **No DashCast:** considere dois pedidos simultâneos para iniciar transmissão
   e tentativa de moderação após revogação da permissão. Evitar mensagens
   duplicadas por repetição também exige decisão explícita.

9. Como o sistema se comporta sob estresse?

   **Como responder:** descreva o efeito de muitos acessos ou pedidos: limites
   definidos, priorização, atraso ou recusa clara. Diferencie regra de negócio
   de meta de capacidade técnica.

   **No DashCast:** slow mode controla o ritmo, mas não comprova capacidade para
   muitos usuários. Se não houver meta de carga, registre a lacuna sem inventar
   números ou garantir desempenho ilimitado.

10. Como o sistema mantém a consistência?

    **Como responder:** diga quais condições precisam continuar verdadeiras
    mesmo com falhas ou ações simultâneas e quais alterações devem ocorrer juntas.
    Explique o efeito esperado antes de escolher a solução técnica.

    **No DashCast:** dois pedidos simultâneos não podem deixar duas sessões
    ativas no mesmo canal. Encerrar uma transmissão deve respeitar o bloqueio
    de novos envios e a preservação do histórico da US10.

### Fontes e limites da ajuda

Consulta realizada em **04/12/2026**, usando fontes do próprio ZeeSpec:

- [Site e apresentação das 60 perguntas](https://vishalmysore.github.io/zeespec/):
  dimensões, fluxo e exemplo de como combinar regra, ator, motivo e comportamento.
- [Formulário oficial](https://vishalmysore.github.io/zeespec/app/) e
  [definição das dimensões no código do formulário](https://github.com/vishalmysore/zeespec/blob/main/web/src/dimensions.js):
  enunciados e descrições dos seis grupos; não há ajuda detalhada individual
  nessa definição das perguntas.
- [Modelos oficiais do CLI](https://github.com/vishalmysore/zeespec/tree/main/src/templates):
  exemplos em linguagem comum para dados, permissões, gatilhos, ambiente, regras
  e tecnologia. Os modelos não têm exatamente o formato das 60 perguntas; em
  particular, COMO também aborda arquitetura e ferramentas.
- [Guia do autor para projetos novos e existentes](https://github.com/vishalmysore/zeespec/blob/main/greenfield.md):
  esclarece algumas perguntas, incluindo fluxos de dados, escopo, caminhos
  críticos, expiração, recuperação e consistência; recomenda respostas claras
  e resolução de contradições.
- [Introdução escrita pelo autor](https://github.com/vishalmysore/zeespec/blob/main/zeespecintro.md):
  explica a intenção de tornar decisões e lacunas explícitas.

As explicações e os exemplos do DashCast são uma adaptação, não uma tradução
de respostas oficiais. [CHECKLIST.md](CHECKLIST.md) foi usado como contexto das
histórias e de suas recusas; ele próprio informa que não substitui a consulta
à proposta original aprovada. Nenhuma pergunta foi respondida pelo grupo apenas
por ter recebido um exemplo neste guia.

## Especificação de feature (ou fix, ou o que precisar de uma)

A ideia é se basear nas perguntas acima, de maneira a responder com uma frase ou pequeno texto cada uma das perguntas maiores, fechando para esse caso mais específico de feature, fix, etc.
Deve haver também uma seção de critérios de aceitação.
Dessa forma, deve ser utilizado pelo menos:

- O QUE
- QUEM
- POR QUE
- COMO
