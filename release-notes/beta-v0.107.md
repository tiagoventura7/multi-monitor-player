# Beta V0.107

## Português

**Engasgos no output (3 a 4 por segundo)**
- Depois de cada imagem enviada para o ecrã, o controlador gráfico faz esperar a parte da app que desenha até à atualização seguinte do ecrã. Desde a V0.105, essa espera podia acontecer numa chamada de OpenGL que segura o "cadeado" do Python: durante até uma atualização inteira, todas as outras partes da app (o motor de 2 decks incluído) ficavam paradas.
- Agora essa espera acontece num ponto que larga o cadeado (glFinish logo a seguir à troca de imagem). Nos ecrãs dos outputs e no monitor dentro da app.
- O player.log passa a registar, de 30 em 30 s, as atualizações do ecrã de cada output que chegaram atrasadas (quantas e a mais longa). Assim, se voltar a haver engasgos, o registo mostra-os.

**Web server pelo nome (.local)**
- Além do anúncio da própria app, o nome passa a ser anunciado também pelo serviço mDNS do Windows (Windows 10 e 11). Era por esse serviço que alguns telemóveis e computadores perguntavam, e não recebiam resposta: só o IP funcionava.
- O player.log regista os endereços anunciados e se o nome responde no próprio computador.
- **Aviso da firewall:** ao ligar o web server (Aplicar), a app avisa que a firewall do Windows tem de deixar entrar a porta do web server (TCP) e o mDNS (UDP 5353). Com OK, aparece um único pedido de administrador do Windows, que acrescenta essas regras para qualquer tipo de rede. Só volta a perguntar se a porta mudar.
- Nas duas interfaces.

**Fecho**
- Ao fechar, as janelas dos ecrãs dos outputs já só são escondidas, e não destruídas: destruí-las podia ficar preso no controlador gráfico até ao limite de tempo do fecho.

## English

**Output stutters (3 to 4 a second)**
- After each picture sent to the screen, the graphics driver makes the drawing part of the app wait for the screen's next refresh. Since V0.105, that wait could happen in an OpenGL call that holds Python's lock: for up to a whole refresh, every other part of the app (the 2-deck engine included) stood still.
- That wait now happens at a point that lets the lock go (glFinish right after the swap). On the outputs' screens and on the monitor inside the app.
- player.log now notes, every 30 s, the screen refreshes of each output that came late (how many and the longest). So if stutters come back, the log shows them.

**Web server by name (.local)**
- Besides the app's own announcement, the name is now also announced by Windows' own mDNS service (Windows 10 and 11). Some phones and computers asked through that service and got no answer: only the IP worked.
- player.log notes the announced addresses and whether the name answers on the computer itself.
- **Firewall notice:** when the web server is turned on (Apply), the app says that the Windows firewall must let in the web server's port (TCP) and mDNS (UDP 5353). With OK, a single Windows administrator prompt adds those rules for any kind of network. It only asks again if the port changes.
- In both interfaces.

**Closing**
- When closing, the outputs' screen windows are now only hidden, not destroyed: destroying them could get stuck in the graphics driver until the close's time limit.
