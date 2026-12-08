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

## Separação dos painéis e ampliação da demonstração — 08/12/2026

- O painel do canal concentra seguidores e moderadores. O dono e quem já
  possui moderação não entram no conjunto de candidatos à concessão.
  Seguidores já moderadores continuam identificados na listagem geral.
- O chat contém o painel da live, com busca de espectadores, configuração
  do slow e timeouts ativos do canal. O feed renova o fragmento de moderação
  respeitando a permissão atual, sem apagar o texto da busca ou a rolagem.
  A conversa encerrada mantém a remoção de timeout disponível.
- Aplicação/remoção de timeout e configuração do slow retornam ao chat.
  Os botões de abrir chat e encerrar a transmissão usam um grupo flexível
  com espaçamento de 12 pixels no painel principal do canal.
- A carga inicial passou a fornecer 74 contas, seis canais com lives,
  seguidores, assinaturas e mensagens. Duas lives são restritas a assinantes.
  A repetição da carga preserva senhas, vínculos e live existente, sem duplicação.
- `simular_espectadores` renova em lote somente as presenças das contas
  fictícias nas lives de demonstração ativas. O lote não regride uma confirmação
  mais recente. O comando aceita ciclos limitados e Ctrl+C; ao parar, a regra
  normal de expiração de 5 segundos permanece válida.
- O ciclo vermelho confirmou ausência da lista no chat, botão indevido para
  moderador, redirecionamentos ao painel antigo, falta dos espectadores
  adicionais e ausência do simulador. Os testes passaram após as alterações.
- A suíte completa passou com 101 testes e cobertura de 99%, com `--shuffle`
  e seed `5190498446`. A refatoração do simulador para lote também passou nos
  três testes de demonstração, incluindo proteção de confirmações mais recentes.
- O roteiro HTTP/SSE foi adaptado e passou no projeto isolado `dashcast-paineis`,
  na porta 8001. Ele verificou os painéis, exclusão de moderadores dos candidatos,
  envio, timeout, remoção, slow e revogação. O roteiro aceita
  `DASHCAST_HTTP_URL` para escolher um ambiente separado.
- O Docker local foi reconstruído e a carga foi aplicada. Na primeira tentativa
  HTTP local, `demo_espectador` já possuía moderação e recebeu a recusa correta
  de timeout. Sua permissão foi preservada; a validação completa usou o banco isolado.
- O navegador da ferramenta estava indisponível para a conferência visual;
  foram verificados o HTML servido, HTTP/SSE, a sintaxe JavaScript e os testes Django.
- Os hooks finais passaram: Ruff, pip-audit, checks Django, migrations e
  os 101 testes em ordem normal com cobertura mínima preservada.

## Header, busca e botão de timeout — 08/12/2026

- Os links do header receberam aparência de botão e identificação da página
  atual; conta e saída ficam agrupadas com quebra de linha em telas menores.
- O nome do autor passou a ser texto. A ação de timeout usa botão separado
  com ampulheta, rótulo acessível e tooltip, tanto no histórico renderizado
  quanto nas mensagens adicionadas pelo JavaScript e na lista de espectadores.
- O integrante confirmou que a lista vazia ocorreu com apenas cadastros e
  mensagens de teste, sem sala aberta em outra conta ou simulador ativo.
  A consulta por `demo` e números já encontrava espectadores com presença
  válida. Essa regra foi preservada e o estado vazio passou a explicá-la.
- Um teste do próprio streamer confirmou busca por prefixo, número e nome.
  O caso com `@` falhou inicialmente e foi corrigido normalizando esse prefixo.
  Outro teste falhou com o nome dentro de um link e passou com o botão separado.
- A suíte passou com 103 testes, cobertura de 99% e seed `9384351247`.
  A entrega do SVG sem debug é verificada pelo teste de arquivos estáticos.
- O README ganhou roteiro de apresentação com a carga e o comando de simulação
  em outro terminal. O texto explica o que deve continuar rodando e como
  demonstrar busca, timeout, modo lento e diferentes papéis.
- A conferência visual continuou indisponível por falha do host do navegador.
  A sintaxe JavaScript e o HTML renderizado foram verificados.
- O roteiro HTTP/SSE passou na porta 8001, incluindo busca do streamer por
  `demo`, número e `@usuário`, nome como texto e ação de timeout com ícone.
  Os hooks finais passaram com os 103 testes em ordem normal e cobertura de 99%.
