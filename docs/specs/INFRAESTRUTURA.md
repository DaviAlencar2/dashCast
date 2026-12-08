# Execução com Docker Compose

## O QUE

Executar o DashCast e o PostgreSQL com `docker compose up --build`, sem exigir
configuração manual para a demonstração local.

## COMO

- O servidor usa Python 3.14, dependências instaladas com `uv sync --locked`
  e Gunicorn sobre `config.wsgi`.
- O Gunicorn usa dois workers com 16 threads cada para atender HTTP e as
  conexões SSE autenticadas das US05 e US09.
- WhiteNoise serve os arquivos estáticos coletados, incluindo CSS, JavaScript
  e os arquivos do admin, sem um serviço adicional.
- O Compose inclui PostgreSQL 18 com volume persistente e verificação de saúde.
  O servidor aguarda o banco ficar saudável, aplica migrations e inicia o Gunicorn.
- A aplicação fica disponível em `http://localhost:8000`. O banco fica na rede
  interna do Compose, sem publicar uma porta no host.
- O Compose fornece valores fictícios de demonstração e aceita substituição
  por variáveis de ambiente, documentadas em `.env.example`. Não é necessário
  copiar esse arquivo para iniciar a demonstração.
- Envio e moderação exigem PostgreSQL por usarem advisory locks. Os settings
  mantêm o fallback SQLite para comandos antigos, mas ele não atende a esses
  fluxos nem à suíte completa. Nenhum dado SQLite é migrado automaticamente.
- O servidor no container roda sem privilégios de root, com debug desativado
  e hosts permitidos configurados. O contexto de build exclui segredos,
  ambiente virtual e banco local.

## Validação prevista

Conferir a configuração do Compose, construir e iniciar os serviços com
volume novo, acessar páginas e arquivos estáticos, executar a suíte no
PostgreSQL e verificar reinício com persistência e migrations reaplicáveis.
A suíte das US05, US06 e US09 usa PostgreSQL também nos hooks e no CI.

## Validação realizada em 08/12/2026

- Antes da implementação, os novos testes falharam pela falta de configuração
  PostgreSQL por ambiente e por respostas HTTP 404 para os arquivos estáticos.
- O build instalou o lock, coletou os estáticos e iniciou o servidor sem root.
- Com volume PostgreSQL novo, as migrations foram aplicadas automaticamente.
- Homepage, Sobre, login, admin, CSS e JavaScript responderam HTTP 200 pelo
  Gunicorn, inclusive o CSS com nome versionado referenciado no HTML.
- Os 56 testes passaram em SQLite e PostgreSQL, com cobertura de 98%.
  Também passaram com `--shuffle`, seeds `540406511` e `7453494033`, respectivamente.
- As verificações Django e de migrations passaram nos dois bancos.
- Após remover e recriar os containers preservando o volume, um registro
  fictício continuou presente. Ele foi removido ao terminar a verificação.
- Os containers do projeto isolado `dashcast-validacao` foram encerrados,
  liberando a porta 8000. Nenhum projeto Docker existente foi alterado.

A validação ocorreu nesta máquina, com o contexto de build filtrado por
`.dockerignore`. A conferência em clone limpo em outra máquina permanece pendente.

## Integração das US05, US06 e US09 — 08/12/2026

- As migrations acrescentam presença, seguimento, moderação, timeout,
  chaves de advisory lock e avisos com recibo.
- O SSE consulta avisos confirmados no banco compartilhado; não depende de
  memória de um worker nem de broker. Cada conexão ocupa uma thread e é
  encerrada após cerca de 20 segundos para reconectar.
- `scripts/com_postgres.sh` prepara apenas o banco do projeto local
  `dashcast-testes` na porta loopback 5434, ou reutiliza `POSTGRES_HOST`.
  O serviço PostgreSQL 18 do CI fornece a conexão aos mesmos hooks.
- `preparar_demo` fornece contas fictícias e uma live, sem carga automática
  no startup. O comando e as credenciais estão no README.
- HTMX e a extensão SSE são servidos pelo WhiteNoise a partir de cópias
  locais com suas licenças. Não é necessária conexão com CDN no navegador.

A validação histórica acima pertence à entrega inicial de infraestrutura.
As evidências da integração estão em
[VALIDACAO.md](../plans/us05-us06-us09/VALIDACAO.md).
Não houve teste de carga nem validação em outra máquina.
Os valores de exemplo são destinados à demonstração local, não a deploy público.
