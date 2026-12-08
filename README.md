# DashCast

O DashCast organiza canais e sessões de transmissão, com foco em chat e
moderação. O sistema oferece cadastro, login, criação de canal, ciclo de
transmissões e chat com envio restrito a assinantes quando configurado.
O projeto usa Python e Django, com ambiente e dependências gerenciados por
[uv](https://docs.astral.sh/uv/).

## Execução com Docker Compose

Pré-requisitos: Docker Engine com o plugin Compose, ou Docker Desktop.
Na raiz do repositório, execute:

```bash
docker compose up --build
```

Acesse <http://localhost:8000/>. O Compose inicia o PostgreSQL 18, aguarda a
verificação de saúde do banco, aplica as migrations e inicia o Gunicorn com
dois workers e quatro threads por worker. O servidor usa Python 3.14 e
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

A criação de contas e canais segue os fluxos abaixo. Não há carga automática
de contas de demonstração nesta etapa. O banco SQLite local não é importado
automaticamente para o PostgreSQL. As decisões de execução estão em
[INFRAESTRUTURA.md](docs/specs/INFRAESTRUTURA.md).

## Preparação do ambiente sem Docker

Pré-requisitos: Git, Python 3.14 e uv instalado. Execute os comandos abaixo na
raiz do repositório.

Instale as dependências nas versões registradas em `uv.lock`:

```bash
uv sync --locked
```

Para preparar o banco de dados local e iniciar o servidor de desenvolvimento:

```bash
uv run manage.py migrate
uv run manage.py runserver
```

Acesse <http://127.0.0.1:8000/>. O SQLite é criado localmente e não deve ser
versionado. Sem `POSTGRES_HOST`, o uso local continua com SQLite e debug
ativado. Para usar um PostgreSQL existente, informe `POSTGRES_HOST`,
`POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER` e `POSTGRES_PASSWORD` no ambiente.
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
truncadas: são recusadas. As recusas de envio por intervalo de slow mode e
timeout dependem da US06 e da US05.

## Chat — US01 e US02

1. Entre em outra conta e use **Ao vivo** na navegação para abrir uma transmissão.
   O dono também pode usar **Abrir chat** no painel do canal.
2. Envie uma mensagem e abra a mesma transmissão com outra conta. O feed busca
   mensagens novas a cada dois segundos.
3. Se a sessão for de assinantes, crie uma **Assinatura** no admin do Django para
   o usuário e o canal, no estado **Ativa**. Para acessar o admin pela primeira
   vez, crie uma conta com `uv run manage.py createsuperuser`. A assinatura é
   administrada no projeto nesta etapa. Assinaturas de outros canais, canceladas
   ou aguardando pagamento não autorizam o envio.
4. Após encerrar, o dono pode abrir **Ver conversa** em **Transmissões
   anteriores**. Quem já estiver na sala passa a ter acesso somente de leitura.

O chat pertence à transmissão. Uma nova transmissão começa com uma conversa
separada. As regras do envio estão em `apps/chat/services.py`. No SQLite,
transações `IMMEDIATE` serializam o envio e o encerramento. No PostgreSQL,
o envio bloqueia a linha da transmissão com `select_for_update()`, e o
encerramento disputa esse registro, mantendo a verificação e a gravação juntas.

A [US05](docs/specs/us05/SPEC.md) documenta timeout, presença no feed, aviso
por SSE com HTMX e advisory locks por usuário e canal. Essas funcionalidades
ainda não foram implementadas; esta etapa acrescenta a infraestrutura Docker.

Os apps próprios ficam em `apps/contas/`, `apps/transmissoes/` e `apps/chat/`;
`config/` permanece na raiz. Templates compartilhados ficam em `templates/` e o tema
escuro definido em [UI.md](docs/specs/UI.md) fica em `static/css/app.css`.
O [plano](docs/plans/us08-us10/PLANO.md) registra o recorte desta entrega.

## Testes desta etapa

Os testes usam o runner do Django e banco de teste independente do banco local:

```bash
uv run manage.py test --noinput
uv run manage.py test --noinput --shuffle
uv run manage.py test apps.contas.tests
uv run manage.py test apps.chat.tests
uv run manage.py test apps.transmissoes.tests.test_unitarios
uv run manage.py test apps.transmissoes.tests.test_integracao
uv run coverage run manage.py test
uv run coverage report
```

A validação de 06/12/2026 executou 52 testes, com cobertura total de 98%.
Além dos fluxos de conta e transmissão, a suíte verifica envio, feed
compartilhado, autenticação, CSRF, acesso de assinantes e leitura da conversa
após o encerramento. Em Chromium, também foram verificados o feed entre duas
sessões, o encerramento com a sala aberta e o envio restrito.

A validação de infraestrutura de 08/12/2026 executou 56 testes com SQLite
e PostgreSQL, em ordem normal e com `--shuffle`, com cobertura total de 98%.
Os quatro testes adicionais verificam configuração por ambiente e entrega de
arquivos estáticos sem debug. Também foram conferidos por HTTP a homepage,
a página Sobre, login, admin, CSS e JavaScript no Gunicorn.
A persistência foi conferida recriando os containers com o mesmo volume.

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
| `pip-audit` | `v2.10.1`, com argumento `.` | Audita as dependências do projeto em busca de vulnerabilidades conhecidas. |
| `django-check` | `uv run manage.py check` | Executa as verificações de configuração do Django. |
| `django-migrations` | `uv run manage.py makemigrations --check` | Detecta alterações nos modelos que exigem novas migrations. |
| `coverage` | `uv run coverage run manage.py test` seguido de `uv run coverage report` | Executa os testes Django e exige cobertura mínima de 95%. |
| `conventional-pre-commit` | `v4.5.0`, estágio `commit-msg` | Valida a mensagem conforme Conventional Commits. |

As verificações Django e de cobertura usam `language: system` e
`pass_filenames: false`: executam os comandos do projeto via uv sem receber uma
lista de arquivos. Como não há `always_run: true`, hooks podem ser ignorados
quando não houver arquivos aplicáveis.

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
`push` e `pull_request`. O job `checks` executa em `ubuntu-latest`, nesta ordem:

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
