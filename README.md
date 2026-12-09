# DashCast

O DashCast organiza canais e sessões de transmissão, com foco em chat e
moderação. O sistema oferece cadastro, login, criação de canal, ciclo de
transmissões, seguimento de canais, moderadores, timeout e modo lento.
O chat também permite restringir o envio a assinantes ativos.
O projeto usa Python e Django, com ambiente e dependências gerenciados por
[uv](https://docs.astral.sh/uv/).

## Integrantes e proposta

| Integrante | GitHub |
| --- | --- |
| Davi Leite Alencar Bezerra | [DaviAlencar2](https://github.com/DaviAlencar2) |
| Arthur Felipe Araujo da Silva | [araujofs](https://github.com/araujofs) |

A [proposta do DashCast no Google Drive](https://drive.google.com/file/d/1JvApZ6UtethuOhtzsqqVX2DUggUy4bk7/view)
é a referência da proposta submetida. O grupo a considera aprovada, conforme
declaração do integrante em 09/12/2026 de que não houve recusa do professor.
A [cópia versionada](docs/dashcast-especificacao.md) contém os papéis e as dez
histórias.

## Histórias implementadas

As dez histórias possuem implementação e testes; nenhuma ficou de fora do
escopo versionado. Os fluxos estão descritos nas seções abaixo e os critérios
detalhados ficam nas [specs](docs/specs/) e no [checklist](docs/CHECKLIST.md).

| História | Papel | Comportamento entregue |
| --- | --- | --- |
| US1 | Espectador | Envio e atualização do chat, com recusas por slow mode e timeout. |
| US2 | Espectador | Envio restrito a quem possui assinatura ativa do canal. |
| US3 | Espectador | Super Chat com destaque, fila e limites por pessoa na transmissão. |
| US4 | Espectador | Reporte de mensagem e consulta pela moderação. |
| US5 | Moderador | Aplicação e remoção de timeout, com proteção do dono e dos moderadores. |
| US6 | Moderador | Configuração do modo lento, com intervalo de 10 segundos. |
| US7 | Moderador | Exclusão de mensagem do feed e do carrossel, preservando o registro. |
| US8 | Streamer | Abertura de transmissão, com recusa de outra sessão ativa no canal. |
| US9 | Streamer | Concessão e revogação de moderação por canal. |
| US10 | Streamer | Encerramento da transmissão e preservação do histórico em leitura. |

## Execução com Docker Compose

Pré-requisitos: Docker Engine com o plugin Compose, ou Docker Desktop.
Na raiz do repositório, execute:

```bash
docker compose up --build
```

Acesse <http://localhost:8000/>. O Compose inicia o PostgreSQL 18, aguarda a
verificação de saúde do banco, aplica as migrations e inicia o Gunicorn com
dois workers e 16 threads por worker. O servidor usa Python 3.14 e
instala as dependências do `uv.lock`. O WhiteNoise serve CSS, JavaScript e
arquivos do admin coletados na construção da imagem. O debug fica desativado.

Não é necessário criar `.env`. O Compose já fornece valores fictícios para
demonstração local; [.env.example](.env.example) documenta as variáveis que
podem ser substituídas. A porta HTTP padrão é 8000 (`WEB_PORT`); o PostgreSQL
fica na rede interna do Compose, em `db:5432`, sem publicar porta no host.
`DJANGO_ALLOWED_HOSTS` define os hosts HTTP permitidos. Os valores de exemplo
não são configuração para deploy público.

Os dados PostgreSQL ficam em um volume persistente. `docker compose down`
encerra os serviços preservando esse volume. Para executar comandos no
servidor já iniciado:

```bash
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py test --noinput
docker compose exec -e COVERAGE_FILE=/tmp/dashcast.coverage web python -m coverage run manage.py test
docker compose exec -e COVERAGE_FILE=/tmp/dashcast.coverage web python -m coverage report
```

A criação de contas e canais segue os fluxos abaixo. A carga de demonstração
é opcional e usa o comando da próxima seção. O banco SQLite local não é
importado automaticamente para o PostgreSQL. As decisões de execução estão em
[INFRAESTRUTURA.md](docs/specs/INFRAESTRUTURA.md).

## Contas de demonstração

Com os serviços iniciados, prepare os dados em uma linha:

```bash
docker compose exec web python manage.py preparar_demo
```

| Usuário | Cenário inicial |
| --- | --- |
| `demo_streamer` | Dono do canal e da live de demonstração. |
| `demo_moderador` | Seguidor com permissão de moderação nesse canal. |
| `demo_espectador` | Seguidor sem assinatura. |
| `demo_assinante` | Seguidor com assinatura ativa. |
| `demo_espectador_01` a `demo_espectador_60` | Mais 60 espectadores, seguidores dos seis canais; parte deles possui assinatura ativa. |
| `demo_streamer_02` a `demo_streamer_06` | Donos de mais cinco canais com lives. |
| `demo_moderador_02` a `demo_moderador_06` | Moderadores desses canais. |

A senha inicial de todas essas contas fictícias é `Dashcast123!`. O comando
pode ser repetido: preserva senhas existentes, não duplica vínculos e não
encerra uma live já aberta. Não altera a configuração de uma live existente.
Em um banco novo são 74 contas, seis canais com lives, seguidores,
assinaturas e mensagens de exemplo. Além do canal original, há Arena de jogos,
Código ao vivo, Palco musical, Ciência em conversa e Cozinha da comunidade.
As duas últimas lives começam restritas a assinantes; as demais são normais.
`demo_assinante` tem assinatura ativa nos seis canais, e `demo_espectador` não.

Para preencher a lista de espectadores durante testes manuais, execute em
outro terminal:

```bash
docker compose exec web python manage.py simular_espectadores
```

O simulador renova a presença das 62 contas fictícias de espectadores a cada
dois segundos nas lives de demonstração ativas. Não altera a presença de
outras contas. Use Ctrl+C para parar; as presenças expiram em 5 segundos.
Para uma execução limitada, acrescente `--ciclos 3`. A carga inicial não cria
presença permanente. Também é possível entrar em outra sessão de navegador
para testar a presença real pelo feed. Esses comandos são para demonstração local.

## Roteiro rápido para a apresentação

### Histórias escolhidas para demonstração

As cinco histórias escolhidas são **US1, US4, US5, US7 e US9**, nessa ordem.
A **US8** fica como história extra. A divisão das falas e a preparação da
apresentação são conduzidas diretamente pelos integrantes, fora desta sessão,
e consideradas resolvidas conforme orientação do integrante em 09/12/2026.

| Ordem | História | Cenário e conta utilizada |
| --- | --- | --- |
| 1 | US1 — Enviar mensagem no chat | `demo_espectador` envia; outra sessão acompanha a atualização do feed. |
| 2 | US4 — Reportar mensagem ofensiva | `demo_espectador` reporta uma mensagem; `demo_moderador` consulta o reporte. |
| 3 | US5 — Aplicar timeout | `demo_moderador` aplica timeout em `demo_espectador`, presente na sala; o envio pela conta punida é recusado. |
| 4 | US7 — Excluir mensagem inadequada | `demo_moderador` exclui a mensagem reportada; a outra sessão confirma a remoção do feed e o reporte mantém o registro. |
| 5 | US9 — Gerenciar moderadores | `demo_streamer` concede e revoga moderação de `demo_espectador_01`, seguidor sem timeout ativo. |
| Extra | US8 — Iniciar transmissão | `demo_streamer` abre uma live em seu canal sem sessão ativa e demonstra a recusa de abertura duplicada. |

Para preparar a US8, encerre a live existente do canal de demonstração antes
de mostrar uma abertura permitida: a carga inicial já cria uma sessão ativa.
O timeout da US5 deve atingir uma conta diferente da candidata à moderação
na US9, conforme os cenários acima.

### Preparação do ambiente

1. Suba o app e prepare as contas, canais e mensagens:

   ```bash
   docker compose up --build -d
   docker compose exec web python manage.py preparar_demo
   ```

2. Em outro terminal, inicie os espectadores fictícios e **deixe o comando rodando**:

   ```bash
   docker compose exec web python manage.py simular_espectadores
   ```

3. Entre como `demo_streamer` (senha inicial `Dashcast123!`), abra **Meu canal →
   Abrir chat** e use **Gerenciar live**. Busque `demo`, um número como `42`
   ou o nome do espectador. O botão com ícone de ampulheta, separado do nome,
   abre o formulário de timeout. Para demonstrar outro papel, use
   `demo_moderador` ou `demo_espectador_42` em uma janela privada.

4. Demonstre o timeout e sua remoção; depois ative o modo lento e confira a
   espera de 10 segundos para enviar. Seguidores e permissões de moderação
   são demonstrados em **Gerenciar canal**.

Os espectadores só aparecem na busca enquanto estiverem presentes na live.
**Cadastro e mensagens antigas não confirmam presença.** O simulador mantém
as contas fictícias nas seis lives de demonstração; para outros canais,
abra a sala com outra conta. Ao finalizar, use Ctrl+C no terminal do simulador:
as presenças expiram em 5 segundos e saem na próxima atualização da lista.

Se estiver executando o Django com uv e o banco de apoio, use no segundo terminal:

```bash
sh scripts/com_postgres.sh uv run manage.py simular_espectadores
```

### Ordem da apresentação e ensaio

A apresentação de 09/12/2026, às 14h40, dura 20 minutos, incluindo perguntas.
Ambos os integrantes devem falar e conseguir explicar as regras, os testes e
o código do colega. A preparação é tratada pelo grupo fora desta sessão; a
sequência de referência é:

1. Demonstrar as cinco histórias escolhidas de ponta a ponta.
2. Mostrar uma recusa ao vivo e a mensagem apresentada ao usuário.
3. Comparar os acessos de espectador, moderador e streamer.
4. Executar os testes e apresentar o relatório de cobertura.
5. Abrir o pipeline verde no GitHub.
6. Mostrar o histórico de commits e os selos Verified.

Deixar a US8, escolhida como história extra, e os cenários das quatro histórias
com recusa preparados para perguntas. A validação do Compose é feita à parte.

## Desenvolvimento com uv e PostgreSQL

Pré-requisitos: Git, Python 3.14 e uv instalado. Execute os comandos abaixo na
raiz do repositório.

Instale as dependências nas versões registradas em `uv.lock`:

```bash
uv sync --locked
```

O envio e a moderação exigem PostgreSQL por usarem advisory locks. Para manter
apenas o banco em Docker e executar o Django localmente:

```bash
sh scripts/com_postgres.sh uv run manage.py migrate
sh scripts/com_postgres.sh uv run manage.py preparar_demo
sh scripts/com_postgres.sh uv run manage.py runserver
```

Acesse <http://127.0.0.1:8000/>. O script inicia somente o banco do projeto
isolado `dashcast-testes`, publica a porta 5434 apenas em loopback e aguarda
sua saúde antes de executar o comando. `TEST_POSTGRES_PORT` altera essa porta.
O volume desse projeto é separado do ambiente completo do Compose.
Para encerrá-lo preservando os dados, use
`docker compose -p dashcast-testes -f docker-compose.yml -f docker-compose.test.yml down`.

Para desenvolver sem Docker, forneça um PostgreSQL existente com
`POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER` e
`POSTGRES_PASSWORD` no ambiente e execute os comandos via uv. O script também
reutiliza essa conexão quando `POSTGRES_HOST` está definido. Os testes exigem
um usuário PostgreSQL autorizado a criar o banco de teste.
Sem `POSTGRES_HOST`, os settings ainda permitem SQLite para comandos antigos,
mas envio e moderação recusam essa configuração; a suíte completa usa PostgreSQL.
`DJANGO_SECRET_KEY`, `DJANGO_DEBUG` (`true` ou `false`) e
`DJANGO_ALLOWED_HOSTS` também podem ser configurados pelo ambiente.
As migrations incluem o usuário próprio do projeto; aplique-as em
um banco novo. Caso sua cópia já tenha migrations de autenticação aplicadas ao
usuário padrão do Django, avalie a migração dos dados antes de alterar esse
banco; não o apague automaticamente.

## Cadastro, canal e transmissão — US08 e US10

1. Crie a conta com nome completo, nome de usuário e senha em `/contas/cadastro/`.
2. Entre em `/contas/login/`. Sem canal, você segue para a homepage em `/`;
   quem já possui canal segue para o próprio painel.
3. Criar canal é opcional. Quando quiser transmitir, use **Criar canal** na
   homepage ou na navegação, em `/canal/criar/`. **Agora não** retorna ao início.
4. Em `/canal/`, escolha **Iniciar transmissão**, preencha nome, modo e tipo e
   confirme. O tempo de slow mode é opcional, em minutos inteiros a partir de 1.
   A live também aceita limites de Super Chat por pessoa. Por padrão, uma
   pessoa sem assinatura pode mandar um, e uma com assinatura ativa do canal
   pode mandar dois. Use zero para desativar o Super Chat para aquele grupo.
5. Use **Encerrar transmissão** para finalizar a sessão. Uma nova transmissão
   cria outra sessão, mantendo o registro da anterior.

Só o dono pode iniciar ou encerrar as transmissões do canal. O banco protege a
regra de uma sessão ativa por canal, e tentativas duplicadas apresentam recusa.
Com uma sessão ativa, acessar a rota de nova transmissão redireciona ao painel
do canal com um aviso, sem exibir o formulário, inclusive em tentativas via POST.
Encerrar novamente informa a situação e recusa a operação, preservando o
primeiro horário. O logout é feito pelo botão **Sair**, via POST.

A homepage e a página `/sobre/` são públicas. O rodapé compartilhado exibe
copyright com o ano atual e o link **Sobre o DashCast**.
Tentar criar outro canal redireciona ao painel com o aviso “Você já possui um
canal.”, preservando o canal existente.

O tempo do slow não possui teto de negócio; a persistência usa inteiro de
64 bits, com o limite técnico correspondente. Frações não são arredondadas ou
truncadas: são recusadas. Esse tempo é a duração até desligar o modo lento.
O intervalo entre mensagens é fixo de 10 segundos.

## Chat — US01, US02 e US03

1. Entre em outra conta e use **Ao vivo** na navegação para abrir uma transmissão.
   O dono também pode usar **Abrir chat** no painel do canal.
2. Envie uma mensagem e abra a mesma transmissão com outra conta. O feed busca
   mensagens novas a cada dois segundos.
3. Se a sessão for de assinantes, crie uma **Assinatura** no admin do Django para
   o usuário e o canal, no estado **Ativa**. Para acessar o admin pela primeira
   vez, crie uma conta com `sh scripts/com_postgres.sh uv run manage.py createsuperuser`. A assinatura é
   administrada no projeto nesta etapa. Assinaturas de outros canais, canceladas
   ou aguardando pagamento não autorizam o envio.
4. Use **Enviar Super Chat** para publicar uma mensagem com fundo diferenciado.
   O carrossel admite até três Super Chats por vez. Quando ele está cheio, a
   mensagem já fica no feed e aguarda uma vaga por ordem de envio. Cada
   destaque fica no topo por 30 segundos a partir da entrada no carrossel.
5. Após encerrar, o dono pode abrir **Ver conversa** em **Transmissões
   anteriores**. Quem já estiver na sala passa a ter acesso somente de leitura.

O chat pertence à transmissão. Uma nova transmissão começa com uma conversa
separada. As regras do envio estão em `apps/chat/services.py`. O envio adquire
o advisory lock da transmissão e do par usuário/canal, além de bloquear a linha
da transmissão. O encerramento disputa essa linha. As condições são verificadas
na mesma transação que grava a mensagem.

O HTMX 2.0.11 atualiza as mensagens, o carrossel e o painel de moderação na
mesma consulta. O relógio do servidor define a troca dos destaques e o envio
de Super Chat também passa pelas regras de timeout e modo lento.
Consulte a [spec da US03](docs/specs/us03/SPEC.md).

## Reportar mensagens — US04

1. Abra uma transmissão com uma conta autenticada e use **Reportar** na
   mensagem que deseja sinalizar. O chat confirma o registro.
2. Na mesma sala, entre como dono ou moderador do canal e abra **Mensagens
   reportadas**. A lista mostra o texto, o autor e quem reportou. Use **Ver no
   chat** para localizar a mensagem. Se a moderação já a excluiu, a lista exibe
   **Mensagem excluída** e preserva os dados do reporte.

O histórico também permite reportar e consultar mensagens. Cada pessoa pode
registrar um reporte por mensagem. Veja a [spec da US04](docs/specs/us04/SPEC.md).

A integração da US04 com o Super Chat passou em 122 testes em PostgreSQL, com
99% de cobertura e seed de embaralhamento `4692142763`. No Chromium, um
espectador reportou um Super Chat recebido por HTMX. O moderador encontrou o
reporte e voltou à mensagem pelo link **Ver no chat**.

A validação conjunta da US04 e da US07 com o ajuste do painel passou em 128
testes em PostgreSQL, com 99% de cobertura e seed `5961636777`. No Chromium,
os reportes da mensagem comum e do Super Chat excluídos exibiram **Mensagem
excluída**. O link do reporte da mensagem visível abriu a mensagem no chat.

## Excluir mensagens — US07

1. Entre como `demo_streamer` ou `demo_moderador` e abra o chat da live de
   demonstração. Mantenha a mesma sala aberta como espectador em outra sessão.
2. Use **Excluir** na mensagem comum ou no Super Chat que deseja remover.
   O sistema informa **Mensagem excluída** após concluir a operação.
3. Confira a remoção do feed na outra sessão, na próxima atualização de até
   dois segundos. Se o Super Chat estiver no carrossel, ele também sai do topo
   e a fila é reorganizada. A exclusão não devolve a cota de envio do autor.
4. Se houver um reporte da mensagem, abra **Mensagens reportadas**. O painel
   mantém os dados e identifica a mensagem como excluída.

A operação exige permissão atual de dono ou moderador naquele canal e live
ativa. Repetir a exclusão informa que a mensagem já foi excluída, preservando
o primeiro horário. O registro permanece no banco com `excluida_em`; o chat
deixa de exibi-lo. As regras estão em
[`excluir_mensagem`](apps/chat/services.py) e os testes em
[`test_exclusao.py`](apps/chat/tests/test_exclusao.py).
Veja a [spec da US07](docs/specs/us07/SPEC.md).

## Moderação — US05, US06 e US09

1. Em **Canais**, siga um canal. Seguir é diferente de assinar: não dá acesso
   ao envio restrito nem exige pagamento.
2. O dono abre **Gerenciar canal**, no próprio painel ou em **Canais**. Pode
   buscar seguidores por nome e conceder moderação, ou revogar vínculos existentes,
   inclusive sem live. Seguidores já moderadores aparecem identificados e
   não são candidatos a uma nova concessão. O dono já tem os poderes de moderação.
3. Na própria sala do **chat**, o dono e os moderadores encontram o painel
   **Gerenciar live**, com busca de espectadores, timeouts ativos e configuração
   do modo lento. A listagem é atualizada pelo feed e mostra espectadores com
   presença confirmada nos últimos 5 segundos. A busca e a rolagem da lista
   são preservadas. Abrir a sala e consultar o feed renovam a presença, mesmo
   sem enviar mensagens. Seguidores e moderadores ficam no gerenciamento do canal.
4. Aplique timeout pela lista ou pelo ícone ao lado do autor de uma mensagem. Informe
   minutos inteiros ou deixe vazio para permanente, sem valor padrão.
   A aplicação exige live ativa e presença atual, recusa dono/moderadores e
   não permite reaplicar uma punição ativa. O timeout vale para todo o canal,
   inclusive em outra live. Um alvo com timeout ativo não pode receber moderação.
5. Em **Timeouts ativos**, no chat, o dono ou qualquer moderador pode remover a punição,
   mesmo sem live. O registro continua no banco com a duração ajustada para
   terminar naquele instante. A expiração também libera o envio no instante
   exato do fim, sem tarefa agendada. O chat de uma sessão encerrada mantém
   a remoção disponível e pode ser acessado pelo painel do canal.
6. Em **Configurar modo lento**, escolha modo normal ou slow e, opcionalmente,
   minutos até desligar. Sem duração, permanece ativo. Cada usuário, inclusive
   dono e moderadores, espera 10 segundos entre mensagens; recusas não reiniciam
   o prazo. Alterar ou reativar exige que todos aguardem 10 segundos desde a
   alteração e reinicia a duração do modo.

Timeout e concessão/revogação de moderação geram avisos privados persistidos
na mesma transação. A conexão SSE autenticada consulta apenas dados confirmados;
HTMX apresenta os toasts. Recibos e deduplicação tratam reconexão e transações
de canais diferentes confirmadas fora da ordem dos IDs. O feed de mensagens
continua com polling a cada dois segundos e atualiza a disponibilidade do envio.
As permissões e recusas são verificadas novamente no servidor.

Os contratos e a ordem dos locks estão no
[plano das US05, US06 e US09](docs/plans/us05-us06-us09/PLANO.md).
As bibliotecas de navegador são servidas localmente, com versões, origens e
licenças em [static/vendor](static/vendor/README.md).

Os apps próprios ficam em `apps/contas/`, `apps/transmissoes/`, `apps/chat/` e
`apps/reportes/`;
`config/` permanece na raiz. Templates compartilhados ficam em `templates/` e o tema
escuro definido em [UI.md](docs/specs/UI.md) fica em `static/css/app.css`.
O [plano](docs/plans/us08-us10/PLANO.md) registra o recorte desta entrega.

## Recusas obrigatórias e localização das regras

As quatro histórias com recusa possuem cenários permitidos e recusados na
suíte. Os exemplos abaixo usam as contas da carga de demonstração.

| História | Como reproduzir a recusa | Regra no servidor | Testes |
| --- | --- | --- | --- |
| US1 — slow mode | Ative o modo lento como moderador e tente enviar antes dos 10 segundos de espera; após um envio permitido, tente outro imediatamente. O chat informa a espera. | `motivo_recusa` e `enviar_mensagem`, em [apps/chat/services.py](apps/chat/services.py); configuração em `configurar_slow`, em [apps/transmissoes/slow.py](apps/transmissoes/slow.py). | [test_slow.py](apps/transmissoes/tests/test_slow.py) e [test_integracao.py](apps/chat/tests/test_integracao.py). |
| US1 — timeout | Mantenha `demo_espectador` na sala, aplique timeout como moderador e tente enviar por essa conta. O chat informa a punição ativa. | `motivo_recusa` e `enviar_mensagem`, em [apps/chat/services.py](apps/chat/services.py); consulta em `timeout_ativo`, em [apps/transmissoes/moderacao.py](apps/transmissoes/moderacao.py). | [test_slow.py](apps/transmissoes/tests/test_slow.py). |
| US2 | Abra uma das lives restritas como `demo_espectador` e tente enviar. O chat informa que apenas assinantes ativos do canal podem enviar. Como `demo_assinante`, o envio é permitido, respeitando slow mode e timeout. | `motivo_recusa` e `enviar_mensagem`, em [apps/chat/services.py](apps/chat/services.py). | [test_unitarios.py](apps/chat/tests/test_unitarios.py) e [test_integracao.py](apps/chat/tests/test_integracao.py). |
| US5 | Como moderador, tente aplicar timeout ao dono ou a outro moderador, inclusive por POST direto à rota. A operação recusa alvos protegidos e informa o motivo. | `aplicar_timeout` e `pode_moderar`, em [apps/transmissoes/moderacao.py](apps/transmissoes/moderacao.py). | [test_moderacao.py](apps/transmissoes/tests/test_moderacao.py). |
| US8 | Como `demo_streamer`, com a live já ativa, acesse novamente a rota de abertura. O painel informa que já há uma transmissão ativa, sem criar outra. | `iniciar`, em [apps/transmissoes/views.py](apps/transmissoes/views.py), e `iniciar_transmissao`, em [apps/transmissoes/services.py](apps/transmissoes/services.py); constraint de `Transmissao`, em [models.py](apps/transmissoes/models.py). | [test_unitarios.py](apps/transmissoes/tests/test_unitarios.py) e [test_integracao.py](apps/transmissoes/tests/test_integracao.py). |

A interface não autoriza timeout contra os alvos protegidos; a recusa da US5
pode ser demonstrada também no teste
`ModeracaoTests.test_aplicar_exige_live_presenca_e_alvo_nao_protegido`.
Depois de aplicar uma punição ou configurar slow mode, remova o timeout e
volte ao modo normal antes de comparar os demais envios. Na US8, a live ativa
da carga já permite demonstrar a recusa; para mostrar uma abertura permitida,
encerre a sessão existente antes de iniciar outra.

## Testes e cobertura

Os testes usam o runner do Django e banco de teste independente do banco local:

```bash
sh scripts/com_postgres.sh uv run manage.py test --noinput
sh scripts/com_postgres.sh uv run manage.py test --noinput --shuffle
sh scripts/com_postgres.sh uv run manage.py test apps.chat.tests
sh scripts/com_postgres.sh uv run manage.py test apps.transmissoes.tests.test_moderacao
sh scripts/com_postgres.sh uv run manage.py test apps.transmissoes.tests.test_slow
sh scripts/com_postgres.sh uv run manage.py test apps.transmissoes.tests.test_concorrencia
sh scripts/com_postgres.sh uv run coverage run manage.py test
uv run coverage report
```

### Validação integrada mais recente

Na atualização da auditoria em 09/12/2026, os três testes novos passaram e a
suíte chegou a 131 testes, passando também com `--shuffle`, seed `1766264253`.
A cobertura permaneceu em 99% e `pre-commit run --all-files` passou. O hook
real auditou a exportação do lock sem encontrar vulnerabilidades conhecidas.

A análise do commit `dc89c69`, na `main`, em 08/12/2026 confirmou os resultados
abaixo. São evidências daquele commit; o pipeline do commit final e o estado
no momento da apresentação ainda precisam ser conferidos.

| Verificação | Resultado |
| --- | --- |
| Dependências | `uv sync --locked` passou. |
| Testes no PostgreSQL | 128 testes passaram, sem skips. |
| Ordem embaralhada | 128 testes passaram com seed `6629865421`. |
| Cobertura | 99%, com `fail_under = 95` e `show_missing = true`. |
| Esteira completa | `pre-commit run --all-files` passou, incluindo Ruff, pip-audit, Django, migrations e cobertura. |
| CI da `main` | [Execução concluída com sucesso](https://github.com/DaviAlencar2/dashCast/actions/runs/48199001611). |
| Clone limpo local | Compose isolado com banco e volume novos, sem `.env`; build, migrations e healthchecks passaram. Home, Sobre, CSS e JavaScript responderam HTTP 200 na porta temporária 18008. |
| Dados iniciais | Duas execuções de `preparar_demo` no banco novo mantiveram 74 contas, seis canais e seis lives, sem duplicação. |

O clone foi criado a partir do repositório local e executado nesta máquina;
essa verificação não comprova execução em outro computador nem ausência de
todas as imagens em cache. Repetir o roteiro na máquina da apresentação é
recomendado. Não houve nova conferência visual das dez histórias nessa análise.
Os registros abaixo preservam as validações anteriores de cada etapa.

### Histórico das validações

A validação inicial da US03 em 08/12/2026 executou 61 testes, com 98% de cobertura.
Além dos fluxos de conta e transmissão, a suíte verifica envio, feed
compartilhado, autenticação, CSRF, acesso de assinantes, limites por transmissão,
fila de Super Chats e leitura após o encerramento. Em duas sessões do Chromium foram
conferidas as trocas do carrossel, a preservação da ordem do feed, o envio
restrito e o encerramento com a sala aberta.

A validação de infraestrutura de 08/12/2026 executou 56 testes com SQLite
e PostgreSQL, em ordem normal e com `--shuffle`, com cobertura total de 98%.
Os quatro testes adicionais verificam configuração por ambiente e entrega de
arquivos estáticos sem debug. Também foram conferidos por HTTP a homepage,
a página Sobre, login, admin, CSS e JavaScript no Gunicorn.
A persistência foi conferida recriando os containers com o mesmo volume.

A implementação das US05, US06 e US09 ampliou a suíte para 96 testes em
PostgreSQL, com cobertura de 99% e execução embaralhada com seed `1405557606`.
As disputas usam conexões reais, sem simular os advisory locks. Os fluxos HTTP
e SSE passaram contra o Gunicorn com sessões separadas; a ferramenta de
navegador estava indisponível para conferir a apresentação visual dos toasts.
As evidências, os ciclos TDD e os comandos de reprodução estão em
[VALIDACAO.md](docs/plans/us05-us06-us09/VALIDACAO.md).

A separação dos painéis e a ampliação dos dados de demonstração passaram em
101 testes, com cobertura de 99% e seed de embaralhamento `5190498446`.
O simulador de presença é testado com ciclos limitados, sem manter processos
abertos durante a suíte.
Os ajustes do header, da busca do streamer e do botão de timeout separado
passaram em 103 testes, com cobertura de 99% e seed `9384351247`.

A integração da US03 com a moderação passou em 114 testes em PostgreSQL,
com 99% de cobertura e seed de embaralhamento `4363988677`. No Chromium,
foram conferidos carrossel, busca de espectadores, timeout e modo lento
na mesma sala. As migrations foram validadas a partir das duas bases.

## Visão geral da esteira

A validação acontece localmente, nos hooks do Git, e no GitHub Actions, em pushes
e pull requests. Ambos usam [.pre-commit-config.yaml](.pre-commit-config.yaml)
como definição das verificações.

| Momento | Execução | Escopo |
| --- | --- | --- |
| Antes do commit local | Hook `pre-commit` | Arquivos adicionados ao commit, conforme os filtros de cada hook; as checagens Django e cobertura executam sobre o projeto. |
| Ao validar a mensagem local | Hook `commit-msg` | Mensagem do commit no padrão Conventional Commits. |
| CI: verificações do projeto | `uv run pre-commit run --all-files` | Todos os arquivos aplicáveis aos hooks e as checagens do projeto. |
| CI: mensagens de commit | Chamada explícita ao estágio `commit-msg` | Cada commit do intervalo do push ou pull request. |

## Pre-commit local

### Instalação e ativação

Após clonar o repositório, cada pessoa deve instalar a ferramenta e ativar os
hooks na sua cópia local:

```bash
uv tool install pre-commit
pre-commit install --install-hooks --hook-type pre-commit --hook-type commit-msg
```

O primeiro comando instala o pre-commit como ferramenta do uv, separado das
dependências do projeto. O segundo instala os dois hooks no Git e prepara seus
ambientes. Os mesmos estágios estão definidos em `default_install_hook_types`
na configuração.

É necessário acesso à internet para baixar as ferramentas e os ambientes dos
hooks. Se o comando `pre-commit` não for encontrado após a instalação, execute
`uv tool update-shell` e abra um novo terminal. Os hooks locais também precisam
do uv disponível no `PATH`.

### Verificações configuradas

| Hook | Versão/configuração | O que verifica |
| --- | --- | --- |
| `ruff-check` | Ruff `v0.17.5`, com `--fix` | Analisa o código Python e aplica as correções automáticas disponíveis. |
| `ruff-format` | Ruff `v0.17.5` | Formata o código Python. |
| `pip-audit` | `v2.10.1`, via `sh scripts/auditar_dependencias.sh` | Exporta o `uv.lock` e audita as versões travadas com `-r`, hashes obrigatórios e sem nova resolução pelo pip. |
| `django-check` | `sh scripts/com_postgres.sh uv run manage.py check` | Executa as verificações de configuração do Django. |
| `django-migrations` | `sh scripts/com_postgres.sh uv run manage.py makemigrations --check` | Detecta alterações nos modelos que exigem novas migrations. |
| `coverage` | Testes e relatório via `scripts/com_postgres.sh` | Executa os testes Django e exige cobertura mínima de 95%. |
| `conventional-pre-commit` | `v4.5.0`, estágio `commit-msg` | Valida a mensagem conforme Conventional Commits. |

### Estratégia de auditoria das dependências

O hook usa [scripts/auditar_dependencias.sh](scripts/auditar_dependencias.sh)
para exportar o `uv.lock` para um arquivo temporário no formato
`requirements.txt`. A exportação usa `uv export --locked --format requirements.txt --no-emit-project`,
mantendo as versões exatas, as dependências indiretas e os hashes do lock.
`--locked` faz a checagem falhar se o lock estiver desatualizado, sem atualizá-lo
durante a auditoria. O pacote local DashCast não é incluído na lista de
dependências externas.

Escolhemos essa estratégia porque ela é mais fiel ao que está de fato
instalado após `uv sync --locked`: audita as versões travadas no projeto.
Ao usar `pip-audit .`, as faixas do `pyproject.toml`, como `django>=6.1.3`, são
resolvidas novamente e podem selecionar versões diferentes das usadas pela
aplicação. A exportação segue os grupos padrão do uv e os marcadores de
ambiente presentes no lock; pressupõe que a instalação foi sincronizada com
esse mesmo lock.

O `pip-audit` recebe o arquivo com `--require-hashes --disable-pip -r`, para
auditar os requisitos fixados sem fazer outra resolução de dependências.
O arquivo é removido ao terminar, inclusive em caso de falha. Não há
`requirements.txt` mantido manualmente nem mudança nas dependências do projeto.
O mesmo hook roda localmente e no CI. Para executar somente essa checagem:

```bash
pre-commit run pip-audit --all-files
```

### Checagens Django e cobertura

As verificações Django e de cobertura usam `language: system` e
`pass_filenames: false`: executam os comandos do projeto via uv sem receber uma
lista de arquivos. Como não há `always_run: true`, hooks podem ser ignorados
quando não houver arquivos aplicáveis.
Localmente precisam do Docker para o banco de apoio ou de uma conexão
PostgreSQL já configurada. No CI, usam o serviço PostgreSQL 18 do job.

A configuração de cobertura fica em [pyproject.toml](pyproject.toml), com
`source = ["."]`, `fail_under = 95` e `show_missing = true`. A medição exclui os
padrões de migrations, testes, `manage.py`, settings, WSGI, ASGI e `venv`
declarados em `omit`.

### Fluxo de trabalho

```bash
git add caminho/do/arquivo.py
git commit -m "feat: adiciona dashboard"
```

Com os hooks instalados, as verificações rodam durante o commit. Uma falha
interrompe a criação do commit. Quando Ruff alterar arquivos, revise as
correções, execute `git add` nos arquivos alterados e tente novamente.

As mensagens devem seguir Conventional Commits, por exemplo:

```text
feat: adiciona dashboard
fix: corrige configuração do banco
docs: documenta a esteira de CI
```

### Execução manual

Para verificar todos os arquivos ou executar um hook específico:

```bash
pre-commit run --all-files
pre-commit run django-check --all-files
pre-commit run coverage --all-files
```

O comando `--all-files` não executa o estágio `commit-msg`. Para verificar
manualmente a mensagem do último commit, usando Bash:

```bash
message_file=$(mktemp)
trap 'rm -f "$message_file"' EXIT
git log -1 --format=%B > "$message_file"
pre-commit run --hook-stage commit-msg --commit-msg-filename "$message_file"
```

## CI no GitHub Actions

O workflow [ci.yml](.github/workflows/ci.yml), chamado `CI`, é disparado por
`push` e `pull_request`. O job `checks` executa em `ubuntu-latest`.

O job prepara um serviço PostgreSQL 18 com healthcheck antes dos testes;
as credenciais fictícias e a porta são fornecidas por variáveis de ambiente.
As etapas da aplicação seguem esta ordem:

1. **Checkout:** usa `actions/checkout@v6` com `fetch-depth: 0`, obtendo o
   histórico completo necessário para selecionar os commits a validar.
2. **Python:** usa `actions/setup-python@v5` para configurar Python 3.14.
3. **uv:** instala o gerenciador com `python -m pip install uv`.
4. **Pre-commit:** instala a ferramenta com `uv tool install pre-commit`.
   Essa instalação é necessária porque ela não está nas dependências do projeto.
5. **Dependências:** executa `uv sync --locked`, respeitando `uv.lock` e
   falhando se o lock estiver desatualizado em relação ao projeto.
6. **Verificações:** executa `uv run pre-commit run --all-files`, incluindo
   Ruff, auditoria de dependências, checagens Django e testes com cobertura.
7. **Mensagens:** executa explicitamente o hook `commit-msg` para cada commit
   selecionado, conforme o procedimento abaixo.

As etapas seguem em sequência: uma falha interrompe as próximas etapas e deixa
o job com erro. Correções automáticas do Ruff devem ser aplicadas localmente e
enviadas em um novo commit. Os logs ficam na aba **Actions** do repositório,
na execução do workflow `CI`, dentro do job `checks`.

### Solução para executar o hook de mensagens no GitHub

O runner verifica commits que já existem; por isso, a validação usa uma chamada
explícita ao estágio `commit-msg`. Rodar apenas `pre-commit run --all-files`
não valida as mensagens.

A etapa `Validar mensagens de commit` define as referências conforme o evento:

| Evento | Base (`BASE_SHA`) | Head (`HEAD_SHA`) |
| --- | --- | --- |
| Pull request | `github.event.pull_request.base.sha` | `github.event.pull_request.head.sha` |
| Push | `github.event.before` | `github.event.after` |

O script usa `git rev-list --reverse "$BASE_SHA..$HEAD_SHA"` para percorrer os
commits do mais antigo ao mais recente. Em pushes de criação de branch, o SHA
anterior contém apenas zeros. Nesse caso, compara o head com
`refs/remotes/origin/<branch padrão>`, se essa referência existir e for outra
branch. Caso contrário, percorre todo o histórico alcançável pelo head.
Tags e exclusões de branches não executam a etapa de mensagens.

Para cada SHA, o script salva a mensagem completa em um arquivo temporário e
chama o hook usando esse arquivo:

```bash
git show -s --format=%B "$sha" > "$message_file"
uv run pre-commit run \
  --hook-stage commit-msg \
  --commit-msg-filename "$message_file"
```

Essa chamada reutiliza o hook `conventional-pre-commit` da configuração local.
Uma mensagem inválida faz a etapa falhar. O arquivo temporário é removido ao
encerrar o script por meio de `trap`, inclusive em caso de falha. A implementação
completa, com os comentários de cada tratamento, está no workflow.
