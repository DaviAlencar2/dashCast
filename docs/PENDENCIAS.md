# DashCast — Pendências para a entrega

Resumo após a análise da `main` em `dc89c69`, em 08/12/2026, e a atualização
da auditoria em 09/12. As dez USs têm implementação e testes: a suíte atual
tem 131 testes e passou em PostgreSQL com `--shuffle`, com 99% de cobertura
e pre-commit completo passando. O CI do commit analisado passou; o CI das
alterações posteriores ainda deve ser conferido. Detalhes no [checklist](CHECKLIST.md).

| Pendência | O que falta fazer |
| --- | --- |
| Cinco histórias da apresentação | Preencher as cinco vagas `A definir` no [README](../README.md#histórias-escolhidas-para-demonstração). A seleção ficou reservada ao grupo. |
| Assinatura histórica | Alinhar com o professor o commit inicial `233b20a`, sem assinatura. Os outros 48 commits consultados estão verificados. |
| Máquina limpa | Repetir a subida seguindo o README sem depender do ambiente existente; preferir outro computador e imagens sem cache. Clone local com volume novo já passou. |
| Ambiente dos integrantes | Confirmar instalação dos hooks também na máquina do Davi; revisar os demais comandos do README em uma cópia limpa. |
| Ensaio | Ensaiar os 20 minutos com ambos falando, as cinco histórias, uma sexta de reserva, as quatro histórias com recusa e a comparação dos papéis. Conferir os fluxos visualmente. |
| Envio dos ajustes | Atualizações da proposta e auditoria do lock aceitas como vieram. Enviar os ajustes ao remoto quando autorizado e conferir o CI. |
| Conferência final | Revalidar testes, cobertura, pre-commit e pipeline no commit entregue. Conferir Verified, integração de todo o trabalho e dados prontos na máquina da apresentação. |

A aprovação da proposta foi considerada resolvida pelo integrante em 09/12,
com base na ausência de recusa do professor. O link da proposta está no README.
Ensaio e domínio do código pelos dois integrantes ainda dependem do grupo.
DRF, CORS, front-end separado, token de API e deploy público não são pendências
da arquitetura atual.
