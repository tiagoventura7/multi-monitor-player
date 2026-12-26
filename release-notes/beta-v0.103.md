# Beta V0.103

## Português

**Arranque congelado / boas-vindas sem aparecer (portáteis com duas placas gráficas, dois monitores)**
- A janela de boas-vindas abre agora no meio do monitor onde está a janela principal. Se a janela principal ainda não estiver à vista, abre no monitor principal.
- Se a janela de boas-vindas não estiver visível ao fim de um instante, é mostrada outra vez no monitor principal e à frente. Se mesmo assim não aparecer, deixa de bloquear a janela principal, que volta a responder. Antes, ficava escondida mas a prender os cliques: a app parecia congelada.
- O mesmo na interface Qt6.
- Uma posição guardada da janela principal num monitor que já não existe (outro computador, um monitor desligado) é ignorada: a janela abre no monitor principal.
- Novo vigia de paragens: se a app inteira deixar de correr durante 60 s, o crash.log recebe o ponto onde cada parte da app estava. No arranque seguinte isso é copiado para o player.log. Assim, se voltar a acontecer, o registo diz exatamente onde parou.

**Abrir um show com média (.mmpz) sem congelar**
- A média é extraída em segundo plano, com uma janela de progresso (ficheiro, % e MB) e um botão Cancelar. Antes, um show com um vídeo de 12 horas congelava a janela uns 42 s.
- Cancelar não deixa ficheiros a meio.
- Nas duas interfaces (Tk e Qt6).

**Fullscreen guardado no show**
- O show guarda, por output, se o fullscreen estava ligado e se estava em ecrã inteiro ou em janela.
- Ao abrir o show, só os outputs que estavam ligados fazem «Turn On», e no mesmo modo. Os que estavam desligados ficam desligados.
- Shows guardados antes desta versão continuam a ligar todos os outputs, como até aqui.
- Nas duas interfaces.

**Waveform dos vídeos do YouTube**
- O yt-dlp tentava escrever um ficheiro temporário na pasta de instalação (Program Files) e falhava com «Permission denied». A app passa a trabalhar numa pasta onde pode escrever.

## English

**Frozen start / welcome window missing (laptops with two graphics cards, two monitors)**
- The welcome window now opens in the middle of the monitor the main window is on. If the main window is not shown yet, it opens on the main monitor.
- If the welcome window is not visible after a moment, it is shown again on the main monitor, in front. If it still does not appear, it stops blocking the main window, which answers again. Before, it stayed hidden but held every click: the app looked frozen.
- The same in the Qt6 interface.
- A saved main-window place on a monitor that is gone (another computer, a monitor unplugged) is ignored: the window opens on the main monitor.
- New stall watchdog: if the whole app stops running for 60 s, crash.log gets the point where each part of the app was. At the next start this is copied into player.log. So if it happens again, the log says exactly where it stopped.

**Opening a show with media (.mmpz) without freezing**
- The media is extracted in the background, with a progress window (file, % and MB) and a Cancel button. Before, a show with a 12-hour video froze the window for about 42 s.
- Cancel leaves no half-written files.
- In both interfaces (Tk and Qt6).

**Fullscreen saved in the show**
- The show saves, per output, whether its fullscreen was on and whether it was fullscreen or windowed.
- Opening the show turns on only the outputs that were on, in the same mode. Those that were off stay off.
- Shows saved before this version still turn all outputs on, as before.
- In both interfaces.

**Waveform of YouTube videos**
- yt-dlp tried to write a temp file in the install folder (Program Files) and failed with «Permission denied». The app now works in a folder it can write to.
