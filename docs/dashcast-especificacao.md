# DashCast

INSTITUTO FEDERAL DA PARAÍBA

Tecnólogo em Sistemas para Internet

**Proposta de Trabalho de Conclusão da Disciplina**

**Disciplina:** Desenvolvimento Ágil para Web (RAD)

## 1. Identificação do Sistema

**Nome do sistema:** DashCast

**Descrição:** plataforma de chat em tempo real e moderação de transmissões ao vivo para canais de streaming.

## 2. Papéis de Usuário

1. **Espectador:** acessa transmissões ao vivo, acompanha o fluxo de mensagens, envia mensagens e destaques no chat e denuncia condutas inadequadas.

2. **Moderador:** aplica as diretrizes de moderação do chat em tempo real, ativa modos de restrição (como modo lento e modo apenas seguidores), remove mensagens ofensivas e aplica punições temporárias (timeout).

3. **Streamer:** cria e encerra transmissões ao vivo, gerencia as regras do seu canal, nomeia moderadores e visualiza o histórico consolidado da live.

## 3. Histórias de Usuário

### História 1 — Espectador

Como espectador, quero enviar uma mensagem no chat da transmissão ao vivo, para interagir em tempo real com o streamer e com os demais participantes.

**Critério de aceitação (RECUSA 1):** O envio da mensagem é recusado se o espectador enviar uma nova mensagem antes de decorrido o intervalo definido pelo modo lento (slow mode) da transmissão ou se ele estiver sob punição ativa (timeout).

### História 2 — Espectador

Como espectador, quero participar do chat em salas com restrição de acesso, para dialogar em debates exclusivos para apoiadores do canal.

**Critério de aceitação (RECUSA 2):** O envio da mensagem é recusado quando o chat estiver configurado como “modo apenas assinantes” e o espectador não possuir uma assinatura ativa do respectivo canal.

### História 3 — Espectador

Como espectador, quero enviar uma mensagem destacada (super chat), para garantir maior visibilidade ao meu comentário fixado no topo do chat durante a transmissão.

### História 4 — Espectador

Como espectador, quero reportar uma mensagem ofensiva para a equipe de moderação, para alertar sobre violações de conduta na transmissão.

### História 5 — Moderador

Como moderador, quero silenciar temporariamente (timeout) um espectador no chat, para impedir temporariamente que usuários que violaram as regras continuem enviando mensagens.

**Critério de aceitação (RECUSA 3):** A aplicação do silenciamento é recusada se o usuário alvo for o próprio streamer ou outro moderador do canal.

### História 6 — Moderador

Como moderador, quero configurar o tempo do modo lento (slow mode) do chat, para reduzir a velocidade das mensagens em momentos de pico da transmissão.

### História 7 — Moderador

Como moderador, quero excluir uma mensagem inadequada do chat, para que ela deixe de ser visível no feed dos demais espectadores da live.

### História 8 — Streamer

Como streamer, quero iniciar uma nova sessão de transmissão ao vivo com chat integrado, para abrir a sala de bate-papo e interagir com minha comunidade.

**Critério de aceitação (RECUSA 4):** A abertura da transmissão é recusada se o streamer já possuir outra sessão de transmissão com status “ao vivo” em andamento no mesmo canal.

### História 9 — Streamer

Como streamer, quero conceder ou revogar permissões de moderação a um espectador do meu canal, para delegar o controle de conduta do chat a membros de confiança da comunidade.

### História 10 — Streamer

Como streamer, quero encerrar a sessão de transmissão ao vivo, para congelar o chat para novas mensagens e arquivar o histórico da conversa.

## 4. Composição do Grupo

| Nome completo | Usuário no GitHub |
| --- | --- |
| Davi Leite Alencar Bezerra | davialencar2 |
| Arthur Felipe Araujo da Silva | araujofs |

## 5. Repositório no GitHub

[https://github.com/davialencar2/dashCast](https://github.com/davialencar2/dashCast)
