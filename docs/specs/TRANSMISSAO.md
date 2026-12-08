# Decisões arquiteturais referentes a transmissão

## Entidades

### Usuário

#### Propriedades

- Nome (nome completo)
- Nome de usuário
- Senha

### Canal

#### Propriedades

- Nome
- Dono (usuário, 1:1)
- Lista de moderadores, pelo vínculo de moderação (um usuário pode moderar
  vários canais, sem limite de negócio para moderadores por canal).
- Lista de seguidores, pelo vínculo de seguimento, distinto de assinatura.

A criação do canal é opcional e ocorre após o cadastro. Usuários sem canal
seguem para a página inicial após o login e podem escolher criar o canal
quando quiserem iniciar suas próprias transmissões.
Se o usuário já possuir um canal, acessar a rota de criação por GET ou POST
deve redirecionar ao painel com um aviso de que ele já possui um canal, sem
criar outro ou alterar o existente.

### Transmissão

#### Propriedades

- Nome
- Modo
  - Slow
  - Normal
- Tempo p/ o modo slow, em minutos
  - Define a duração até o modo lento desligar, não o intervalo entre mensagens.
  - Tipo inteiro (`int`), sem aceitar valores fracionários.
  - Quando preenchido, mínimo de 1 minuto e sem limite máximo de negócio.
  - Pode estar vazio e manter o modo lento sem fim programado.
- Tipo
  - Normal
  - Apenas para assinantes
- Limites de Super Chat por pessoa, para assinantes ativos e não assinantes,
  definidos ao iniciar a live conforme a [US03](us03/SPEC.md).
- Canal (apenas um por transmissão)
- Iniciada em
- Encerrada em

Enquanto o modo lento estiver vigente, o intervalo entre mensagens é fixo
de 10 segundos por usuário, incluindo streamer e moderadores. Alterar ou
reativar o modo reinicia sua duração e exige uma nova espera de 10 segundos
para todos. A implementação deve registrar os marcos temporais necessários
para esses prazos. As regras estão na [US06](us06/SPEC.md).

### Seguimento

Relaciona usuário e canal seguido. É um vínculo distinto de assinatura e
não concede acesso de assinante ao chat restrito. A [US09](us09/SPEC.md)
usa os seguidores como candidatos à concessão de moderação.

#### Propriedades

- Usuário que segue.
- Canal seguido.

### Moderação

O vínculo deve ficar em `apps.transmissoes`, conforme a [US09](us09/SPEC.md).

#### Propriedades

- Usuário que recebeu a permissão.
- Canal no qual pode moderar.
- Data e hora da concessão.

Somente o dono concede ou revoga o vínculo. A concessão exige que o usuário
siga o canal e não possua timeout ativo nele. O próprio dono não recebe o
vínculo, pois já tem os poderes de moderação. Não há poderes diferentes entre
moderadores, e não se mantém histórico de concessões e revogações desse vínculo.

### Assinatura

#### Propriedades

- Canal (um canal pode ter várias assinaturas)
- Usuário (um usuário pode ter várias assinaturas com canais diferentes)
- Status
  - Cancelada
  - Ativa
  - Esperando pagamento

### Timeout

A entidade deve ficar no app `apps.transmissoes`. As regras da operação estão
na [US05](us05/SPEC.md).

#### Propriedades

- Canal ao qual a punição se aplica.
- Usuário que recebeu a punição.
- Momento de criação, correspondente ao salvamento do timeout.
- Duração opcional, informada em minutos inteiros, sem valor padrão nem limites
  de negócio. Ausência de duração representa punição permanente.

A entrada é em minutos inteiros, mas a representação da duração deve
comportar o intervalo exato entre criação e remoção, inclusive abaixo de um minuto.

O timeout é do canal e não de uma transmissão específica. Não pode haver
reaplicação enquanto o usuário já possuir um timeout ativo naquele canal.
A aplicação exige transmissão ativa e participação do espectador na live.

No envio de uma mensagem, o servidor consulta se o usuário possui algum
timeout ativo naquele canal. Para uma punição com tempo definido,
`criação + duração <= horário atual` indica expiração, incluindo o instante
exato da igualdade. O timeout permanente não expira pelo decurso de tempo.

O streamer ou qualquer moderador do canal pode remover uma punição ativa,
sem exigir live ativa. O registro é mantido no histórico: a duração deve ser
preenchida ou alterada para a punição terminar no instante da remoção.
Punições expiradas ou já removidas não podem ser removidas novamente.
Um timeout ativo impede que o usuário receba permissão de moderador naquele canal até
que a punição expire ou seja removida.

A coordenação concorrente usa advisory locks transacionais do PostgreSQL
por par usuário e canal, inclusive antes da primeira criação. A emissão do
aviso SSE recebido pelo HTMX ocorre somente após a confirmação no banco.
As operações e os critérios de aceitação estão na US05.

### Presença

A entidade relaciona quem acompanha o chat à transmissão. A regra de uso está
na [US05](us05/SPEC.md).

#### Propriedades

- Usuário.
- Transmissão.
- Última confirmação de presença.

Deve existir um único registro por par usuário e transmissão. A entrada na
sala cria ou atualiza o registro e as consultas periódicas do feed renovam a
confirmação, mesmo sem envio de mensagens.
A presença vale por 5 segundos após a última confirmação.
O registro existente, mas vencido, não comprova participação atual na live.

## Persistência técnica da implementação

- `Transmissao.slow_reiniciado_em` registra alteração/reativação do modo.
  Sem reinício, a duração considera `iniciada_em` e a primeira mensagem é
  liberada; após reinício, todos aguardam os 10 segundos definidos na US06.
- `ChaveConcorrencia` associa um recurso lógico único a uma chave inteira
  de 64 bits, usada no advisory lock transacional. Preserva todos os bits dos
  IDs de usuário/canal sem hashes. Os registros não devem ser apagados ou
  reutilizados enquanto seus recursos existirem.
- `Aviso` relaciona destinatário, texto, criação e recebimento opcional.
  É gravado na mesma transação que a ação. SSE lê somente registros confirmados
  e sem recibo; o navegador confirma o recebimento por POST autenticado com
  CSRF. Isso permite entrega entre workers e reconexão mesmo quando os commits
  não seguem a ordem dos IDs. Não é histórico do vínculo de moderação.

A duração persistida de timeout é um `DurationField`, com precisão subminuto
para remoção; a duração do slow usa o inteiro de 64 bits já existente.
Os limites técnicos dos tipos são validados sem acrescentar tetos de negócio.
O protocolo de locks e os consumidores estão no
[plano de implementação](../plans/us05-us06-us09/PLANO.md).
