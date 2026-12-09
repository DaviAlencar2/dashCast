# Corrigir o link de mensagem excluída no painel de reportes

## Problema reproduzido

Na validação conjunta da US04 (`64c437c`) e da US07 (`38b88a6`), a exclusão
retirou a mensagem do chat e preservou o reporte no banco. O painel continuou
oferecendo **Ver no chat**, mas o link abriu uma sala sem a mensagem. O
comportamento foi reproduzido com uma mensagem comum e com um Super Chat. A
suíte combinada passou em 127 testes em PostgreSQL, com 99% de cobertura.

## Comportamento esperado

- Para uma mensagem visível, o painel mantém **Ver no chat** com destino à mensagem.
- Para uma mensagem excluída, o painel exibe **Mensagem excluída** no lugar do link.
- A moderação mantém acesso ao texto original, ao autor da mensagem, à pessoa
  que reportou e ao horário do reporte. A consulta continua limitada aos
  moderadores e ao dono do canal.

## Implementação

1. Partir de uma base que contenha as duas histórias. Com os PRs #8 e #9
   integrados, criar a branch de correção a partir da `main` atualizada.
2. Em `apps/reportes/tests/test_integracao.py`, reproduzir o fluxo com duas
   mensagens reportadas na mesma live. Excluir uma pela rota da US07 com um
   moderador autorizado. Na lista, verificar que o reporte excluído mantém
   os dados originais, mostra o aviso e perde o link para seu ID. A outra
   mensagem deve manter o link. Confirmar que o teste falha pelo link
   indevido antes de alterar o template.
3. Em `templates/reportes/lista.html`, usar
   `reporte.mensagem.excluida_em` para decidir entre o aviso e o link. A view
   já carrega a mensagem vinculada ao reporte, então o template pode usar o
   campo registrado pela US07 sem alterar a consulta ou criar uma migration.
4. Rodar os testes de integração de reportes e exclusão, a suíte completa e
   a cobertura em PostgreSQL. No Chromium, repetir o reporte seguido de
   exclusão com mensagem comum e Super Chat. Conferir que o aviso aparece no
   painel e que outra mensagem reportada ainda pode ser aberta pelo link.

## Critério de conclusão

O teste de regressão e a suíte completa passam. A moderação consegue
identificar a mensagem excluída no painel, que oferece links somente para
mensagens ainda visíveis no chat.
