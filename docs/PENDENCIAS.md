# DashCast — Pendências para a entrega

Resumo após a análise da `main` em `dc89c69`, em 08/12/2026, e a revisão da
documentação. As dez USs têm implementação e testes: 128 testes passaram em
PostgreSQL, também com `--shuffle`, com 99% de cobertura; pre-commit e CI do
commit analisado passaram. Os detalhes estão no [checklist](CHECKLIST.md).

| Pendência | O que falta fazer |
| --- | --- |
| Cinco histórias da apresentação | Preencher as cinco vagas `A definir` no [README](../README.md#histórias-escolhidas-para-demonstração). A seleção ficou reservada ao grupo. |
| Justificativa do pip-audit | Escrever no README o motivo da estratégia escolhida. Mantida pendente a pedido do integrante. |
| Proposta aprovada | Confirmar aprovação no prazo e acesso do professor no Classroom; incluir no README o link do registro. A proposta versionada já está referenciada. |
| Assinatura histórica | Alinhar com o professor o commit inicial `233b20a`, sem assinatura. Os outros 48 commits consultados estão verificados. |
| Máquina limpa | Repetir a subida seguindo o README sem depender do ambiente existente; preferir outro computador e imagens sem cache. Clone local com volume novo já passou. |
| Ambiente dos integrantes | Confirmar instalação dos hooks também na máquina do Davi; revisar os demais comandos do README em uma cópia limpa. |
| Ensaio | Ensaiar os 20 minutos com ambos falando, as cinco histórias, uma sexta de reserva, as quatro histórias com recusa e a comparação dos papéis. Conferir os fluxos visualmente. |
| Envio da documentação | Revisão aceita como veio e commit local autorizado. Enviar os ajustes ao remoto quando autorizado e conferir o CI resultante. |
| Conferência final | Revalidar testes, cobertura, pre-commit e pipeline no commit entregue. Conferir Verified, integração de todo o trabalho e dados prontos na máquina da apresentação. |

DRF, CORS, front-end separado, token de API e deploy público não são pendências
da arquitetura atual. Aprovação no Classroom, ensaio e domínio do código pelos
dois integrantes dependem de confirmação do grupo.
