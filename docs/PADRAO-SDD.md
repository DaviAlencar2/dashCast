# Padrão de Spec

## Especificação do sistema (traduzido do ZeeSpec)

### 1. O QUE — O que o sistema é

1. O que o sistema faz?
2. Quais são as principais entidades do sistema?
3. O que pode existir no sistema?
4. O que não pode existir no sistema?
5. Quais informações devem estar sempre presentes?
6. Quais informações são opcionais?
7. Em quais estados cada entidade pode estar?
8. Quais alterações são permitidas?
9. Quais alterações não são permitidas?
10. O que nunca deve ser armazenado?

### 2. ONDE — Onde as coisas acontecem

1. De onde o sistema pode ser acessado?
2. Onde as ações são executadas: do lado do usuário ou do sistema?
3. Para onde os dados podem ir?
4. Para onde os dados NÃO podem ir?
5. Onde estão os limites do sistema?
6. Em quais pontos os sistemas externos se conectam?
7. Onde o acesso é restrito?
8. Onde podem ocorrer falhas?
9. Em quais pontos o sistema deve sempre responder?
10. Onde o comportamento muda de acordo com a localização?

### 3. QUANDO — Quando as coisas acontecem

1. Quando algo é criado?
2. Quando algo é atualizado?
3. Quando algo é excluído?
4. Quando um processo começa?
5. Quando um processo termina?
6. Quando o sistema deve responder imediatamente?
7. Quando o sistema pode responder depois?
8. Quando o sistema deve tentar novamente?
9. Quando o sistema deve bloquear ações?
10. Quando algo expira?

### 4. QUEM — Quem pode agir

1. Quem pode usar o sistema?
2. Quem pode visualizar o quê?
3. Quem pode criar entidades ou registros?
4. Quem pode atualizar entidades ou registros?
5. Quem pode excluir entidades ou registros?
6. Quem não pode acessar determinados dados?
7. Quem aprova ações importantes?
8. Quem dispara os principais eventos?
9. Quem é responsável pelas ações?
10. Quem nunca deve ter permissão para agir?

### 5. POR QUE — Por que as regras existem

1. Por que este sistema existe?
2. Por que cada funcionalidade existe?
3. Por que determinadas ações são permitidas?
4. Por que determinadas ações são bloqueadas?
5. Por que alguns dados têm acesso restrito?
6. Por que as validações são necessárias?
7. Por que o momento em que algo acontece é importante?
8. Por que algumas ações são irreversíveis?
9. Por que essas restrições são impostas?
10. Por que o sistema deve falhar em vez de tentar adivinhar?

### 6. COMO — Como o sistema se comporta

1. Como o sistema responde às ações do usuário?
2. Como o sistema se comporta quando faltam dados?
3. Como o sistema lida com entradas inválidas?
4. Como o sistema lida com erros?
5. Como o sistema se comporta quando algo falha?
6. Como o sistema se recupera de uma falha?
7. Como o sistema faz cumprir as regras?
8. Como o sistema evita comportamentos inesperados?
9. Como o sistema se comporta sob estresse?
10. Como o sistema mantém a consistência?

## Especificação de feature (ou fix, ou o que precisar de uma)

A ideia é se basear nas perguntas acima, de maneira a responder com uma frase ou pequeno texto cada uma das perguntas maiores, fechando para esse caso mais específico de feature, fix, etc.
Deve haver também uma seção de critérios de aceitação.
Dessa forma, deve ser utilizado pelo menos:

- O QUE
- QUEM
- POR QUE
- COMO
