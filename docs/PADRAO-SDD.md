# Padrão de Spec

## Conceito do sistema

A visão geral apresenta o conceito do produto: sua proposta, público, conceitos
principais, contexto de uso e limites gerais. Use descrições curtas em linguagem
comum, organizadas pelas seis dimensões inspiradas no
[ZeeSpec](https://vishalmysore.github.io/zeespec/).

Preencha [SPEC-GERAL.md](SPEC-GERAL.md) com essa visão. As especificidades devem
ser definidas nas histórias de usuário (USs) e nas specs correspondentes:
campos, quantidades, permissões por ação, estados, validações, prazos, recusas,
tratamento de falhas, integrações e escolhas técnicas. Evite duplicar essas
decisões na visão geral.

### 1. O QUE — Proposta e conceitos

Descreva o que o sistema oferece e os principais conceitos do domínio. Explique
o significado de cada conceito sem antecipar modelos, campos ou regras de
relacionamento. Inclua as exclusões que delimitam a proposta do produto.

Perguntas de apoio:

- O que é o sistema e o que ele oferece em linhas gerais?
- Quais conceitos são necessários para entender o produto?
- O que fica fora da proposta?

### 2. ONDE — Meio de acesso

Descreva por qual meio o público utiliza o sistema e em qual ambiente de uso ele
se insere, como uma aplicação web ou uma ferramenta interna. Infraestrutura,
serviços externos e configuração pertencem às specs pertinentes.

Pergunta de apoio:

- Por qual meio e em qual contexto o sistema é acessado?

### 3. QUANDO — Contexto de uso

Descreva em quais situações o produto é utilizado. Gatilhos de operações,
intervalos, expiração e ordem de processamento pertencem às specs das
funcionalidades.

Pergunta de apoio:

- Em quais situações os participantes utilizam o sistema?

### 4. QUEM — Público e papéis

Identifique os participantes e a responsabilidade geral de cada papel. Deixe
permissões, proibições e condições de acesso de cada ação nas USs e specs.

Pergunta de apoio:

- Quem utiliza o sistema e qual é o papel geral de cada participante?

### 5. POR QUE — Problema e objetivo

Explique a necessidade do público e o benefício esperado do produto. Os objetivos
de funcionalidades e as justificativas de regras específicas acompanham suas
USs e specs.

Pergunta de apoio:

- Qual problema o sistema procura resolver e para quem?

### 6. COMO — Interação geral

Explique como os participantes interagem com o produto em poucas frases.
Descreva a experiência geral; fluxos detalhados, respostas a erros e mecanismos
de implementação pertencem às specs.

Pergunta de apoio:

- Como os participantes usam o sistema para alcançar seu objetivo geral?

## Histórias de usuário e specs

| Artefato | Conteúdo |
| --- | --- |
| Conceito do sistema | Proposta, conceitos principais, público, contexto e limites gerais. |
| História de usuário (US) | Papel, ação desejada e objetivo do usuário, respeitando a proposta aprovada. |
| Spec de funcionalidade ou correção | Comportamento específico, regras, dados, permissões, condições de sucesso e recusa, decisões técnicas pertinentes e critérios de aceitação. |

Organize os artefatos específicos por US em `docs/`. Relacione cada spec à US
correspondente e mantenha a regra detalhada na spec que a define, usando
referências quando outras funcionalidades dependerem dela. Dúvidas permanecem
explícitas até serem decididas, sem inventar regras para completar o documento.

### Especificação de feature ou correção

Identifique a US relacionada e descreva, no mínimo:

- **O QUE:** qual funcionalidade ou correção está sendo especificada e seu escopo.
- **QUEM:** quais atores participam e quais permissões e restrições se aplicam.
- **POR QUE:** qual necessidade ou problema essa entrega resolve.
- **COMO:** fluxo esperado, dados necessários, regras, validações e comportamento
  em sucesso, recusa e falha, conforme aplicável.
- **CRITÉRIOS DE ACEITAÇÃO:** cenários verificáveis, incluindo os casos de recusa
  pertinentes e seus efeitos sobre os dados.

Inclua **QUANDO** para gatilhos, duração, expiração ou sequência relevantes e
**ONDE** para integrações, destinos de dados ou limites técnicos relevantes.
Registre decisões de arquitetura e infraestrutura na spec técnica pertinente e
referencie-as nas funcionalidades afetadas. Esses detalhes não precisam ser
repetidos no conceito do sistema.
