## Novidades da Beta V0.3

- **Triggers** (novo botão ao lado de *PiP Settings*): automações como no vMix. Cada trigger tem **Quando** (hora do dia, data e hora, a cada N segundos, arranque da app, item, output, input em direto, outro trigger), **Estado** (começa a reproduzir, parou, chegou ao fim, em pausa, chega ao marcador, faltam N segundos, ligado / desligado, silenciado verdadeiro / falso, a gravar, Live Stream no ar, com / sem sinal…) e **Ação** (reproduzir / parar item, item no preview, play / pausa / stop / próximo / anterior do output, ligar / desligar output, silenciar, volume, ir para um tempo, gravação, Live Stream, NDI, blackout, Multiview, Output Composto, ativar / desativar triggers, executar um programa, pedido HTTP, ações de atalho), com atraso opcional e «só uma vez». Os triggers são editáveis, guardados com o show e podem ser guardados / carregados numa lista à parte (`.mmptriggers`).
- **Marcadores com comentários** na waveform dos itens (botão direito na waveform): adicionar, editar, remover, ir para um marcador. Botões **⇤◆ / ◆⇥** nos outputs para saltar entre os marcadores do item a tocar; os marcadores aparecem também na waveform do output.
- Nova coluna **Loop entre marcadores**: escolhe dois marcadores e o item faz loop exato entre eles.
- **Waveform do output** em toda a largura do output, com **régua de minutos e segundos** por baixo (por cima dos tempos). Régua também por baixo da waveform dos itens.
- **Arrastar o cursor de tempo** na waveform dos itens (como na do output).
- **Fade In / Fade Out em segundos** (em vez de milissegundos).
- **Web server**: escolha da **placa de rede** por onde comunica (e onde o nome `.local` é anunciado).
- Test pattern com menu próprio (o menu do sistema fechava sozinho durante a reprodução); ISF: mudar a framerate já não congela o output; AGC: Leve e Forte corrigidos; Output Composto: os ecrãs já não ficam pretos ao desligar; macOS: Cmd+Q passa pelo fecho da app; correções na janela de verificação de hardware.

## What's new in Beta V0.3

- **Triggers** (new button next to *PiP Settings*): vMix-style automations — **When** (time of day, date and time, every N seconds, app start, item, output, live input, another trigger), **State** (starts playing, stopped, reached its end, paused, reaches a marker, N seconds left, on / off, muted true / false, recording, Live Stream on air, signal / no signal…) and **Action** (play / stop item, item to preview, output play / pause / stop / next / previous, output on / off, mute, volume, go to a time, recording, Live Stream, NDI, blackout, Multiview, Composite Output, turn triggers on / off, run a program, HTTP request, shortcut actions), with an optional delay and «only once». Editable, saved with the show, and savable / loadable as a list of their own (`.mmptriggers`).
- **Markers with comments** on the items' waveforms (right click): add, edit, remove, go to. **⇤◆ / ◆⇥** buttons on the outputs jump between the playing item's markers; markers also show on the output's waveform.
- New **Loop between markers** column: pick two markers and the item loops exactly between them.
- The **output's waveform** spans the whole output, with a **minutes:seconds ruler** under it (above the times). A ruler under the items' waveforms too.
- **Drag the time cursor** on the items' waveforms (like on the output's).
- **Fade In / Fade Out in seconds** (instead of milliseconds).
- **Web server**: pick the **network card** it uses (and where the `.local` name is announced).
- Test pattern with the app's own menu; ISF frame-rate changes no longer freeze the output; AGC Light / Strong fixed; Composite Output screens no longer stay black when turned off; macOS: Cmd+Q goes through the app's own quit; hardware-check window fixes.
