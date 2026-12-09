# DashCast — Checklist de conclusão do projeto

**Disciplina:** Rapid Application Development (RAD) — IFPB, 2026.2  
**Entrega e apresentação:** 09/12/2026, às 14h40  
**Repositório:** `DaviAlencar2/dashCast`  
**Referência da avaliação:** commit `e46b3e9af2`, ramo `main`, em 04/12/2026 às 14h07.
**Revalidação técnica:** commit `dc89c69`, ramo `main`, em 08/12/2026.

## Como utilizar

- `[x]` **[Atendido]**: requisito com evidência na devolutiva ou nas revalidações registradas; deve ser preservado e revalidado na entrega.
- `[ ]` **[Parcial]**: há evidência de atendimento incompleto ou insuficiente na devolutiva.
- `[ ]` **[Pendente]**: requisito ainda não atendido ou ação necessária sem evidência de conclusão.
- `[ ]` **[A verificar]**: confirmação necessária, resultado contraditório ou validação final ainda não realizada.
- `[ ]` **[Condicional]**: depende da arquitetura ou da existência do recurso indicado.
- `[ ]` **[Recomendação]**: melhoria ou prática recomendada, não obrigatória.

Os rótulos são textuais para preservar a compatibilidade com checkboxes nativos do GitHub. Ao concluir um item, marque `[x]` e atualize seu rótulo. Não foram atribuídos percentuais individuais de conclusão sem evidência.

O checklist combina a especificação do professor (§§4–14), a devolutiva do DashCast (p. 1–7) e as revalidações identificadas abaixo. Os totais de **Situação inicial** preservam o diagnóstico de 04/12 e não são contagens atuais. O objetivo é concluir as dez histórias, não apenas as cinco demonstradas.

### Evidências da revalidação de 08/12

No commit `dc89c69`, os 128 testes passaram em PostgreSQL, com 99% de cobertura,
e passaram também com `--shuffle`, seed `6629865421`. `uv sync --locked` e
`pre-commit run --all-files` passaram, incluindo checagens Django e migrations.
O [CI desse commit](https://github.com/DaviAlencar2/dashCast/actions/runs/48199001611)
concluiu com sucesso.

Um clone local limpo subiu no Compose isolado `dashcast-auditoria`, com volume
novo, sem `.env`, e páginas e estáticos responderam HTTP 200 na porta 18008.
Duas cargas de demonstração mantiveram 74 contas, seis canais e seis lives,
sem duplicação. O ambiente temporário foi encerrado. A execução foi nesta
máquina, com possibilidade de imagens em cache; outro computador e a
conferência visual das dez histórias não foram revalidados nessa análise.
Os comandos e limites estão no [README](../README.md#validação-integrada-mais-recente).

O histórico da `main` contém código e testes dos dois integrantes. Dos 49
commits consultados no GitHub, 48 estavam verificados; o primeiro, `233b20a`,
permanece sem assinatura. O PR #2 e os PRs das dez histórias foram integrados.
Estas evidências não antecipam o CI do próximo commit nem as confirmações da
máquina do colega ou da apresentação. Em 09/12, o integrante informou que o
professor não recusou a proposta e determinou considerar resolvidas as
pendências relacionadas à sua aprovação. Essa resolução é declaratória.

## 1. Critérios eliminatórios (§12)

**Situação inicial:** Parcial: 1 | Pendente: 1 | A verificar: 2.

Todos devem estar atendidos no momento da apresentação, independentemente dos demais critérios.

- [ ] **[A verificar]** Pipeline do GitHub Actions verde no commit final.
- [x] **[Atendido]** Cobertura real acima de 95%, medida conforme §6.5, com `fail_under = 95` ou superior: 99% em PostgreSQL, com suíte ampliada para 131 testes na atualização da auditoria em 09/12. Revalidar ao acrescentar funcionalidades.
- [x] **[Atendido]** Commits de ambos os integrantes presentes no ramo principal: confirmados na `main` em `dc89c69`.
- [ ] **[Parcial]** Sistema sobe com `docker compose up` em clone limpo local, com banco novo e sem `.env`; falta comprovar a execução em máquina limpa, sem depender do ambiente já instalado.

**Diagnóstico histórico de 04/12:** a devolutiva registra pipeline verde e commits de ambos os integrantes, mas não existia Compose naquele commit. Os 100% de cobertura eram do esqueleto do Django. A revalidação acima mede código de domínio e substitui essa evidência inicial para os itens técnicos atuais.

## 2. Proposta e escopo (§4)

**Situação inicial:** Atendido: 5 | Pendente: 2 | A verificar: 2.

- [x] **[Atendido]** Aprovação da proposta considerada resolvida pelo integrante em 09/12/2026, com base na ausência de recusa do professor e no link informado da proposta submetida.
- [x] **[Atendido]** Definir o sistema DashCast e os papéis Espectador, Moderador e Streamer.
- [x] **[Atendido]** Definir dez histórias de usuário.
- [x] **[Atendido]** Garantir pelo menos duas histórias por papel (Espectador: 4; Moderador: 3; Streamer: 3).
- [x] **[Atendido]** Incluir pelo menos três histórias com critérios de recusa (a proposta tem quatro: US1, US2, US5 e US8).
- [x] **[Atendido]** Proposta com nome, finalidade, papéis, nomes completos, usuários GitHub e link do repositório; referência da versão submetida incluída no README, com a pendência de apresentação ao professor considerada resolvida pelo integrante.
- [x] **[Atendido]** Identificar os usuários GitHub de todos os integrantes.
- [x] **[Atendido]** Manter as dez histórias no formato papel, ação e objetivo, sem descrever funcionamento interno como história: proposta e `docs/historias-de-usuario.md` conferidos.
- [x] **[Atendido]** As dez histórias da proposta versionada possuem implementação e testes; correspondência com a proposta considerada aprovada pelo grupo, conforme a resolução declarada em 09/12.

## 3. Implementação das histórias de usuário

**Situação inicial:** Pendente: 42.

Situação histórica da devolutiva: 0/10 implementadas. Na revalidação de `dc89c69`, as dez possuem implementação e testes. Os subitens abaixo decompõem as histórias e as regras explicitadas na devolutiva; não determinam uma arquitetura específica.

### US1 — Enviar mensagem no chat (Espectador)

- [x] **[Atendido]** Permitir enviar mensagens no chat de uma transmissão ao vivo.
- [x] **[Atendido]** Exibir as mensagens aos participantes com atualização do feed a cada dois segundos.
- [x] **[Atendido]** Implementar a regra de recusa por intervalo de slow mode ainda não cumprido.
- [x] **[Atendido]** Implementar a regra de recusa por timeout ativo.
- [x] **[Atendido]** Exibir mensagens de recusa, inclusive por slow mode e timeout.
- [x] **[Atendido]** Testar envio permitido, recusa por slow mode e recusa por timeout, incluindo limites exatos e assinatura ativa sem ignorar essas restrições.

### US2 — Participar de chat restrito (Espectador)

- [x] **[Atendido]** Permitir participação em chat configurado para apenas assinantes.
- [x] **[Atendido]** Representar e verificar assinatura ativa do espectador no canal.
- [x] **[Atendido]** Recusar envio no modo apenas assinantes sem assinatura ativa.
- [x] **[Atendido]** Exibir mensagem de recusa compreensível ao usuário.
- [x] **[Atendido]** Testar envio por assinante autorizado e recusa de espectador sem assinatura ativa.

### US3 — Enviar super chat (Espectador)

- [x] **[Atendido]** Permitir envio de mensagem destacada (Super Chat), com fundo diferenciado no feed.
- [x] **[Atendido]** Exibir até três Super Chats no topo, por ordem de envio e com duração de 30 segundos por vaga.
- [x] **[Atendido]** Testar envio, fila, início e expiração do destaque. Conferir a atualização do feed e do carrossel em duas sessões do Chromium.
- [x] **[Atendido]** Aplicar os limites de Super Chat configurados pelo streamer por live e por pessoa. Testar os padrões, a configuração e a recusa após atingir a cota.

### US4 — Reportar mensagem ofensiva (Espectador)

- [x] **[Atendido]** Permitir reportar uma mensagem a partir do chat, com confirmação e um reporte por pessoa e mensagem.
- [x] **[Atendido]** Mostrar a mensagem reportada ao dono e aos moderadores autorizados do canal.
- [x] **[Atendido]** Testar envio, repetição, isolamento por transmissão, revogação de permissão e a ação de reportar em mensagens recebidas por HTMX. No Chromium, reportar um Super Chat pelo feed e conferir sua consulta pela moderação.

A integração da US4 no PR #8 passou em **122 testes em PostgreSQL**, com **99% de cobertura** e seed `4692142763`. Os 114 testes registrados para a US3 correspondem à validação anterior na `main`. Veja o [registro de validação no README](../README.md#reportar-mensagens--us04).

A validação conjunta da US4 e da US7 com o ajuste do painel passou em **128 testes em PostgreSQL** e confirmou no Chromium o aviso de exclusão e o link da mensagem visível.

### US5 — Aplicar timeout (Moderador)

- [x] **[Atendido]** Permitir silenciar temporariamente um espectador do chat, ou permanentemente sem duração.
- [x] **[Atendido]** Impedir que o espectador envie mensagens enquanto o timeout estiver ativo no canal.
- [x] **[Atendido]** Recusar timeout cujo alvo seja o streamer do canal.
- [x] **[Atendido]** Recusar timeout cujo alvo seja outro moderador do canal ou o próprio operador.
- [x] **[Atendido]** Exibir mensagem de recusa compreensível ao usuário.
- [x] **[Atendido]** Testar aplicação válida, recusa contra streamer e recusa contra moderador, presença, expiração, remoção e concorrência em PostgreSQL.

### US6 — Configurar slow mode (Moderador)

- [x] **[Atendido]** Permitir ativar/desativar o modo lento e configurar sua duração. Conforme a spec consolidada, o intervalo entre mensagens é fixo de 10 segundos.
- [x] **[Atendido]** Aplicar o intervalo de 10 segundos por usuário ao envio de mensagens (US1), incluindo dono e moderadores.
- [x] **[Atendido]** Testar configuração, aplicação do intervalo, reinício, expiração e disputas com envio.

### US7 — Excluir mensagem inadequada (Moderador)

- [x] **[Atendido]** Permitir ao dono e aos moderadores do canal excluir mensagens de uma live ativa.
- [x] **[Atendido]** Remover a mensagem do feed e do carrossel de Super Chats, inclusive em salas que já estavam abertas.
- [x] **[Atendido]** Testar permissões, exclusão, histórico e efeito sobre o feed em PostgreSQL. Conferir a remoção em duas sessões no Chromium.

### US8 — Iniciar transmissão (Streamer)

- [x] **[Atendido]** Permitir iniciar nova sessão de transmissão ao vivo com chat integrado.
- [x] **[Atendido]** Disponibilizar a sala de bate-papo da sessão iniciada.
- [x] **[Atendido]** Recusar a abertura de outra sessão ao vivo se já houver uma ativa no mesmo canal: GET e POST da rota de criação redirecionam ao painel com aviso, sem exibir o formulário.
- [x] **[Atendido]** Exibir mensagem de recusa compreensível ao usuário.
- [x] **[Atendido]** Testar abertura válida e tentativa de abertura duplicada.

### US9 — Gerenciar moderadores (Streamer)

- [x] **[Atendido]** Permitir conceder permissões de moderação a um seguidor do próprio canal sem timeout ativo.
- [x] **[Atendido]** Permitir revogar essas permissões.
- [x] **[Atendido]** Fazer as permissões concedidas ou revogadas produzirem efeito nas operações de timeout e slow mode.
- [x] **[Atendido]** Testar concessão, revogação, autorização resultante e avisos privados após confirmação no banco.

### US10 — Encerrar transmissão (Streamer)

- [x] **[Atendido]** Permitir encerrar a sessão de transmissão ao vivo.
- [x] **[Atendido]** Congelar o chat para novas mensagens após o encerramento.
- [x] **[Atendido]** Arquivar o histórico da conversa por transmissão.
- [x] **[Atendido]** Testar encerramento, bloqueio de novas mensagens e preservação do histórico.

## 4. Autenticação, autorização e integração funcional (§§4, 8 e 11)

**Situação inicial:** Pendente: 7.

- [x] **[Atendido]** Disponibilizar autenticação para os papéis previstos na proposta, com vínculos de moderação por canal.
- [x] **[Atendido]** Diferenciar os acessos e operações de Espectador, Moderador e Streamer, com permissões testadas nas interfaces e no servidor.
- [x] **[Atendido]** Aplicar as permissões no back-end: verificações de dono e moderação nas operações, inclusive em requisições diretas.
- [x] **[Atendido]** Respeitar o escopo do canal na concessão/revogação de moderação, timeout e modo lento, com testes de isolamento.
- [x] **[Atendido]** Disponibilizar interfaces para as dez histórias, exercitadas pelos testes de integração; ensaio visual final permanece na seção 14.
- [x] **[Atendido]** Garantir que as recusas não produzam alterações indevidas no banco, com asserções nos testes de envio, transmissão e moderação.
- [x] **[Atendido]** Versionar os apps, models, views, URLs, templates e migrations: contas, transmissões, chat e reportes presentes na `main`.

Os itens de integração acima são desdobramentos das histórias e dos critérios de autorização. A especificação não impõe nomes de apps, models ou mecanismo de comunicação em tempo real.

## 5. Tecnologia e dependências (§§5 e 5.1)

**Situação inicial:** Atendido: 7 | Pendente: 1 | A verificar: 1 | Condicional: 4.

- [x] **[Atendido]** Utilizar Django 5.2 LTS ou superior (devolutiva: 6.1.3).
- [x] **[Atendido]** Utilizar Python 3.12 ou superior (devolutiva: 3.14).
- [x] **[Atendido]** Utilizar `uv` como gerenciador de dependências.
- [x] **[Atendido]** Versionar `pyproject.toml` e `uv.lock`.
- [x] **[Atendido]** Não manter `requirements.txt` manualmente.
- [x] **[Atendido]** Garantir coerência entre o lockfile e o projeto (`uv sync --locked`).
- [x] **[Atendido]** Adotar front-end com templates Django, conforme arquitetura identificada na devolutiva.
- [x] **[Atendido]** Configurar o banco de dados: PostgreSQL 18 no Compose, no CI e na suíte que verifica advisory locks.
- [x] **[Atendido]** Revalidar instalação das dependências após a implementação completa: `uv sync --locked` passou em `dc89c69`; o build do clone também instalou o lock.

Se o grupo mudar para front-end separado, passam a valer os seguintes requisitos condicionais:

- [ ] **[Condicional]** Expor API REST com Django REST Framework.
- [ ] **[Condicional]** Executar o front-end em servidor e porta próprios.
- [ ] **[Condicional]** Configurar CORS no back-end.
- [ ] **[Condicional]** Manter back-end e front-end em pastas separadas no mesmo repositório.

Esses quatro itens não se aplicavam na avaliação de 04/12. Não é necessário introduzir DRF apenas para atender à especificação se forem mantidos os templates Django sem API.

## 6. Docker Compose (§5.2)

**Situação inicial:** Pendente: 7 | Condicional: 3.

- [x] **[Atendido]** Criar `docker-compose.yml` funcional na raiz do repositório: build e inicialização validados em 08/12/2026.
- [x] **[Atendido]** Disponibilizar o back-end e todos os serviços necessários com um único `docker compose up`: PostgreSQL e Gunicorn iniciados pelo Compose.
- [x] **[Atendido]** Incluir PostgreSQL no mesmo Compose: PostgreSQL 18 com volume persistente e verificação de saúde.
- [ ] **[Condicional]** Incluir front-end no Compose, caso seja separado.
- [x] **[Atendido]** Garantir inicialização do banco e aplicação das migrations sem intervenção manual: verificado com volume novo.
- [x] **[Atendido]** Garantir que o sistema fique acessível no navegador após subir: páginas e estáticos responderam HTTP 200 pelo Gunicorn em `localhost:8000`.
- [x] **[Atendido]** Documentar portas e endereços no README.
- [x] **[Atendido]** Entregar `.env.example` com valores fictícios funcionais de demonstração.
- [x] **[Atendido]** Evitar que o avaliador precise inventar variáveis ou realizar configuração manual não prevista: Compose funciona com os valores de exemplo sem criar `.env`.
- [x] **[Atendido]** Validar o Compose a partir de um clone limpo: build e healthchecks passaram com volume novo no projeto `dashcast-auditoria`, sem `.env`. Validação local; repetir em outro computador e sem cache continua recomendado.

Deploy público não é exigido.

## 7. Dados iniciais (§5.3)

**Situação inicial:** Pendente: 13.

- [x] **[Atendido]** Implementar comando de gerência `preparar_demo`, incluído nesta entrega e testado sem duplicação em duas cargas.
- [x] **[Atendido]** Disponibilizar um comando de carga de uma linha no README.
- [x] **[Atendido]** Criar pelo menos uma conta de teste para Espectador.
- [x] **[Atendido]** Criar pelo menos uma conta de teste para Moderador.
- [x] **[Atendido]** Criar pelo menos uma conta de teste para Streamer.
- [x] **[Atendido]** Documentar usuários e senhas de demonstração no README.
- [x] **[Atendido]** Disponibilizar volume de dados para as listagens e buscas existentes: 74 contas, seis canais com lives, seguidores, assinaturas e mensagens; simulador opcional de presença das contas fictícias.
- [x] **[Atendido]** Preparar cenário de slow mode e timeout para US1: contas, live e simulador disponíveis; o README descreve como ativar o slow e aplicar o timeout, sem cadastrar dados adicionais.
- [x] **[Atendido]** Preparar cenário de chat apenas para assinantes para US2: duas lives restritas e contas com e sem assinatura ativa disponíveis na carga.
- [x] **[Atendido]** Preparar cenário de moderador, streamer e espectador para US5.
- [x] **[Atendido]** Preparar cenário de canal com sessão ao vivo ativa para US8.
- [x] **[Atendido]** Garantir dados para demonstrar as funcionalidades sem cadastros manuais: `preparar_demo` cria contas, vínculos, lives e mensagens; as ações de moderação são executadas pelos fluxos documentados.
- [x] **[Atendido]** Validar a carga em banco inicialmente vazio, na suíte Django e no projeto Compose isolado `dashcast-implementacao`.

Recomendação de implementação (não obrigatória): comando `seed` idempotente, por exemplo `uv run manage.py seed`, utilizando contas fictícias exclusivas da demonstração.

## 8. Esteira de qualidade — pre-commit (§6)

**Situação inicial:** Atendido: 11 | Pendente: 1 | A verificar: 3.

- [x] **[Atendido]** Versionar `.pre-commit-config.yaml`.
- [ ] **[A verificar]** Confirmar instalação da esteira na máquina de ambos os integrantes (`pre-commit install --install-hooks`, utilizando o ambiente do projeto).
- [x] **[Atendido]** Configurar `ruff-check` com `--fix`.
- [x] **[Atendido]** Configurar `ruff-format`.
- [x] **[Atendido]** Configurar `pip-audit` para auditar a exportação do `uv.lock`: script com `uv export --locked`, arquivo temporário, `-r`, hashes obrigatórios e sem nova resolução pelo pip.
- [x] **[Atendido]** README informa a estratégia e sua justificativa: auditar as versões travadas, correspondentes à instalação sincronizada, em vez de resolver novamente as faixas do `pyproject.toml`.
- [x] **[Atendido]** Configurar `conventional-pre-commit` no estágio `commit-msg`.
- [x] **[Atendido]** Configurar `default_install_hook_types: [pre-commit, commit-msg]`.
- [x] **[Atendido]** Configurar hook local `uv run manage.py check`.
- [x] **[Atendido]** Configurar hook local `uv run manage.py makemigrations --check`.
- [x] **[Atendido]** Configurar hook local que execute testes e relatório de cobertura.
- [x] **[Atendido]** Configurar cobertura com `source = ["."]`, exclusões da especificação e `fail_under = 95`.
- [x] **[Atendido]** Confirmar `show_missing = true` em `pyproject.toml`.
- [x] **[Atendido]** Executar `pre-commit run --all-files` com sucesso no commit avaliado.
- [x] **[Atendido]** Executar novamente `pre-commit run --all-files` com todo o sistema implementado: passou na revalidação de `dc89c69`.

A atualização da auditoria em 09/12 passou nos três testes novos e no hook
real, sem vulnerabilidades conhecidas. A esteira completa passou, com 99% de
cobertura; os 131 testes também passaram embaralhados com seed `1766264253`.

Configuração de referência da especificação (§6.5):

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

## 9. Pipeline GitHub Actions (§7)

**Situação inicial:** Atendido: 9 | A verificar: 2.

- [x] **[Atendido]** Versionar workflow em `.github/workflows/`.
- [x] **[Atendido]** Executar workflow a cada `push`.
- [x] **[Atendido]** Executar workflow a cada `pull_request`.
- [x] **[Atendido]** Executar a esteira do pre-commit no CI.
- [x] **[Atendido]** Validar explicitamente as mensagens dos commits que chegaram no push ou PR.
- [x] **[Atendido]** Executar a suíte de testes no CI.
- [x] **[Atendido]** Publicar o resultado da cobertura.
- [x] **[Atendido]** Documentar no README como o CI valida mensagens de commit.
- [x] **[Atendido]** Pipeline verde no commit avaliado.
- [x] **[Atendido]** Revalidar pipeline no ramo principal após integrar todas as funcionalidades: execução `48199001611` passou em `dc89c69`.
- [ ] **[A verificar]** Garantir pipeline verde no commit entregue e no momento da apresentação.

## 10. Testes e cobertura (§8)

**Situação inicial:** Atendido: 1 | Parcial: 1 | Pendente: 20 | A verificar: 1 | Condicional: 1.

### Estrutura e execução

- [x] **[Atendido]** Utilizar runner padrão do Django, sem pytest ou outro executor.
- [x] **[Atendido]** Implementar testes unitários reais, isolados de URLs e views.
- [x] **[Atendido]** Implementar testes de integração reais, exercitando requisição, URL, view, model, banco e resposta, conforme aplicável.
- [x] **[Atendido]** Separar testes unitários e de integração em diretórios ou arquivos identificáveis.
- [x] **[Atendido]** Garantir que nenhum teste dependa do banco de desenvolvimento.
- [x] **[Atendido]** Garantir que nenhum teste esteja marcado para ser pulado.
- [x] **[Atendido]** Garantir que a suíte execute efetivamente testes e passe por completo: suíte ampliada para 131 testes, com esteira completa passando em 09/12/2026. SQLite não valida os advisory locks.
- [x] **[Atendido]** Garantir que a suíte passe com `--shuffle`: 131 testes passaram em 09/12/2026 com seed `1766264253` (PostgreSQL).
- [x] **[Atendido]** Garantir cobertura acima de 95% sobre o código de domínio implementado, conforme §6.5: total atual de 99%; revalidar nas próximas etapas.

### Recusas obrigatórias

A especificação exige pelo menos três histórias com recusa. A devolutiva identificou quatro e cobra a implementação e os testes de todas elas. Cada cenário deve verificar o comportamento permitido e o recusado.

- [x] **[Atendido]** US1: testar envio permitido após o intervalo e sem timeout.
- [x] **[Atendido]** US1: testar recusa por slow mode.
- [x] **[Atendido]** US1: testar recusa por timeout ativo.
- [x] **[Atendido]** US2: testar envio permitido por assinante ativo.
- [x] **[Atendido]** US2: testar recusa por ausência de assinatura ativa no modo restrito.
- [x] **[Atendido]** US5: testar timeout permitido contra espectador.
- [x] **[Atendido]** US5: testar recusa de timeout contra streamer.
- [x] **[Atendido]** US5: testar recusa de timeout contra outro moderador.
- [x] **[Atendido]** US8: testar abertura permitida de transmissão.
- [x] **[Atendido]** US8: testar recusa quando já existir sessão ao vivo no canal.
- [ ] **[Condicional]** Testar as regras pelas duas portas (interface web e API), se houver API.

### Autorização

- [x] **[Atendido]** Testar operações permitidas aos papéis autorizados.
- [x] **[Atendido]** Testar operações recusadas aos papéis não autorizados.
- [x] **[Atendido]** Verificar a resposta nas operações de autorização.
- [x] **[Atendido]** Verificar o estado do banco após as operações de autorização, incluindo ausência de efeitos indevidos em recusas.

Evidências nos testes de integração de transmissões, nas interfaces de
moderação, em `apps/chat/tests/test_exclusao.py` e nos testes de reportes;
todos fazem parte da suíte de 128 testes revalidada.

### Comandos de validação

```bash
uv sync --locked
sh scripts/com_postgres.sh uv run manage.py check
sh scripts/com_postgres.sh uv run manage.py makemigrations --check
sh scripts/com_postgres.sh uv run manage.py test --noinput
sh scripts/com_postgres.sh uv run manage.py test --noinput --shuffle
sh scripts/com_postgres.sh uv run coverage run manage.py test
uv run coverage report
uv run pre-commit run --all-files
```

**Divergências da devolutiva:** as páginas 1 e 4 apontam falha com `--shuffle 14969662`, enquanto a página 6 registra execução bem-sucedida com a mesma seed. Não considerar esse requisito concluído antes de executar a suíte real. A cobertura de 100% registrada nas páginas 1, 4 e 6 não comprova cobertura do domínio; a observação da página 7 confirma ausência de testes e apps. A especificação pede cobertura acima de 95%, embora o limite eliminatório e a configuração mínima sejam 95%; adotar acima de 95% como meta de conclusão.

## 11. Git, autoria e contribuição individual (§9)

**Situação inicial:** Atendido: 5 | Parcial: 2 | Pendente: 4 | A verificar: 2 | Recomendação: 4.

### Requisitos obrigatórios

- [x] **[Atendido]** Utilizar Conventional Commits (8/8 commits no padrão na avaliação).
- [x] **[Atendido]** Garantir assinatura Verified nos commits posteriores ao primeiro: 48 commits verificados na consulta do histórico de `dc89c69`. Conferir novamente os próximos commits.
- [x] **[Atendido]** Commit inicial `233b20a` considerado válido pelo integrante em 09/12 como exceção histórica. Permanece sem assinatura; o histórico não foi reescrito e não se atribui aceite ao professor.
- [x] **[Atendido]** Possuir commits de ambos os integrantes no ramo principal.
- [x] **[Atendido]** Preservar autoria consistente: quem fez o trabalho assina o commit correspondente.
- [x] **[Atendido]** Garantir contribuição efetiva de Davi Leite Alencar Bezerra (`DaviAlencar2`) em código de domínio e testes: envio, assinaturas, Super Chat, reportes e exclusão.
- [x] **[Atendido]** Garantir contribuição efetiva de Arthur Felipe Araujo da Silva (`araujofs`) em código de domínio e testes: contas, canais, ciclo de transmissões, timeout, slow mode e moderação.
- [x] **[Atendido]** Preservar histórico representativo do trabalho: há contribuições reais de implementação entre 06 e 08/12, além dos registros anteriores de configuração e documentação.
- [x] **[Atendido]** Garantir participação de ambos em partes relevantes do sistema, incluindo regras de domínio e testes.
- [x] **[Atendido]** Integrar ao `main` o trabalho das dez histórias e do ramo `docs/especificacao`: PR #2 e PRs de implementação integrados em `dc89c69`.
- [x] **[Atendido]** Preparação dos dois integrantes para explicar as contribuições próprias e do colega considerada resolvida por orientação do integrante; conduzida fora desta sessão.

### Diagnóstico da contribuição em 04/12 (devolutiva, p. 6–7)

| Integrante | Commits | Dias ativos | Domínio + testes | Índice de participação | Commits assinados |
| --- | ---: | ---: | ---: | ---: | ---: |
| Davi | 1 (12%) | 1 (33%) | 0% | 15% | 0% |
| Arthur | 7 (88%) | 2 (67%) | 0% | 51% | 100% |

Naquele momento, a devolutiva alertava que ambos só possuíam alterações de configuração, documentação ou artefatos de IA. O histórico atual inclui as implementações e os testes descritos acima. O índice considera commits, dias ativos e linhas alteradas em domínio e testes; a especificação também considera áreas trabalhadas, PRs e revisões. Não há percentual obrigatório de equilíbrio declarado. Não criar commits artificiais, atribuir trabalho de um ao outro ou usar contagem de linhas como objetivo isolado.

### Recomendações da especificação (§9.5)

- [x] **[Atendido]** Trabalhar com pull requests e revisão entre colegas (2 PRs, 1 com revisão de colega).
- [x] **[Atendido]** Preservar histórico sem force-push no ramo principal, conforme devolutiva.
- [ ] **[Recomendação]** Considerar proteção do ramo principal.
- [ ] **[Recomendação]** Considerar exigência de commits assinados na proteção do ramo.
- [ ] **[Recomendação]** Considerar ativação do vigilant mode em ambas as contas.
- [ ] **[Recomendação]** Revisar mutuamente PRs futuros antes da integração.

Assinatura SSH é recomendada, não exclusiva: GPG e S/MIME também são aceitos. O requisito é o selo Verified no GitHub.

## 12. Repositório e README (§10)

**Situação inicial:** Atendido: 6 | Parcial: 1 | Pendente: 13 | A verificar: 1 | Condicional: 1.

- [x] **[Atendido]** Repositório público no GitHub.
- [x] **[Atendido]** Repositório no ar desde 16/11/2026.
- [x] **[Atendido]** README com título DashCast.
- [x] **[Atendido]** Descrever claramente o propósito do sistema: chat e moderação de transmissões ao vivo.
- [x] **[Atendido]** Informar nome completo e usuário GitHub de Davi Leite Alencar Bezerra — `DaviAlencar2`.
- [x] **[Atendido]** Informar nome completo e usuário GitHub de Arthur Felipe Araujo da Silva — `araujofs`.
- [x] **[Atendido]** Documentar comando `docker compose up --build`.
- [x] **[Atendido]** Documentar portas de todas as partes do sistema: HTTP em 8000, PostgreSQL interno em 5432 e banco de apoio local em 5434.
- [x] **[Atendido]** Documentar comando de carga dos dados: `docker compose exec web python manage.py preparar_demo`.
- [x] **[Atendido]** Documentar como executar testes.
- [x] **[Atendido]** Documentar como consultar cobertura.
- [x] **[Atendido]** Informar contas de teste de Espectador, Moderador e Streamer, com usuários e senhas fictícios.
- [ ] **[Condicional]** Informar token de teste, caso exista API que o utilize.
- [x] **[Atendido]** Documentar recusas de US1, US2, US5 e US8, com cenários, arquivos, funções e testes na tabela do README.
- [x] **[Atendido]** Explicar como o pipeline valida mensagens de commit.
- [x] **[Atendido]** Informar estratégia do `pip-audit` e justificativa da escolha (§6.2), com comando para executar o hook no README.
- [x] **[Atendido]** Informar percentual real e atualizado de cobertura, não apenas o valor de `fail_under`.
- [x] **[Atendido]** Incluir no README o link da proposta no Google Drive, informado pelo integrante em 09/12/2026, além da cópia versionada. Pendências de aprovação consideradas resolvidas conforme a declaração registrada na seção 2.
- [x] **[Atendido]** Informar quais histórias foram implementadas: README lista as dez USs, sem histórias excluídas do escopo, e descreve o fluxo da US07.
- [x] **[Atendido]** Registrar as cinco histórias escolhidas para demonstração no README: US1, US4, US5, US7 e US9; US8 como extra. Cenários e contas indicados; divisão das falas tratada pelo grupo fora desta sessão.
- [ ] **[Parcial]** Subida e carga de demonstração conferidas em clone limpo local; falta revisar os demais passos de desenvolvimento e o roteiro visual completo nessa cópia.

Observação adicional da devolutiva: substituir `Add your description here` no `pyproject.toml` por uma descrição real do DashCast.

- [x] **[Atendido]** Atualizar descrição padrão no `pyproject.toml`: chat e moderação de transmissões ao vivo por canal.

## 13. Artefatos de inteligência artificial (§13)

**Situação inicial:** Atendido: 4 | Pendente: 6 | A verificar: 1 | Condicional: 2 | Recomendação: 1.

- [x] **[Atendido]** Versionar arquivo de instruções do assistente (`AGENTS.md`).
- [x] **[Atendido]** Manter arquivos de IA fora do `.gitignore`.
- [x] **[Atendido]** Conferir as configurações e artefatos próprios existentes no repositório: `AGENTS.md`, `PROMPTS.md`, documentos de `docs/` e scripts rastreados. Não foram encontradas configurações adicionais de assistentes na inspeção das pastas usuais.
- [x] **[Atendido]** Criar diretório `docs/` e versionar planos e specs usados: planos das US08/US10, US05/US06/US09 e US04/US07, além das specs das dez histórias.
- [x] **[Atendido]** Planos, divisão de histórias, specs e documentos de arquitetura existentes estão em `docs/` e rastreados pelo Git.
- [x] **[Atendido]** Manter `PROMPTS.md`, ampliado com os registros das implementações e ajustes posteriores à devolutiva.
- [x] **[Atendido]** `PROMPTS.md` inclui as implementações, revisões e fechamento das histórias da apresentação, com a avaliação e os ajustes determinados pelo integrante.
- [x] **[Atendido]** Registrar data, integrante, assunto, prompt e resultado nas entradas atuais.
- [x] **[Atendido]** Registrar a avaliação real nas entradas: entregas anteriores aceitas; histórias e fechamento documental aceitos com os ajustes solicitados pelo integrante.
- [x] **[Atendido]** Não incluir credenciais nos arquivos de IA, conforme avaliação de 04/12.
- [x] **[Atendido]** Conferir os 29 artefatos rastreados de instruções, prompts, documentação e scripts em 09/12: nenhum ignorado por `git check-ignore --no-index -v`; não foram encontradas credenciais reais na busca por padrões de chaves, tokens e referências a senhas. Os valores locais identificados são fictícios de demonstração.
- [x] **[Atendido]** Preparação de ambos para explicar o código com auxílio de IA considerada resolvida pelo integrante, fora desta sessão.
- [x] **[Atendido]** Autoria e assinaturas conferidas no histórico; commit inicial sem assinatura aceito pelo integrante como exceção histórica, conforme seção 11.

Observação adicional da devolutiva (p. 7): há uma `SECRET_KEY` fixa `django-insecure` em `config/settings.py`. O relatório não a classifica como critério eliminatório. Como melhoria de configuração, recomenda-se externalizar o valor real e fornecer configuração local de exemplo que funcione no Compose.

- [x] **[Atendido]** Avaliar e corrigir a configuração da `SECRET_KEY`: valor configurável por `DJANGO_SECRET_KEY`, com valores fictícios locais e de Compose documentados em `.env.example`, sem configuração manual obrigatória para a demonstração.

## 14. Apresentação (§11)

**Situação inicial:** A verificar: 19 | Condicional: 1.

**Data:** 09/12/2026, às 14h40. **Duração:** 20 minutos, incluindo perguntas. Slides são opcionais; sistema funcionando é obrigatório. A validação do Compose é feita à parte.

### Preparação

Em 09/12, o integrante determinou considerar resolvidos os itens de falas,
ensaio e preparação individual, conduzidos pelo grupo fora desta sessão.
As marcações abaixo registram essa resolução e o roteiro preparado, sem
afirmar que a apresentação ao professor já aconteceu.

- [x] **[Atendido]** Escolher cinco histórias representativas: US1, US4, US5, US7 e US9, conforme seleção do integrante.
- [x] **[Atendido]** Registrar as cinco histórias no README, com a US8 como extra, cenários e contas de demonstração.
- [x] **[Atendido]** Preparar os dados de demonstração e as contas dos três papéis: carga revalidada em banco novo; preparar novamente no ambiente da apresentação.
- [x] **[Atendido]** US8 definida como sexta história, com preparação documentada; ensaio tratado pelo grupo fora desta sessão.
- [x] **[Atendido]** Preparação das quatro histórias com recusa documentada e considerada resolvida pelo integrante.
- [x] **[Atendido]** Ensaio dentro dos 20 minutos tratado fora desta sessão e considerado resolvido pelo integrante.
- [x] **[Atendido]** Divisão das falas entre ambos tratada pelo grupo e considerada resolvida pelo integrante.

### Ordem obrigatória da demonstração

- [x] **[Atendido]** 1. Roteiro para mostrar as cinco histórias de ponta a ponta preparado.
- [x] **[Atendido]** 2. Roteiro para mostrar uma recusa e sua mensagem preparado.
- [x] **[Atendido]** 3. Comparação dos papéis incluída no roteiro.
- [x] **[Atendido]** 4. Execução dos testes e relatório de cobertura incluídos no roteiro.
- [x] **[Atendido]** 5. Exibição do pipeline verde incluída no roteiro.
- [x] **[Atendido]** 6. Histórico e assinaturas incluídos no roteiro, com a exceção histórica registrada na seção 11.

### Preparação individual para perguntas

- [x] **[Atendido]** Preparação para explicar a localização e as decisões das regras de negócio tratada pelo grupo.
- [x] **[Atendido]** Preparação para explicar o fluxo da interface ao banco tratada pelo grupo.
- [ ] **[Condicional]** Ambos conseguem explicar o comportamento das mesmas operações pela API, caso exista.
- [x] **[Atendido]** Preparação para relacionar regras e testes tratada pelo grupo.
- [x] **[Atendido]** Preparação para explicar o código do colega e sua autoria tratada pelo grupo.
- [x] **[Atendido]** Preparação para explicar a esteira, cobertura e validação de commits tratada pelo grupo.
- [x] **[Atendido]** Preparação para interrupções e perguntas tratada pelo grupo.

## 15. Verificação final da entrega

**Situação inicial:** A verificar: 18.

Executar esta seção após concluir as funcionalidades, e não usar os resultados do esqueleto inicial como evidência final.

- [x] **[Atendido]** As dez histórias possuem implementação e testes conforme a proposta versionada, considerada aprovada pelo grupo; a conferência visual final permanece na preparação da apresentação.
- [x] **[Atendido]** As quatro histórias com recusa possuem regras e testes de sucesso e recusa.
- [x] **[Atendido]** As permissões dos três papéis funcionam e estão testadas.
- [x] **[Atendido]** Dependências travadas e migrations versionadas e atualizadas em `dc89c69`.
- [x] **[Atendido]** Testes unitários e de integração separados, sem skips, independentes do banco de desenvolvimento.
- [x] **[Atendido]** Suíte normal pela esteira e suíte com `--shuffle` passando na atualização da auditoria em 09/12: 131 testes, seed `1766264253`.
- [x] **[Atendido]** Cobertura acima de 95% com a configuração exigida: 99% na atualização da auditoria em 09/12.
- [x] **[Atendido]** Pre-commit passando em todos os arquivos na atualização da auditoria em 09/12; repetir após as próximas alterações.
- [x] **[Atendido]** Clone limpo local sobe via Compose com banco novo e sem `.env`, conforme os limites registrados acima.
- [x] **[Atendido]** Dados iniciais carregam pelo comando documentado, sem duplicação em duas cargas.
- [x] **[Atendido]** README atualizado com proposta, justificativa da auditoria do lock e cinco histórias da apresentação, além da US8 extra. Falas tratadas pelo grupo fora desta sessão.
- [x] **[Atendido]** Artefatos de IA, planos e specs conferidos; registro das histórias e fechamento documental atualizado com a avaliação e os ajustes do integrante.
- [x] **[Atendido]** Histórico de contribuição real dos dois integrantes presente no `main`.
- [x] **[Atendido]** Assinaturas conferidas no histórico de referência: 48/49 verificadas; `233b20a` aceito pelo integrante como exceção histórica, sem alterar sua assinatura ou atribuir aceite ao professor.
- [ ] **[Parcial]** Dez histórias e PR #2 integrados; PR #11 da documentação ainda aberto em 09/12, com CI verde em `5d4bd87`. Seleção das histórias e fechamento documental revisados pelo integrante; publicação e integração remotas seguem o fluxo do repositório.
- [ ] **[A verificar]** Pipeline verde no commit final do ramo principal.
- [x] **[Atendido]** Cinco histórias listadas (US1, US4, US5, US7 e US9), com US8 extra; falas e ensaio considerados resolvidos pelo integrante e tratados fora desta sessão.
- [ ] **[A verificar]** Todos os quatro critérios eliminatórios da seção 1 atendidos.

## Fontes e limites

- `trabalho-final-especificacao.pdf`, Trabalho de Conclusão da Disciplina RAD, IFPB, 12 páginas, especialmente §§4–14.
- `Devolutiva do trabalho final — DashCast.pdf`, avaliação de 04/12/2026, 7 páginas, especialmente p. 1 (pendências), p. 2–3 (histórias e recusas), p. 4–5 (esteira, testes, commits e README), p. 6–7 (contribuição, execução e observações).

As histórias e recusas foram extraídas da devolutiva. Na revalidação de 08/12,
também foram consultados a proposta versionada em `docs/dashcast-especificacao.md`,
o código, os testes, o README e o histórico da `main`. A aprovação da proposta
foi considerada resolvida por declaração do integrante em 09/12, baseada na
ausência de recusa do professor; não houve confirmação independente pela
ferramenta. Não foram adicionados requisitos como pagamento
real de super chat, streaming de vídeo, WebSockets obrigatórios, deploy público
ou arquitetura específica. Os subitens técnicos são decomposições para permitir
acompanhamento, não novas exigências formais do professor. As evidências atuais
estão vinculadas ao commit indicado; as condições finais precisam ser
verificadas novamente na entrega. Veja o [resumo das pendências](PENDENCIAS.md).
