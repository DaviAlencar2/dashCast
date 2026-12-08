# Decisões arquiteturais referentes a transmissão

## Entidades

### Usuário

#### Propriedades

- Nome (nome completo)
- Nome de usuário
- Senha

### Canal

#### Propriedades

- Nome
- Dono (usuário, 1:1)
- Lista de moderadores (um usuário pode moderar várias transmissões)

A criação do canal é opcional e ocorre após o cadastro. Usuários sem canal
seguem para a página inicial após o login e podem escolher criar o canal
quando quiserem iniciar suas próprias transmissões.
Se o usuário já possuir um canal, acessar a rota de criação por GET ou POST
deve redirecionar ao painel com um aviso de que ele já possui um canal, sem
criar outro ou alterar o existente.

### Transmissão

#### Propriedades

- Nome
- Modo
  - Slow
  - Normal
- Tempo p/ o modo slow, em minutos
  - Tipo inteiro (`int`), sem aceitar valores fracionários.
  - Quando preenchido, mínimo de 1 minuto e sem limite máximo de negócio.
  - Pode estar vazio e deixar o slow "infinitamente".
- Tipo
  - Normal
  - Apenas para assinantes
- Limites de Super Chat por pessoa, para assinantes ativos e não assinantes,
  definidos ao iniciar a live conforme a [US03](us03/SPEC.md).
- Canal (apenas um por transmissão)
- Iniciada em
- Encerrada em

### Assinatura

#### Propriedades

- Canal (um canal pode ter várias assinaturas)
- Usuário (um usuário pode ter várias assinaturas com canais diferentes)
- Status
  - Cancelada
  - Ativa
  - Esperando pagamento
