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
- Lista de moderadores (um usuário pode moderar várias transmissões)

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
  - Tipo inteiro (`int`), sem aceitar valores fracionários.
  - Quando preenchido, mínimo de 1 minuto e sem limite máximo de negócio.
  - Pode estar vazio e deixar o slow "infinitamente".
- Tipo
  - Normal
  - Apenas para assinantes
- Canal (apenas um por transmissão)
- Iniciada em
- Encerrada em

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
A precisão de duração na remoção, o mapeamento da chave do lock e os demais
detalhes ainda abertos estão na US05.

### Presença

A entidade relaciona quem acompanha o chat à transmissão. A regra de uso está
na [US05](us05/SPEC.md); o app de persistência permanece em aberto.

#### Propriedades

- Usuário.
- Transmissão.
- Última confirmação de presença.

Deve existir um único registro por par usuário e transmissão. A entrada na
sala cria ou atualiza o registro e as consultas periódicas do feed renovam a
confirmação, mesmo sem envio de mensagens.
A presença vale por uma janela após a última confirmação, com referência de
5 segundos apresentada como exemplo e ainda pendente de confirmação definitiva.
O registro existente, mas vencido, não comprova participação atual na live.
