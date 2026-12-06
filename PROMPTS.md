# Registro de prompts

Registre aqui os prompts que produziram artefatos usados no projeto, conforme
`AGENTS.md`. A identidade deve seguir a ordem de preferência do contexto Git;
o aceite deve refletir a revisão do integrante responsável. Uma saída gerada
não implica aprovação.

## 2026-11-19 — Arthur Araujo — instruções para assistentes

Prompt (trechos literais; foi omitida a transcrição da seção 13 do enunciado
fornecida entre os dois trechos):
> crie um AGENTS.md com base em:
>
> e tambem leve em consideracao TDD, conventional com mensagem em portugues

Contexto fornecido: seção 13, “Uso de assistentes de inteligência artificial”,
do Trabalho Final de RAD do IFPB. Exige compreensão da entrega pelos integrantes,
autoria humana dos commits, versionamento das configurações e artefatos de IA,
planos e especificações em `docs/`, proteção de credenciais e registro dos
prompts relevantes com seu resultado real.

Resultado: aceito com ajustes — instruções adaptadas ao projeto, incluindo TDD
e Conventional Commits com mensagens em português; gerados `AGENTS.md` e este
registro; removida a regra que ignorava `docs/`, para permitir versionar os
planos e especificações. Integrante preenchido a partir de `git config user.name`
e aceite registrado conforme orientação do responsável.

## 2026-11-19 — Arthur Araujo — identificação do integrante pelo Git

Prompt:
> adicione ao agents.md essa configuracao de pegar do contexto git o integrante, ou nome ou nome de usuario, o que estiver disponivel, mas com essa ordem de preferencia

Resultado: aceito como veio — definida a preferência pelo nome configurado
no Git, seguido do nome de usuário disponível da conta autenticada. Na ausência
dos dois, o registro deve indicar `integrante não informado`.

## 2026-11-19 — Arthur Araujo — pergunta de aceite pelo sistema do agente

Prompt:
> adicione uma regra ao agents.md em que seja adicionado ao final de cada prompt que for gerar um artefato no projeto e um registro no prompts.md uma pergunta sobre o aceite com as seguintes opcoes: aceito como veio, aceito com ajustes (indicando os ajustes) e descartado, pergunta essa que deve utilizar o sistema de pergunta do agente, nao apenas escrever no chat e esperar mais um prompt, se possivel

Resultado: aceito como veio — adicionada a regra de perguntar o aceite pelo
sistema de perguntas do agente, com as três opções, detalhamento dos ajustes
e atualização do resultado após a resposta. Previsto o uso do chat apenas se
a ferramenta estiver indisponível ou não for permitida no modo atual.

## 2026-12-04 — Arthur Araujo — ajuda para preencher o padrão ZeeSpec

Prompt (duas mensagens relevantes, transcritas integralmente):
> to tentando responder o zeespec padrao para o sistema com suas 60 perguntas mas algumas parecem muito abertas e dificeis de entender, passe por cada uma e de uma ideia geral do que querem responder, procure no site deles o maximo de esclarecimento possivell
>
> adicione essa ajuda no documento do padrao que defini no projeto

Resultado: aceito como veio — ampliado `docs/PADRAO-SDD.md` com explicações
das 60 perguntas, exemplos contextualizados no DashCast, orientações para
registrar dúvidas e fontes oficiais consultadas. As interpretações e os exemplos
foram separados das orientações do ZeeSpec e não constituem aprovação de novas
regras. Preservados os enunciados, o link já acrescentado pelo integrante e a
seção de especificação de feature; `docs/SPEC-GERAL.md` não foi alterado.

## 2026-12-04 — Arthur Araujo — aceite sem espera artificial

Prompt:
> defina no agents md entao que use pergunta bloqueante onde houver disponivel, caso nao haja, faca a pergunta normal mas nao tente esperar a resposta do usuario gastando token, se acabar acabou

Resultado: aceito como veio — atualizado `AGENTS.md` para preferir pergunta
nativamente bloqueante quando disponível e permitida no modo atual. Na ausência
dela, usar a pergunta normal ou assíncrona sem simular bloqueio com `sleep`,
polling ou chamadas repetidas. Se não houver mais trabalho, concluir normalmente
e manter o aceite pendente até a resposta real do integrante.

## 2026-12-04 — Arthur Araujo — registro direto do aceite

Prompt:
> alem disso, nao quero no prompts md que voce diga que a resposta veio da pergunta no agent, nao gaste token com essa frase, especifique isso no agents

Resultado: aceito como veio — adicionada a orientação em `AGENTS.md` e
removida a frase sobre a origem do aceite na entrada do guia ZeeSpec.

## 2026-12-04 — Arthur Araujo — visão conceitual do sistema

Prompt:
> altere para que fique apenas o conceito do sistema, especificadades devem vir das specs e USs, altere tanto no padrao quanto na resposta

Resultado: aceito como veio — simplificados `docs/PADRAO-SDD.md` e
`docs/SPEC-GERAL.md` para apresentar o conceito do sistema. Regras específicas,
dados, permissões, fluxos e decisões técnicas ficam nas USs e specs pertinentes.

## 2026-12-06 — Arthur Araujo — revisão de prompts antes de commits e uso do checklist

Prompt:
> adicione também ao agents md a ideia de voce nao poder commitar caso haja algo pendente de revisao em prompts.md e alem disso, adicione uma restricao: nao adicione uma linha no checklist quando uma spec for criada referente a uma us

Resultado: aceito como veio — atualizado `AGENTS.md` para impedir commits
enquanto houver qualquer entrada pendente de revisão em `PROMPTS.md`, mesmo
com autorização prévia para commitar, e para proibir acréscimos ao checklist
apenas pela criação de uma spec de US. Removida a anotação de criação da spec
da US10 do checklist, preservando os critérios existentes.
