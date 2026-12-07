# Plano de desenvolvimento — US08 e US10

Data: 2026-12-06. Estado: aceito com ajustes.

## Objetivo e referências

Entregar cadastro, login, criação posterior do canal e o ciclo de iniciar e
encerrar transmissões pelo dono do canal. Este plano orienta uma implementação
futura; sua criação não representa código ou testes já entregues.

| Referência | Aplicação nesta entrega |
| --- | --- |
| [US08 — Iniciar transmissão](../../specs/us08/SPEC.md) | Configurar e iniciar uma transmissão, com apenas uma ativa por canal. |
| [US10 — Encerrar transmissão](../../specs/us10/SPEC.md) | Encerrar a sessão, registrar o encerramento e permitir uma nova sessão. |
| [Transmissão](../../specs/TRANSMISSAO.md) | Dados de usuário, canal e transmissão. |
| [Autorização](../../specs/AUTORIZACAO.md) | Permissões verificadas pelos relacionamentos, sem papéis Django. |
| [UI](../../specs/UI.md) | Tema escuro e cores entre o roxo da Twitch e um rosa escuro nas telas desta entrega. |
| [Padrão SDD](../../PADRAO-SDD.md) | Organização das regras, decisões técnicas e critérios verificáveis. |
| [AGENTS.md](../../../AGENTS.md) | TDD, validações, autoria e revisão dos prompts. |

Cadastro, login e criação do canal são pré-requisitos compartilhados da US08 e
da US10, sem atribuir novos números de US a essas entregas. O responsável
definiu que o canal deve ser criado em etapa posterior ao cadastro do usuário.

## Recorte da entrega

Inclui nome completo, nome de usuário e senha no cadastro; autenticação por
nome de usuário e senha; criação de um canal pelo usuário autenticado;
visualização do próprio canal; configuração, início e encerramento de lives.
O usuário recém-cadastrado pode existir sem canal.

Não inclui modelos, endpoints, telas ou testes de mensagens, chat, histórico
de conversa, moderação, assinaturas, pagamentos ou transmissão de vídeo.
Modo slow e tipo apenas para assinantes serão apenas configurações da
transmissão, sem aplicar regras de envio ou verificar assinaturas nesta fase.

| US | Critérios cobertos nesta fase | Critérios adiados |
| --- | --- | --- |
| US08 | Início pelo dono; configuração dos dados; recusa de segunda live ativa; modo normal ou slow e tempo opcional inteiro, com mínimo de 1 minuto e sem máximo de negócio. | Disponibilização e funcionamento do chat integrado exigidos pelo checklist geral. |
| US10 | Critérios 1 e 2 no domínio de transmissão: autorização e registro do encerramento; parte do critério 5: iniciar outra sessão preservando a anterior; critério 6: recusa de encerramento repetido ou sem sessão ativa. | Critérios 3 e 4, efeitos sobre mensagens do critério 1 e vínculo do histórico do critério 5. |

Não marcar US08 ou US10 como integralmente concluídas enquanto os critérios
adiados não forem implementados e testados. Preservar o registro de uma
transmissão encerrada não equivale a arquivar o histórico de uma conversa.

## Situação inicial e decisões técnicas propostas

O código versionado contém a configuração inicial do Django, autenticação e
sessões instaladas, SQLite e a rota do admin. Ainda não há apps de domínio,
telas de usuário ou testes dessas funcionalidades no repositório consultado.
Não foi executada uma suíte para estabelecer uma linha de base neste planejamento.

Diretrizes definidas para a implementação:

- Seguir [UI.md](../../specs/UI.md) em todas as telas de cadastro, login, canal
  e transmissão: tema escuro, com cores principal e secundárias entre o roxo da
  Twitch e um rosa escuro. Compartilhar a base visual entre os templates.
- Reunir todos os apps próprios do projeto na pasta `apps/`, incluindo
  `apps/contas/` e `apps/transmissoes/`. Manter `config/` na raiz, fora dessa
  pasta. Ajustar configurações de apps, imports e referências de URLs aos
  caminhos dos pacotes, preservando os identificadores usados pelas migrations.
- Usar **minutos** como unidade do tempo opcional do slow mode, conforme
  [TRANSMISSAO.md](../../specs/TRANSMISSAO.md). Explicitar a unidade no campo
  persistido, nos formulários e na exibição, mantendo o preenchimento opcional.
  Quando preenchido, aceitar apenas inteiros (`int`) a partir de 1 minuto,
  sem limite máximo de negócio. Recusar valores fracionários, sem truncar ou
  arredondar o valor enviado.
- Recusar tentativas de encerramento repetido ou sem transmissão ativa,
  informando a situação. Preservar o primeiro registro e horário de
  encerramento, sem sobrescrever ou criar outro registro nessa tentativa,
  conforme a [US10](../../specs/us10/SPEC.md).

As propostas abaixo devem ser revistas com o plano antes da implementação:

- Usar views, formulários e templates Django, aproveitando autenticação,
  sessões, proteção CSRF, validação e armazenamento seguro de senhas existentes.
  Não há necessidade prevista de novas dependências ou de uma API nesta fase.
- Organizar contas em `apps/contas/` e canal/transmissão em
  `apps/transmissoes/`. Separar as operações de iniciar e encerrar das views para
  testar as regras diretamente e reutilizar a mesma autorização.
- Adotar um usuário baseado em `AbstractUser`, com campo de nome completo e
  nome de usuário único. Definir `AUTH_USER_MODEL` antes da primeira migration
  de domínio e usar referências ao usuário configurado. Não exigir e-mail.
  Conferir o estado das migrations locais antes de aplicar essa escolha,
  sem apagar banco ou reescrever migrations já utilizadas sem avaliação.
- Relacionar canal e dono por vínculo um para um. A criação deve obter o dono
  da sessão, impedindo que o formulário atribua o canal a outro usuário.
- Representar transmissão ativa pela ausência do momento de encerramento.
  Registrar início e encerramento no servidor, respeitando a configuração de
  timezone do projeto. Cada novo início cria uma sessão distinta.
- Proteger a regra de uma transmissão ativa por canal no banco, com unicidade
  condicional, além da validação da operação. Tratar tentativas simultâneas
  com recusa compreensível, sem deixar uma segunda sessão ativa.
- Executar alterações por POST com CSRF e autorização no servidor. GET apenas
  apresenta telas. Ocultar um botão não substitui a verificação de propriedade.

## Sequência de desenvolvimento com TDD

Em cada etapa de comportamento, escrever primeiro os testes Django e executá-los
para confirmar a falha esperada. Implementar o mínimo para passarem e refatorar
com os testes relacionados verdes. Separar testes unitários das operações e
testes de integração de URL, view, formulário, banco e resposta.

### 1. Cadastro de usuário — base da US08 e da US10

Preparar o app em `apps/contas/`, modelo, formulário, view, URL, template e
migration.
O cadastro cria somente a conta; o canal será criado em outra etapa.

Testar primeiro cadastro válido, nome de usuário repetido, campos obrigatórios
ausentes, confirmação de senha divergente e senha recusada pelos validadores
configurados. Verificar que erros não criam usuário e que a senha aceita fica
armazenada como hash e permite autenticação. Confirmar ausência de canal após
o cadastro, sem exigir modelos de mensagem ou assinatura.

### 2. Login e sessão — base da US08 e da US10

Preparar formulário e tela de login usando a autenticação Django. Propor como
fluxo inicial o redirecionamento do cadastro bem-sucedido para o login e,
após autenticar, para a criação do canal caso ainda não exista ou para o
próprio canal caso já exista. Incluir saída da sessão para permitir trocar
de conta e conferir permissões pela interface.

Testar credenciais válidas e inválidas, usuário inexistente, proteção de telas
para visitantes e término da sessão. Falha de login não deve criar uma sessão
autenticada; acesso anônimo não deve alterar canal ou transmissão.

### 3. Criação posterior e tela do canal — base da US08 e da US10

Preparar modelo, migration, formulário de nome do canal, tela de criação e
tela do próprio canal. Identificar o dono pela sessão e respeitar o vínculo
um para um, inclusive em tentativas repetidas de criação.

Testar criação por usuário autenticado sem canal, recusa sem autenticação,
nome obrigatório, tentativa de atribuir outro dono e tentativa de criar um
segundo canal para o mesmo dono. Os erros não devem criar registros indevidos.
A ausência de canal deve oferecer o caminho para criá-lo antes de iniciar live.

### 4. Configuração e início de transmissão — US08

Preparar modelo e migration em `apps/transmissoes/` com nome, canal, modo, tempo
opcional de slow mode em minutos, tipo, início e encerramento. Implementar a
operação de início e o formulário acessível pelo botão na tela do canal. O servidor define canal,
início e ausência de encerramento, sem confiar nesses dados enviados pelo cliente.

Testar início válido pelo dono, modo normal, slow com e sem tempo e tipos
previstos na spec. Conferir que o tempo informado é persistido e apresentado
em minutos e que a unidade está indicada no formulário.
Testar aceitação de 1 minuto e de valores inteiros maiores, sem impor teto de
negócio. Testar recusa de zero, negativos e valores fracionários, sem truncar
ou arredondar, além da aceitação do campo vazio.
Testar dados inválidos, acesso anônimo, tentativa de iniciar
no canal alheio e segunda live ativa no mesmo canal. Verificar mensagem de
recusa e ausência de criação em todos os casos recusados.

Testar também que canais diferentes podem ter lives simultâneas e que a
proteção no banco impede duas sessões ativas no mesmo canal, inclusive quando
a validação anterior à gravação não detecta a disputa. Ajustar a estratégia de
teste de concorrência ao banco usado, sem afirmar garantias não verificadas.

A tela deve mostrar a sessão ativa e seus dados. Persistir configurações não
implica implementar o comportamento futuro do chat.

### 5. Encerramento de transmissão — US10

Implementar operação de encerramento, botão na tela do canal e resposta de
sucesso ou recusa. Preencher o encerramento da sessão ativa e preservar seu
registro e suas configurações, sem excluir ou reutilizar a sessão anterior.

Testar encerramento pelo dono, gravação do instante, acesso anônimo e tentativa
por outro usuário. Recusas não podem modificar o estado da transmissão.
Testar que o encerramento repetido informa que a transmissão já foi encerrada
e recusa a operação, preservando exatamente o primeiro registro e instante de
encerramento. Testar também a recusa informativa quando não houver sessão ativa,
sem criar ou alterar registros.

Testar o ciclo iniciar, encerrar e iniciar novamente no mesmo canal: a nova
sessão tem identidade própria e a anterior continua encerrada. Não criar
mensagens fictícias nem testes de histórico para antecipar a parte adiada.

### 6. Integração e revisão — US08 e US10

Validar o fluxo pela interface: cadastro, login, criação posterior do canal,
configuração, início, recusa por duplicidade, encerramento e novo início.
Validar também com duas contas para conferir o isolamento entre donos.

Conferir visualmente as telas conforme `UI.md`, incluindo tema escuro e paleta
definida, e revisar a organização dos apps em `apps/`, com `config/` na raiz.

Revisar migrations e as correções automáticas do Ruff. Atualizar o README com
os caminhos para executar o fluxo, o recorte implementado e as limitações.
Conferir o checklist existente e atualizar apenas critérios comprovados por
código e testes; não acrescentar notas pela criação deste plano ou de specs.

## Decisões de comportamento resolvidas

As pendências identificadas neste plano foram resolvidas pelo integrante:

| Decisão | Regra definida | Etapa afetada |
| --- | --- | --- |
| Tempo opcional do slow mode | Minutos inteiros (`int`), mínimo de 1 e sem máximo de negócio. Campo vazio continua permitido. | 4 — formulário, persistência e validação de configuração. |
| Encerramento repetido ou sem live ativa | Informar a situação e recusar a operação, preservando o primeiro registro e horário de encerramento e sem alterar dados existentes. | 5 — operação de encerramento e respostas da interface. |

O formulário de criação do canal será separado do cadastro. Não presumir
unicidade global do nome do canal ou uma política de edição/exclusão, pois
essas regras não estão definidas nas referências.

## Validação da implementação futura

Executar os testes específicos a cada ciclo vermelho/verde e, antes da entrega,
as verificações da esteira, sem reduzir o limite de cobertura:

```bash
uv sync --locked
uv run manage.py check
uv run manage.py makemigrations --check
uv run manage.py test --noinput
uv run manage.py test --noinput --shuffle
uv run coverage run manage.py test
uv run coverage report
pre-commit run --all-files
```

Conferir aplicação das migrations em banco vazio de teste, execução efetiva
dos testes e cobertura mínima configurada de 95%, buscando superar esse valor
conforme o checklist. Não versionar `db.sqlite3`.

Antes de qualquer commit, obter autorização e conferir que não há entradas
pendentes de revisão em `PROMPTS.md`. Este plano não autoriza commits ou push.

## Ajuste de fluxo — 2026-12-06

Após a implementação inicial, o integrante definiu a criação do canal como
opcional. Este ajuste substitui o redirecionamento automático para criação
descrito na etapa 2: login sem canal deve levar à homepage; quem já possui
canal segue para o próprio painel. A tela de criação oferece a opção
“Agora não”, e o usuário pode retomá-la pela homepage ou pela navegação.

A homepage e a página “Sobre o DashCast” são públicas. Ações de criação e
gestão do canal continuam exigindo autenticação e as permissões existentes.
O rodapé compartilhado passa a exibir copyright e link para a página Sobre.
Cobrir esses fluxos com testes de integração e manter o tema de `UI.md`.
