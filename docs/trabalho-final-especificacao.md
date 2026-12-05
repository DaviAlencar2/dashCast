# Trabalho de Conclusão da Disciplina

**Disciplina:** Rapid Application Development (RAD)

**Curso:** Tecnólogo em Sistemas para Internet

**Instituto Federal da Paraíba**

**Grupos:** até 3 integrantes

**Definição do sistema e repositório criado:** até 16/11 (segunda-feira)

**Entrega e apresentação:** 09/12 (quarta-feira), às 14h40

## 1. O que é este trabalho

Um sistema completo, construído do zero pelo grupo, com a mesma esteira de qualidade que se usa
fora da sala de aula.

A disciplina inteira levou até aqui. Você já modelou dados, escreveu views, construiu telas,
tratou formulários, separou quem pode de quem não pode, publicou uma API e escreveu testes que
pegam o que você quebrou de propósito. O trabalho final não acrescenta assunto novo: ele cobra
tudo junto, em um sistema que ninguém especificou para você.

A diferença em relação a todas as atividades anteriores é que **o processo vale tanto quanto o
produto**. Um sistema que funciona, entregue em um repositório sem histórico, sem testes e sem
esteira, não cumpre este trabalho.

## 2. Calendário

| Data | Dia | O que acontece |
| --- | --- | --- |
| 16/11 | segunda | Proposta entregue no Classroom, repositório no ar |
| 09/12 | quarta | Apresentação, às 14h40 |

São **23 dias** entre uma data e outra. Não é muito. A maior parte dos grupos que atrasa não
atrasa por causa do sistema: atrasa por causa da esteira, que fica para o fim e não funciona de
primeira.

Monte a esteira na primeira semana, com o sistema ainda vazio. É quando ela custa menos.

## 3. Grupos

Até **3 integrantes**. Grupos menores são permitidos; o que não muda é a exigência de
participação de todos.

Onde este documento disser "os três integrantes", leia "todos os integrantes".

## 4. Definição do sistema, até 16/11

O tema é escolhido pelo grupo e **aprovado pelo professor**. Sem aprovação registrada até 16/11,
o grupo não tem trabalho válido.

### Como entregar

A proposta é entregue por uma **atividade no Google Sala de Aula**, submetendo um **documento do
Google Docs**.

Um documento por grupo, compartilhado de modo que o professor consiga abrir **e comentar**. A
aprovação, ou os ajustes pedidos, volta como comentário no próprio documento — não é preciso
reenviar nada.

### O que o documento precisa trazer

1. O nome do sistema e uma frase dizendo para que ele serve
2. Quem são os usuários e o que cada tipo pode fazer
3. **Dez histórias de usuário**
4. A composição do grupo: **nome completo e usuário no GitHub** de cada integrante
5. O link do repositório no GitHub

O usuário do GitHub não é formalidade. É por ele que a contribuição individual da seção 9.4 é
medida — sem a lista, não há como ligar um commit a uma pessoa da turma.

### As dez histórias

Cada história segue o formato de sempre:

> Como &lt;papel&gt;, quero &lt;ação&gt;, para &lt;objetivo&gt;.

Três exigências sobre o conjunto:

- Todo papel declarado no item 2 aparece em **pelo menos duas** histórias
- **Pelo menos três** histórias trazem um critério de aceitação que descreve uma recusa — o caso
  que o sistema **não** pode deixar acontecer
- Nenhuma história descreve o funcionamento interno do sistema

```text
Ruim:     Como usuário, quero um CRUD de produtos.

Ruim:     Como sistema, quero salvar os dados no banco.

Bom:      Como gerente de estoque, quero registrar a saída
          de um item, para que o saldo reflita o que existe
          na prateleira.
          Critério: a saída é recusada quando a quantidade
          pedida é maior que o saldo disponível.
```

A primeira é ruim duas vezes: "usuário" não é papel, e "CRUD" é nome de implementação, não de
objetivo. A segunda é pior: o sistema não é usuário de si mesmo, e salvar no banco não é uma
história — é uma consequência de alguma.

**O que decide a aprovação é o conjunto, não cada história isolada.** Dez histórias de cadastro
descrevem um formulário, não um sistema.

As três recusas voltam ao longo deste documento: são elas que precisam de teste, de demonstração
na apresentação e de registro no README.

As dez histórias também são o **contrato de escopo** do grupo. Na apresentação de 09/12, o
sistema entregue é comparado com elas.

### O que não vale como tema

Nenhum dos sistemas construídos durante a disciplina: enquetes, blog, Copa do Mundo, monitoria,
eventos do campus e catálogo de TCCs. Nem versões disfarçadas deles.

## 5. Tecnologia

**Back-end em Django**, obrigatoriamente. Django 5.2 LTS ou mais recente, Python 3.12 ou mais
recente.

**O front-end é escolha do grupo.** Pode ser feito com templates Django, e pode ser feito em
outra tecnologia — React, Vue, Svelte, Angular, Flutter, o que o grupo preferir.

Se o grupo escolher front-end separado:

- O back-end expõe uma API REST com DRF
- O front-end roda em servidor próprio, em porta própria
- O CORS é configurado no back-end
- As duas partes vivem no mesmo repositório, em pastas separadas

Banco de dados: SQLite é aceito e suficiente. Se o grupo preferir PostgreSQL, ele sobe junto no
mesmo compose.

### 5.1 Dependências com uv

O gerenciador de pacotes é o `uv`, obrigatoriamente.

As dependências são declaradas no `pyproject.toml` e travadas no `uv.lock`, e **os dois arquivos
ficam versionados**. Não existe `requirements.txt` mantido à mão.

```bash
uv sync
uv run manage.py test
```

O `uv.lock` no repositório é o que garante que a máquina do avaliador instale exatamente as
mesmas versões que as de vocês — é ele que transforma "na minha máquina funciona" em algo
verificável.

Nos roteiros de laboratório da disciplina usamos `venv`, porque o `uv` não está instalado nas
máquinas do laboratório. Aqui o projeto roda em contêiner e nas máquinas de vocês, então essa
restrição não se aplica.

### 5.2 Docker Compose

O repositório precisa entregar um `docker-compose.yml` **funcional**. É por ele que o sistema
será validado: a avaliação clona o repositório e sobe tudo localmente.

```bash
docker compose up
```

Depois desse comando, e de mais nada, o sistema precisa estar acessível no navegador.

- **Um comando sobe tudo**: back-end, banco e front-end, se for separado
- As portas usadas estão escritas no README
- Nenhum passo manual entre o comando e o sistema no ar
- Nenhuma variável de ambiente que o avaliador tenha que inventar — se houver `.env`, entregue
  um `.env.example` com valores que funcionem

**Deploy continua não sendo exigido.** Compose local não é publicação: é a garantia de que o
sistema sobe em uma máquina que não é a de vocês.

### 5.3 Dados iniciais

Os dados de validação ficam **dentro do repositório**, carregados por **fixtures** ou por
**comando de bootstrap**.

Serve `python manage.py loaddata`, serve um comando de gerência próprio, serve um script chamado
pelo próprio compose. O que não serve é o avaliador ter que cadastrar dados na mão para ver uma
listagem funcionar.

Os dados precisam cobrir:

- Uma conta para **cada papel** declarado na proposta, com usuário e senha no README
- Volume suficiente para que listagem, busca, filtro e qualquer relatório mostrem alguma coisa
- O cenário necessário para reproduzir, ao vivo, **as três recusas** das histórias de usuário

Se a carga não for automática no `docker compose up`, o comando que a executa fica no README, em
uma linha.

## 6. A esteira de qualidade

O repositório tem um `.pre-commit-config.yaml` que roda, no mínimo, os itens abaixo. A esteira
precisa estar instalada na máquina de **todos** os integrantes, não só na de quem configurou.

```bash
pre-commit install --install-hooks
```

### 6.1 Formatação e lint — ruff

Um só ruff faz os dois papéis.

```yaml
- repo: https://github.com/astral-sh/ruff-pre-commit
  rev: v0.0.0 # use: pre-commit autoupdate
  hooks:
    - id: ruff-check
      args: [--fix]
    - id: ruff-format
```

Os identificadores são `ruff-check` e `ruff-format`. Tutorial antigo usa um hook chamado só
`ruff`, que não existe mais.

### 6.2 Vulnerabilidades — pip-audit

```yaml
- repo: https://github.com/pypa/pip-audit
  rev: v0.0.0 # use: pre-commit autoupdate
  hooks:
    - id: pip-audit
      args: ["."]
```

**O** `args` **não é opcional.** O pre-commit roda cada hook em um ambiente isolado, então um
`pip-audit` sem argumento audita o ambiente do próprio hook, e não as dependências do seu
projeto. Ele passa, verde, sem olhar o que importa. O ponto manda o pip-audit ler o
`pyproject.toml` do diretório atual.

**Cuidado com o `uv.lock`.** O pip-audit não lê o arquivo de trava do uv. Apontado para o ponto,
ele audita o que está *declarado* no `pyproject.toml` — que costuma ser uma faixa de versões, e
não a versão exata que o `uv sync` instalou.

Para auditar o conjunto realmente travado, exporte antes e aponte o hook para o arquivo gerado,
com `-r`:

```bash
uv export --format requirements.txt --output-file requirements-audit.txt
```

O valor do formato é `requirements.txt`, **com ponto** — `requirements-txt` não é aceito.

Qualquer um dos dois caminhos serve. Diga no README qual vocês escolheram e por quê.

### 6.3 Commits convencionais

```yaml
default_install_hook_types: [pre-commit, commit-msg]

repos:
  - repo: https://github.com/compilerla/conventional-pre-commit
    rev: v0.0.0 # use: pre-commit autoupdate
    hooks:
      - id: conventional-pre-commit
        stages: [commit-msg]
```

Repare no `default_install_hook_types`. Este hook roda no estágio `commit-msg`, que o
`pre-commit install` **não** instala por padrão. Sem essa linha, o hook está no arquivo e não
roda nunca.

Tipos aceitos: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`,
`chore`, `revert`.

### 6.4 Django

Dois hooks locais, porque o comando é do seu projeto:

```yaml
- repo: local
  hooks:
    - id: django-check
      name: django check
      entry: uv run manage.py check
      language: system
      pass_filenames: false

    - id: django-migrations
      name: migrations pendentes
      entry: uv run manage.py makemigrations --check
      language: system
      pass_filenames: false
```

O `makemigrations --check` sai com erro quando existe alteração de model sem migration
correspondente. É o que impede o clássico "na minha máquina funciona" de quem alterou o model e
esqueceu de gerar o arquivo.

Em Django anterior ao 4.2.9 era preciso acrescentar `--dry-run` para o comando não escrever a
migration em disco. Nas versões exigidas aqui, não é mais necessário.

### 6.5 Cobertura acima de 95%

Também local:

```yaml
    - id: cobertura
      name: cobertura de testes
      entry: bash -c "uv run coverage run manage.py test && uv run coverage report"
      language: system
      pass_filenames: false
```

E a configuração, no `pyproject.toml`:

```toml
[tool.coverage.run]
source = ["."]
omit = [
    "*/migrations/*", "*/tests/*", "manage.py",
    "*/settings*", "*/wsgi.py", "*/asgi.py", "*/venv/*",
]

[tool.coverage.report]
fail_under = 95
show_missing = true
```

**O** `omit` **faz parte do requisito.** Sem ele, migrations e configurações entram na conta e o
número de 95% deixa de significar o que deveria significar — para mais ou para menos, dependendo
do projeto. O `fail_under` é o que transforma a cobertura em barreira em vez de informação.

## 7. O pipeline no GitHub

O repositório tem um workflow em `.github/workflows/` que roda a cada `push` e a cada *pull
request*, e que valida **toda** a esteira da seção 6.

O caminho mais curto é rodar o próprio pre-commit dentro do pipeline:

```bash
pre-commit run --all-files
```

### A pegadinha dos commits convencionais

`pre-commit run --all-files` roda os hooks de arquivo. **Ele não roda o hook de** `commit-msg`,
porque no pipeline não existe mensagem de commit sendo escrita.

Ou seja: o pipeline verde não prova que os commits seguem a convenção.

Resolver isso é parte do requisito. O grupo precisa acrescentar um passo que verifique as
mensagens dos commits que chegaram naquele push ou naquele *pull request*. A pista: `git log`
sabe listar as mensagens de um intervalo de revisões, e o hook aceita receber um arquivo com a
mensagem.

Registre no README como vocês resolveram.

### O resto do pipeline

O pipeline também roda a suíte de testes e publica o resultado da cobertura.

**Pipeline vermelho no momento da apresentação significa trabalho não entregue.** Esta regra não
tem exceção, e é o motivo pelo qual a esteira deve ser montada na primeira semana.

## 8. Testes e cobertura

Runner padrão do Django, chamado pelo uv: `uv run manage.py test`. Nada de `pytest` nem de outro
executor.

Cobertura acima de **95%**, medida conforme a seção 6.5.

### Unitário e de integração

O trabalho exige os dois tipos, e eles não são a mesma coisa escrita duas vezes.

**Teste unitário** exercita uma peça isolada: um método de model, uma função de cálculo, uma
validação de formulário instanciado direto. Não passa por URL, não passa por view, e muitas
vezes nem toca o banco.

**Teste de integração** exercita o caminho inteiro: uma requisição entra, passa por URL, view,
model e banco, e uma resposta sai. É o que o test Client e o `APITestCase` fazem.

A separação precisa estar visível na organização dos arquivos — por exemplo, `tests/unit/` e
`tests/integration/`, ou nomes de arquivo que deixem claro qual é qual.

### Exigências que vêm da aula 9

- Cada uma das **três recusas** das histórias de usuário tem teste do caminho que funciona **e**
  do caminho que é recusado
- Se existir API, essas regras são testadas pelas duas portas
- Os testes de autorização conferem a resposta **e** o estado do banco
- A suíte passa com `--shuffle`
- Nenhum teste depende do banco de desenvolvimento
- Nenhum teste é marcado para ser pulado

## 9. Commits

### 9.1 Convenção

Todas as mensagens seguem o padrão de *Conventional Commits*, validado pelo hook da seção 6.3.

```text
feat: cadastro público de usuários
fix: corrige contagem de vagas quando a inscrição é cancelada
test: cobre a regra de horário sobreposto
```

### 9.2 Commits assinados

**O GitHub oferece verificação de assinatura de commits, então o critério será usado.**

A plataforma aceita assinatura com **GPG**, com **SSH** e com S/MIME, e exibe o selo
**Verified** nos commits cuja assinatura ela conseguiu conferir. Um administrador do repositório
ainda pode ligar, na proteção de ramo, a exigência de que commits não assinados sejam recusados.

Para este trabalho, a recomendação é **assinatura por SSH**: ela reaproveita a mesma chave que
vocês já usam para acessar o GitHub, e a configuração é curta.

```bash
git config --global gpg.format ssh
git config --global user.signingkey ~/.ssh/id_ed25519.pub
git config --global commit.gpgsign true
```

A chave pública precisa ser cadastrada no GitHub **como chave de assinatura** — é um tipo
diferente de chave de autenticação, ainda que o arquivo seja o mesmo.

Confira olhando o repositório pelo navegador: cada commit do grupo deve aparecer com o selo
**Verified**.

Vale ligar também o *vigilant mode* na conta, que é opcional e vem desligado. Com ele ativo,
qualquer commit **não** assinado aparece marcado como *Unverified*, em vez de aparecer sem marca
nenhuma.

### 9.3 Por que a assinatura importa aqui

Não é burocracia, e não é segurança abstrata.

O autor de um commit no Git é simplesmente o que está escrito na configuração local. Qualquer
pessoa pode rodar `git config user.name` com o nome de um colega e produzir um histórico em que
o trabalho aparece distribuído entre três pessoas, tendo sido feito por uma.

A assinatura é o que amarra o commit a uma conta de verdade. **É ela que torna o critério da
seção 9.4 verificável** em vez de declaratório.

### 9.4 Contribuição individual

O repositório precisa conter commits de **todos os integrantes** do grupo, identificados pelos
usuários do GitHub informados na proposta.

A distribuição das contribuições será analisada, **com apoio de ferramentas de IA**,
considerando:

- Quantos commits cada integrante fez, e ao longo de quais dias
- Que tipo de alteração cada um produziu — código de domínio, testes, esteira, documentação
- Em que partes do sistema cada um trabalhou
- A participação em *pull requests* e revisões

Não se trata de contar linhas. Linha de código é um péssimo medidor: quem escreve a regra
difícil costuma escrever menos linhas do que quem gera CRUD.

O que se procura é outra coisa: **integrante que não aparece no histórico, ou que aparece apenas
em commits automáticos e de configuração.** Nesse caso, o grupo responde sobre isso na
apresentação, e a nota individual pode ser diferente da nota do grupo.

Dois commits grandes no último dia, de um integrante que não apareceu antes, contam como não ter
aparecido.

### 9.5 Ramos e pull requests

Recomendado, não obrigatório: proteger o ramo principal e trabalhar com *pull requests*.

É o que torna a revisão entre colegas visível, e é também o que permite ligar a exigência de
commits assinados na proteção de ramo. Grupos que fizerem assim terão um histórico muito mais
fácil de defender na seção 9.4.

## 10. O repositório

Público, no GitHub, **no ar desde 16/11**. Não vale criar no fim e subir tudo de uma vez: o
histórico é parte da avaliação.

O `README.md` precisa trazer:

- Nome do sistema e para que ele serve
- Nome completo e usuário do GitHub de cada integrante
- **O comando do Docker Compose e as portas** em que cada parte sobe
- O comando de carga dos dados iniciais, se ela não for automática
- Como rodar os testes e como ver a cobertura
- **Contas de teste**, com usuário e senha para cada papel, e token se houver API
- As **três recusas** das histórias de usuário, e onde cada uma está implementada
- Como o pipeline valida as mensagens de commit (seção 7)
- O percentual de cobertura atual
- O link do documento de proposta aprovado, e quais das dez histórias não foram implementadas,
  se alguma ficou de fora
- **As cinco histórias que serão demonstradas** na apresentação

## 11. A apresentação

**09/12, a partir das 14h40.**

O prazo de entrega é **o momento da apresentação**. O que estiver no repositório até ali é o que
será avaliado.

Cada grupo tem **20 minutos**, perguntas incluídas.

O que precisa ser mostrado, nesta ordem:

1. **Cinco das dez histórias de usuário funcionando**, de ponta a ponta
2. Uma das três recusas acontecendo ao vivo, com a mensagem que o usuário vê
3. A diferença entre os papéis declarados na proposta — o que um vê e o outro não
4. A suíte de testes rodando, ao vivo, com o relatório de cobertura
5. O pipeline verde no GitHub, na tela
6. O histórico de commits, com os selos de verificação

As cinco histórias são escolhidas pelo grupo e listadas no README. Escolham as que mostram o
sistema trabalhando, não as cinco telas de cadastro — e contem com a possibilidade de ser pedida
uma sexta, fora da lista.

### Perguntas durante a apresentação

**A apresentação pode ser interrompida a qualquer momento.** Não existe um bloco de perguntas
reservado para o fim: a pergunta vem quando o assunto aparece na tela.

Qualquer integrante pode ser questionado sobre qualquer parte do trabalho — **inclusive sobre o
que o colega escreveu**. O tipo de pergunta a esperar:

- Por que essa regra está escrita aí, e não em outro lugar?
- O que acontece se eu fizer essa mesma operação pela API, em vez de pela tela?
- Que teste quebra se eu apagar esta linha?
- O que essa parte faz, e quem a escreveu?

"Foi o fulano que fez essa parte" não é resposta. É exatamente a situação que a seção 13
descreve como o único uso de IA que reprova.

**Todos os integrantes falam.** A divisão do tempo é do grupo.

Slides são opcionais. O sistema rodando não é.

O `docker compose up` é validado à parte, a partir do repositório, e não ocupa o tempo da
apresentação.

## 12. O que reprova o trabalho

Quatro situações, sem exceção:

1. **Pipeline vermelho** no momento da apresentação
2. **Cobertura abaixo de 95%**
3. **Ausência de commits** de algum integrante
4. **Sistema que não sobe** com `docker compose up`, em máquina limpa, seguindo o próprio README

O item 4 é o mais comum e o mais fácil de evitar: antes da apresentação, clone o repositório em
uma pasta nova, siga o seu README linha por linha e veja se o sistema sobe. Em um computador que
não seja o de quem escreveu o README, de preferência — e com o Docker partindo do zero, sem as
imagens que já estão em cache na sua máquina.

## 13. Uso de assistentes de inteligência artificial

**Permitido, e esperado.** A disciplina inteira foi conduzida assim.

Com duas condições:

1. **Cada integrante precisa saber explicar qualquer parte do que o grupo entregou.** Não saber
   explicar o próprio código é o único uso de IA que reprova.
2. O commit é assinado por quem o fez. Use a ferramenta que quiser para escrever o código; a
   autoria do commit é de quem apertou o botão e respondeu por ele.

Vale notar a simetria: vocês usam IA para construir, e a avaliação usa IA para ler o histórico.
Nenhum dos dois lados substitui a conversa de 09/12.

### Os artefatos de IA também são código

Se o grupo usar assistente de IA — e espera-se que use —, **os arquivos de configuração do
assistente ficam versionados no repositório**, junto com o resto do projeto.

Conforme a ferramenta, isso inclui:

- `CLAUDE.md`, `AGENTS.md` ou o arquivo de instruções equivalente
- A pasta `.claude/`, com os agentes, as skills e os comandos que o grupo escreveu
- `.github/copilot-instructions.md`, `.cursor/rules/`, `.cursorrules` ou o equivalente da
  ferramenta escolhida
- Qualquer prompt, script ou agente próprio usado para gerar, revisar ou testar código

**Cuidado com o `.gitignore`.** Várias ferramentas sugerem ignorar essas pastas por padrão, e
muito modelo de `.gitignore` já vem com elas. Aqui elas **não** são ignoradas. Confira antes de
entregar.

Duas razões.

A primeira é que **isso é fonte**. As instruções que vocês deram ao assistente determinaram o
código que saiu, do mesmo jeito que um arquivo de configuração determina o comportamento do
sistema. Quem clona o repositório precisa poder reproduzir o ambiente de trabalho, não só o
programa.

A segunda é a seção 9.4: o jeito como o grupo organizou o assistente diz bastante sobre como o
grupo organizou o trabalho. Um `CLAUDE.md` que descreve as convenções do projeto e os comandos
da esteira é um sinal diferente de nenhum arquivo.

**Nenhum desses arquivos carrega chave de API, token ou senha.** Se a configuração de vocês
precisa de credencial, ela vai para o `.env.example` com valor de exemplo, como qualquer outra.

### Planos e specs gerados por IA

Se o assistente produziu um **plano, uma especificação, uma quebra de tarefas ou um documento de
arquitetura** antes de escrever o código, esse documento vai para o repositório.

Guarde em `docs/`, versionado como qualquer outro arquivo. Não precisa ser reescrito nem
embelezado: vale o que o assistente gerou e o grupo usou de fato.

O interesse não é documental, é de processo. Um plano versionado mostra o que o grupo decidiu
**antes** de codificar, e permite comparar com o que acabou sendo feito — que é, no fundo, a
mesma pergunta que o RAD faz ao fim de cada ciclo.

### O registro de prompts

Os prompts usados ficam em **um arquivo no repositório**, para análise. Sugestão de caminho:
`PROMPTS.md`, na raiz.

Não é todo prompt, nem a conversa inteira. São os que **produziram algo que ficou** no sistema:
a regra de negócio, o modelo de dados, a configuração da esteira, a suíte de testes.

Formato mínimo, uma entrada por prompt:

```markdown
## 2026-11-22 — <integrante> — regra de capacidade da sala

Prompt:
> implemente a validação que impede inscrição acima da
> capacidade da sala, no model, e escreva os testes

Resultado: aceito com ajustes — a validação foi para o
clean() em vez do save()
```

A linha do **resultado** é a que interessa. "Aceito como veio", "aceito com ajustes",
"descartado": é ela que mostra se o grupo leu o que recebeu ou apenas colou.

Este arquivo é declaratório, e será lido **ao lado** do histórico de commits, não no lugar dele.
Um `PROMPTS.md` com quarenta entradas e um repositório com dois commits contam a mesma história
que um `PROMPTS.md` vazio.

## 14. Checklist de entrega

Antes de 09/12, às 14h40:

- [ ] Proposta aprovada, com as dez histórias
- [ ] Repositório público, com histórico desde 16/11
- [ ] Commits de todos os integrantes, com selo **Verified**
- [ ] Mensagens no padrão de *Conventional Commits*
- [ ] `.pre-commit-config.yaml` com ruff, pip-audit, commit convencional, django check,
      migrations e cobertura
- [ ] `pyproject.toml` e `uv.lock` versionados
- [ ] `pre-commit run --all-files` passando
- [ ] Pipeline verde no GitHub
- [ ] Testes unitários e de integração, separados
- [ ] Cobertura acima de 95%, com `fail_under` configurado
- [ ] Suíte passando com `--shuffle`
- [ ] `docker compose up` subindo o sistema em máquina limpa
- [ ] Dados iniciais carregando por fixture ou comando
- [ ] README completo, com portas e contas de teste
- [ ] Arquivos de configuração de IA versionados, e fora do `.gitignore`
- [ ] Planos e specs gerados por IA versionados em `docs/`
- [ ] `PROMPTS.md` preenchido, com a linha de resultado em cada entrada
- [ ] Cinco histórias escolhidas para demonstração, listadas no README
- [ ] Apresentação ensaiada, com todos os integrantes falando e preparados para interrupções
