# Validação das US05, US06 e US09 — 08/12/2026

## Escopo entregue

Seguimento distinto de assinatura, gerenciamento de moderadores por canal,
presença renovada pelo feed, timeout temporário/permanente com histórico,
modo lento com intervalo fixo de 10 segundos e avisos SSE com HTMX.
O envio existente integra todas as restrições no servidor. As migrations,
os contratos e o protocolo de locks estão no [plano](PLANO.md).

## Desenvolvimento com TDD

Os testes foram escritos e executados antes das respectivas implementações.
Entre os ciclos observados:

| Comportamento | Falha inicial | Implementação verificada |
| --- | --- | --- |
| Vínculos, presença e punição | Importação de `Aviso` e demais modelos ausentes. | Modelos, migrations e serviços de moderação. |
| Intervalo e configuração do slow | Módulo de configuração inexistente. | Serviço e integração ao envio. |
| Interfaces de moderação | URL `gerenciar` inexistente. | Views, URLs, formulários e templates. |
| Dados de demonstração | Comando `preparar_demo` inexistente. | Carga repetível sem duplicação. |
| Estado visual após expiração | Painel ainda exibia `Slow`. | Consulta do estado efetivo no painel. |
| Duração acima do inteiro de 64 bits | Erro PostgreSQL `bigint out of range`. | Validação do modelo antes da gravação pelo serviço. |
| Remoção sem live acessível pela interface | Lista de canais não oferecia acesso ao painel do moderador. | Atalho condicionado ao vínculo atual, mesmo sem live. |

A disputa de timeout contra concessão também revelou um deadlock causado por
bloquear o canal de um `select_related`. O bloqueio foi limitado à transmissão
com `select_for_update(of=("self",))`; o teste de concorrência passou após a correção.

## Evidências

- A suíte foi ampliada de 56 para 96 testes Django, sem testes pulados.
  A execução com `--shuffle` passou em PostgreSQL com seed `1405557606`.
- A medição de cobertura apresentou 99%, mantendo `fail_under = 95` e as
  exclusões originais. Não foram excluídos serviços novos da medição.
- Testes transacionais usam conexões independentes e PostgreSQL real:
  primeiras aplicações simultâneas, remoções repetidas, concessão contra
  timeout, envio contra aplicação/remoção em confirmação, envios concorrentes,
  reconfiguração de slow e chaves distintas entre canais com IDs de 64 bits.
- O SSE não vê avisos de uma transação aberta. Outro teste confirma que um
  ID menor, confirmado depois de um maior, continua sendo entregue.
- Testes de integração verificam autenticação, CSRF, canal, permissões
  revogadas, formulários, recibos privados, escape HTML e estado do feed.
- Os limites temporais são testados sem espera real: expiração exata,
  envio aos 10 segundos, reinício e remoção com precisão subminuto.
- A imagem Docker foi reconstruída, coletou os estáticos e ficou saudável
  com PostgreSQL e Gunicorn. Os checks Django e de migrations passaram.
- `verificar_http.py` passou contra o Gunicorn com sessões autenticadas
  separadas de streamer, moderador e espectador: envio/feed, timeout e SSE,
  remoção, espera real de 10 segundos, desativação, revogação, SSE e recusa
  após perda da permissão. O script termina com live normal e moderação restaurada.
- A carga de demonstração foi executada em PostgreSQL inicialmente vazio;
  a suíte também a executa duas vezes e verifica a ausência de duplicação.
- `node --check` passou nos scripts de chat e avisos. `git diff --check` passou.
  As regras de ignore não ocultam os artefatos de IA ou scripts da entrega.
- Todos os hooks do estágio `pre-commit` passaram sobre os arquivos rastreados
  e novos: Ruff, pip-audit, checks Django, migrations e testes com cobertura.
  A suíte de 96 testes também passou com cobertura de 99% dentro da imagem Docker.

## Reprodução

Com Docker disponível, os hooks e comandos locais preparam o banco de apoio:

```bash
sh scripts/com_postgres.sh uv run manage.py check
sh scripts/com_postgres.sh uv run manage.py makemigrations --check
sh scripts/com_postgres.sh uv run coverage run manage.py test --noinput
uv run coverage report
sh scripts/com_postgres.sh uv run manage.py test --noinput --shuffle 1405557606
pre-commit run --all-files
```

Para repetir a validação HTTP, use um ambiente de demonstração local:

```bash
docker compose up --build -d --wait
docker compose exec web python manage.py preparar_demo
uv run python apps/transmissoes/tests/verificar_http.py
```

O script HTTP usa apenas as contas fictícias documentadas no README e altera
mensagens/configuração/permissões dessas contas durante a execução.
Ele deve ser usado em um banco de demonstração.

## Limites da validação

O navegador da ferramenta estava indisponível. Foram conferidos o HTML,
o transporte SSE e os fluxos HTTP reais, mas não a renderização visual dos
toasts ou sua execução em um navegador nesta entrega. Não houve teste de carga
nem execução em outra máquina. O CI remoto precisa ser conferido após envio;
nenhum commit ou push faz parte deste pedido.

Os demais itens de integração das dez histórias permanecem no checklist.
Esta entrega não implementa super chat, reporte ou exclusão de mensagens.
