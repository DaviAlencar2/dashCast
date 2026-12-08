# Plano de implementação — US05, US06 e US09

## Objetivo e base

Implementar gerenciamento de moderadores, timeout e modo lento usando as
regras consolidadas nas [US05](../../specs/us05/SPEC.md),
[US06](../../specs/us06/SPEC.md) e [US09](../../specs/us09/SPEC.md), com TDD.
Este plano orienta a implementação futura; sua criação não comprova entrega
das funcionalidades.

A base já oferece contas, canais, transmissões, assinaturas e mensagens.
O feed usa consultas HTTP periódicas. O Compose já disponibiliza PostgreSQL,
Gunicorn e arquivos estáticos. Ainda não existem os modelos de presença,
seguimento, moderação ou timeout, nem SSE e as recusas de envio destas USs.

## Regras que orientam o trabalho

- Seguimento é diferente de assinatura. A US09 seleciona candidatos entre
  seguidores; a US02 continua exigindo assinatura ativa para o chat restrito.
- O dono tem os poderes de moderação e gerencia moderadores. Os moderadores
  têm poderes iguais entre si, restritos ao canal do vínculo.
- Timeout pertence ao usuário e canal, pode ser permanente pela ausência de
  duração e mantém histórico. Aplicar exige live ativa e presença válida;
  remover não exige live ativa. A igualdade do instante final já é expiração.
- Presença relaciona usuário, transmissão e última confirmação, com registro
  único por par e validade de 5 segundos, renovada pelo feed.
- A duração do modo lento usa o campo existente em minutos. O intervalo de
  envio é outro conceito: fixo de 10 segundos por usuário, inclusive para
  streamer e moderadores. Alterar ou reativar reinicia os dois prazos e exige
  nova espera de 10 segundos para todos.
- Avisos de timeout e concessão/revogação de moderação usam SSE com HTMX,
  após confirmação no banco. Advisory locks do PostgreSQL coordenam as disputas.

## Responsabilidades e contratos

A [divisão existente](../../historias-de-usuario.md) continua sendo a referência:
Arthur mantém modelos, autorização, timeout e configuração da transmissão;
Davi mantém o envio, o feed e a interface do chat. Alterações em
`apps/chat/services.py`, `views.py`, `static/js/chat.js` e nos templates do chat
devem ser coordenadas entre os dois.

Antes de integrar, publicar consultas com estes contratos de comportamento;
os nomes abaixo são propostas técnicas para a implementação:

| Consulta ou operação | Entrada e resultado esperado | Consumidor |
| --- | --- | --- |
| `pode_moderar` | Usuário e canal; reconhece dono ou vínculo atual de moderação. | US05, US06 e ações de moderação do Davi. |
| `timeout_ativo` | Usuário, canal e instante; considera permanência, duração ajustada e expiração. | Concessão de moderação e envio. |
| `confirmar_presenca` | Usuário, transmissão e instante; cria ou renova o registro único. | Entrada na sala e consultas do feed. |
| Consulta de modo lento | Transmissão e instante; informa vigência, reinício da contagem e intervalo fixo de 10 segundos. | Interface e validação do envio. |
| Coordenação transacional | Locks compartilhados pelas operações relacionadas, dentro da transação. | Timeout, moderação, configuração e envio. |

As consultas temporais devem aceitar um instante de referência para permitir
testes determinísticos. Não duplicar as regras em JavaScript, formulário e serviço.

## Sequência de implementação com TDD

Em cada etapa: escrever o teste Django, executar e confirmar a falha pelo
motivo esperado, implementar o mínimo e refatorar com os testes relacionados
verdes. Separar os testes de serviços e modelos dos testes de integração HTTP.

As bases e a autorização vêm primeiro. Depois delas, a US05 e a US06 podem
avançar sem esperar a conclusão da interface uma da outra. Os pontos de
liberação abaixo permitem que Davi integre as consultas enquanto Arthur
continua nas próximas etapas; a validação final combina as duas partes.

### 1. Bases de domínio e concorrência

No app `apps.transmissoes`, preparar seguimento, vínculo de moderação com data
da concessão e timeout com criação e duração opcional. Acrescentar presença
e os marcos temporais de configuração do modo lento. Gerar e revisar migrations.
Manter assinatura e mensagem nos apps em que já estão.

Preservar unicidade dos vínculos de seguimento/moderação e da presença por
seus pares. No timeout, manter os registros históricos e coordenar a criação
para impedir punições ativas simultâneas; não criar uma unicidade global de
usuário/canal que impeça novos registros após a expiração.

Converter a entrada inteira de minutos em uma duração persistida com precisão
suficiente para a remoção exata: a operação de remoção usa o intervalo entre
o instante de criação e o instante da remoção. Não arredondar esse intervalo
para minutos nem apagar o registro.

Implementar a consulta de timeout ativo e o helper de advisory lock por
usuário/canal antes da interface. O mapeamento de chaves deve ser estável,
compatível com IDs de 64 bits e compartilhado por todos os consumidores.
Não truncar IDs para adaptá-los a uma chave menor. Distinguir as chaves de
política da transmissão das chaves de usuário/canal e definir ordem única
de aquisição dos locks necessários, evitando inversão entre envio e moderação.

Testar vínculos únicos, isolamento por canal, timeout permanente, expiração
antes/no/depois do limite e remoção com precisão inferior a um minuto.
As disputas reais devem usar PostgreSQL, `TransactionTestCase` e conexões
independentes. Não apresentar testes SQLite como validação dos advisory locks.
Ao introduzir essas operações, preparar PostgreSQL também para a suíte no CI
e para os comandos usados pelos hooks, atualizando workflow e README conforme
as convenções existentes. Não esconder testes específicos do domínio com skips
para manter uma execução SQLite verde.

### 2. US09 — Gerenciamento de moderadores

Implementar concessão e revogação no serviço, usando a consulta de timeout
da etapa anterior. Isso permite concluir a regra da US09 sem esperar pela
interface completa de aplicação de timeout e evita dependência circular.

No painel do dono, apresentar busca/listagem de seguidores e lista de
moderadores com ações por vínculo. Disponibilizar os vínculos de seguimento
nos dados de teste e demonstração; seguir não deve ser tratado como assinar.
As ações de concessão/revogação usam POST com CSRF e autorização no servidor.

Testar concessão a seguidor sem assinatura, múltiplos canais, data da
concessão, consulta dos poderes do dono e ausência de níveis entre moderadores.
Testar recusa para não dono, próprio dono, não seguidor, concessão repetida,
revogação sem vínculo e alvo com timeout ativo. Validar revogação sem histórico
e funcionamento sem live ativa. Testar permissões revogadas em novas operações
de moderação, inclusive quando a tela já estava aberta.

**Liberação ao Davi:** publicar modelos, migration e consulta de autorização
para as US04 e US07. A notificação será integrada na etapa 5; não declarar
todos os critérios da US09 concluídos antes dela.

### 3. Presença e participantes da live

Integrar com Davi a confirmação ao abrir a sala e a renovação nas consultas
autenticadas do feed. O usuário vem da sessão, e a transmissão vem da rota.
Manter uma presença por par, inclusive com múltiplas abas. Consultar o horário
de confirmação para distinguir registro histórico de participante atual.

Preparar a listagem com busca e as ações sobre os participantes. Testar
criação, renovação, ausência de duplicação, usuário somente leitor, presença
vencida e isolamento de salas. Não exigir seguimento nem assinatura para
comprovar presença no chat normal.

### 4. US05 — Aplicar e remover timeout

Implementar operações de aplicação e remoção com as validações dentro da
transação, depois de adquirir os locks. Reconsultar autorização, estado da
live, presença e punição existente no estado coordenado pelo banco.

Disponibilizar aplicação pela listagem de participantes e ao clicar no usuário
no chat, com formulário pequeno de duração opcional em minutos inteiros.
Disponibilizar remoção de punições ativas pelo streamer ou por qualquer
moderador do canal, incluindo quando não houver live ativa.

Testar aplicação pelo dono e moderador, duração definida e permanente,
reaplicação recusada, ausência de live/presença e alvos protegidos: dono,
outro moderador e o próprio operador. Testar remoção por outro moderador,
persistência do histórico e recusa de nova remoção de punição expirada/removida.

Testar concorrentemente duas aplicações iniciais, duas remoções e concessão
de moderação contra aplicação de timeout. Verificar uma única operação
permitida quando as regras assim exigirem e ausência de bloqueio pelo mesmo
advisory lock entre pares de canais diferentes.

**Liberação ao Davi:** publicar a consulta de timeout ativo e o protocolo de
lock por usuário/canal. Integrar a recusa dentro de `enviar_mensagem`, sem
gravar mensagens recusadas e preservando o bloqueio de transmissão encerrada.
Testar envio contra aplicação/remoção e o efeito da punição em nova live do canal.

### 5. Notificações SSE com HTMX

Preparar conexão SSE autenticada e fragmentos HTML para os avisos de timeout,
concessão e revogação. Carregar HTMX e sua extensão SSE nos templates necessários.
A emissão deve acontecer depois do commit, nunca antes de conhecer o resultado
da transação. O evento deve chegar ao destinatário correto, mesmo quando a
ação e a conexão SSE forem atendidas por workers diferentes do Gunicorn.

Testar a operação confirmada, rollback, destinatário, autorização do endpoint
e apresentação do aviso no navegador. Verificar reconexão e repetição para
evitar toasts duplicados. Preservar as verificações do servidor mesmo quando
a interface desabilitar uma ação.

Concluir conjuntamente a integração das ações sobre usuários no chat. O feed
de mensagens pode continuar com o polling atual; SSE atende às notificações
previstas nestas specs.

### 6. US06 — Configuração e vigência do modo lento

Implementar a configuração no painel da live ativa, pelo dono ou moderador,
reutilizando `tempo_slow_minutos` como duração até desligar. Acrescentar os
marcos de ativação/reconfiguração necessários para determinar vigência e
reinício da espera. Não usar esse campo como intervalo entre mensagens.

Expor o estado efetivo e um status visual simples. Com Davi, ligar o intervalo
fixo de 10 segundos à última mensagem permitida de cada usuário e ao marco
de reinício da configuração. A mudança de política precisa disputar um lock
de transmissão também respeitado pelo envio; somente bloquear o par do
operador não coordena mudanças que afetam todos os participantes.

Testar duração inteira opcional, duração finita que termina, modo sem fim
programado e configuração recusada após encerramento. Testar primeira
mensagem, próxima antes/no/depois dos 10 segundos, tentativa recusada que
não reinicia contagem e usuários com contagens independentes. Incluir dono
e moderadores nos mesmos limites.

Testar alteração e reativação: todos esperam 10 segundos a partir da mudança,
e o prazo de desligamento também recomeça. Testar desativação e expiração,
que retiram a restrição. Testar envios concorrentes do mesmo usuário e envio
concorrente com mudança de configuração, no PostgreSQL.

### 7. Integração e entrega

Conferir com contas de dono, moderador e espectador, combinando os vínculos
de seguimento e assinatura:
conceder/revogar moderação; aplicar timeout pelo chat e pela listagem; receber
os avisos; remover punição; aguardar expiração; ativar, alterar e desativar
slow mode. Demonstrar as recusas pela interface e por POST direto.

Combinar as restrições da US01 e da US02: assinatura não ignora timeout ou
slow mode; ausência de seguimento não bloqueia o chat normal. Conferir que
uma transmissão nova tem outro feed, mas respeita o timeout ainda ativo do canal.

Atualizar README, dados de demonstração e os critérios existentes do checklist
somente após implementar e validar cada comportamento. Não marcar uma US
completa apenas pela entrega de modelos, plano ou consultas intermediárias.

## Verificações da implementação futura

Executar os testes específicos em cada ciclo. Ao concluir o conjunto, rodar
verificações Django, migrations, suíte normal e com `--shuffle`, cobertura
mínima de 95% e hooks sobre todos os arquivos, conforme o README.

No PostgreSQL do Compose, executar também a suíte e os testes de concorrência:

```bash
docker compose up --build -d --wait
docker compose exec web python manage.py check
docker compose exec web python manage.py makemigrations --check
docker compose exec web python manage.py test --noinput
docker compose exec web python manage.py test --noinput --shuffle
docker compose exec -e COVERAGE_FILE=/tmp/dashcast.coverage web python -m coverage run manage.py test
docker compose exec -e COVERAGE_FILE=/tmp/dashcast.coverage web python -m coverage report
```

Revisar migrações e alterações automáticas dos hooks, confirmar execução real
dos testes e conferir os fluxos com dois navegadores/sessões. A revisão e os
commits seguem as regras de `AGENTS.md` e os resultados reais de `PROMPTS.md`.

## Decisões da implementação — 08/12/2026

- Uma tabela técnica de chaves únicas associa cada recurso lógico ao seu ID
  de 64 bits. Esse ID é usado em `pg_advisory_xact_lock`, evitando truncar ou
  calcular hashes dos IDs de usuário e canal. Os recursos de transmissão e
  de usuário/canal possuem nomes distintos. A ordem é transmissão primeiro,
  depois os pares de usuários ordenados, incluindo o operador quando sua
  permissão pode mudar.
- Avisos destinados ao usuário são persistidos na mesma transação da ação.
  O endpoint SSE lê apenas avisos confirmados no PostgreSQL, permitindo que
  workers distintos entreguem o evento. A entrega usa recibos por aviso e
  deduplicação no navegador, em vez de descartar IDs menores que o último
  recebido: duas transações podem confirmar em ordem diferente da reserva
  de seus IDs. O cursor SSE é validado, mas não filtra os avisos pendentes.
  Esses avisos não são histórico do vínculo de moderação, que é excluído ao revogar.
- A duração de timeout usa um intervalo com precisão subminuto; o formulário
  continua aceitando apenas minutos inteiros. Remover ajusta o intervalo
  para `instante de remoção - instante de criação`.
- Os testes de comportamento e concorrência usam PostgreSQL. Um script local
  prepara um banco isolado para os hooks quando não houver conexão fornecida;
  o CI fornece seu próprio serviço PostgreSQL.

### Contratos entregues para integração

| Local | Contrato |
| --- | --- |
| `apps.transmissoes.moderacao.pode_moderar(usuario, canal)` | Consulta dono ou vínculo atual. Não mantém cache de permissão. |
| `apps.transmissoes.moderacao.timeout_ativo(usuario, canal, agora=None)` | Consulta punição ativa, com igualdade do fim já expirada. |
| `apps.transmissoes.moderacao.confirmar_presenca(usuario, transmissao, agora=None)` | Cria/renova presença sem regredir o horário; ignora live encerrada. |
| `Transmissao.slow_ativo(agora=None)` | Calcula vigência usando início/reinício e duração opcional. |
| `apps.transmissoes.slow.configurar_slow(...)` | Valida permissão, live ativa e dados; reinicia os prazos. |
| `apps.transmissoes.locks.bloquear_transmissao(id)` e `bloquear_usuarios(canal_id, usuarios)` | Exigem `transaction.atomic()` e PostgreSQL. Adquirir transmissão antes dos pares, que são ordenados pelo helper. |
| `apps.chat.services.enviar_mensagem(...)` | Integra timeout, slow e assinatura sob os mesmos locks; recusa sem gravar. |

O envio, a configuração de slow e a aplicação de timeout também bloqueiam
somente a linha da transmissão com `SELECT FOR UPDATE`. Em consultas com
`select_related`, usar `of=("self",)` evita bloquear o canal relacionado e
criar uma disputa desnecessária com as foreign keys de moderação.
Concessão/revogação e remoção usam os pares do operador e alvo. Toda operação
de moderação reavalia a autorização após obter esses locks.

O transporte SSE mantém cada conexão por cerca de 20 segundos, com consultas
de um segundo e reconexão do EventSource/HTMX. Cada conexão ocupa uma thread
do Gunicorn; a configuração de dois workers com 16 threads atende à demonstração,
mas não representa uma validação de capacidade para muitos espectadores.
Os resultados e limites de validação estão em [VALIDACAO.md](VALIDACAO.md).
