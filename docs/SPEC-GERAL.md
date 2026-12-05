# Especificação do sistema

## 1. O QUE — O que o sistema é

1. O que o sistema faz?
O sistema permite que streamers criem chats ao vivo, adicionem moderadores para ajudá-los a controlar o seu chat e que espectadores interajam com esse chat.

2. Quais são as principais entidades do sistema?
Usuário (três tipos: streamer, moderador e espectador), canal, chat e mensagem.

3. O que pode existir no sistema?
Os streamers podem ter apenas um canal, apenas uma live por vez e delegar o papel de moderador a quaisquer espectadores de sua live.
Os moderadores podem moderar diversas lives simultaneamente.
Espectadores podem enviar várias mensagens em vários chats simultaneamente.

4. O que não pode existir no sistema?
Mensagens não podem existir sem chat e usuário.
Live não pode existir sem streamer.
Moderador só pode ser moderador associado a um (ou mais) streamer(s).

5. Quais informações devem estar sempre presentes?
Usuário precisa de nome, nome de usuário e senha.
Mensagem precisa de autor, conteúdo e chat.
Chat precisa de nome e streamer (canal) associado.
Timeout precisa de quantidade de mensagens por segundo.
Reporte precisa estar associado a uma mensagem.

6. Quais informações são opcionais?
Timeout pode conter tempo máximo ou ficar ativo até ser desativado manualmente.
Um streamer pode adicionar uma descrição ao seu canal.
Reporte pode conter justificativa.
Slow mode pode ter tempo máximo ou ficar ativo até ser desativado manualmente.

7. Em quais estados cada entidade pode estar?
Um chat pode estar em slow mode ou normal.
Um espectador pode estar em timeout.
Um espectador pode receber papel de moderador.
Uma transmissão pode estar encerrada ou ao vivo.
Um espectador pode ser assinante ou não de um canal.

8. Quais alterações são permitidas?
Ativar/desativar slow mode de transmissão.
Ativar/desativar timeout de espectador.
Conceder/remover papel de moderador a um espectador.
Uma transmissão pode ser iniciada e então encerrada.

9. Quais alterações não são permitidas?
Uma transmissão encerrada não pode ser reiniciada.
Mensagens não podem ser editadas.

10. O que nunca deve ser armazenado?
Dados bancários.
Senhas em texto puro.

## 2. ONDE — Onde as coisas acontecem

1. De onde o sistema pode ser acessado?
A partir da web, idealmente de qualquer lugar geográfico.

2. Onde as ações são executadas: do lado do usuário ou do sistema?
Interação acontece no cliente, com o usuário, validações e processamentos no servidor.

3. Para onde os dados podem ir?
Espectadores de uma transmissão devem poder ver todas as mensagens dela, seu modo atual e usuários atualmente espectando.
Usuários devem conseguir ver suas informações cadastradas.
Usuários devem conseguir ver seu estado atual (timeout ou não, por chat), bem como reportes que fez e recebeu.
Streamer deve visualizar seus moderadores.
Moderadores devem visualizar canais que moderam.
Espectadores devem visualizar quem são os moderadores da transmissões que acompanha.
Usuários devem visualizar usuários em timeout nas transmissões que acompanha.

4. Para onde os dados NÃO podem ir?
Usuários não devem visualizar senha de outros usuários ou mesmo a sua.
Espectadores que não estejam acompanhando uma transmissão não devem visualizar seus dados.

5. Onde estão os limites do sistema?
O sistema não fará a transmissão de vídeo, apenas mensagens.
O sistema não fará uso de pagamento real.

6. Em quais pontos os sistemas externos se conectam?
Será usado uma hospedagem externa de banco de dados, o Supabase.

7. Onde o acesso é restrito?
Transmissões podem ser restritas a assinantes.
Espectadores podem ser impossibilitados de enviar mensagem caso ultrapassem limite de mensagens.

8. Onde podem ocorrer falhas?
Demora na atualização dos chats dos espectadores.
Erros de rede.
Erros no Supabase.

9. Em quais pontos o sistema deve sempre responder?
Alteração de modo da live, mostrando que foi alterado.
Exclusão de mensagem, confirmando exclusão com notificação na tela.
Timeout deve ser informado ao espectador imediatamente com notificação na tela.

10. Onde o comportamento muda de acordo com a localização?
Não muda.

## 3. QUANDO — Quando as coisas acontecem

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

## 4. QUEM — Quem pode agir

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

## 5. POR QUE — Por que as regras existem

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

## 6. COMO — Como o sistema se comporta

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
