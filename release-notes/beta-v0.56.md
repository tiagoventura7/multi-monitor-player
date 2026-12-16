# Beta V0.56 (build v5.38.254)

## Português
**Interface Qt6 — verificação: funciona da mesma maneira que a clássica**
- **Shows**: um show guardado pela clássica, aberto e guardado no Qt, fica exatamente igual (byte a byte nos dados); e um show alterado no Qt (itens, fades, opacidade, countdowns, ligações «Seguinte», camadas, presets, volume, transformação, transição) abre na clássica sem perder nada. Corrigido: «Congelar 1º» / «Congelar últ.», pausa entre itens, repetir N vezes, marcas, aspeto, horário e silenciar do item usam agora as chaves da clássica; os itens novos levam os mesmos campos; o ficheiro leva a mesma identificação e versão.
- **Fim de um item, como na clássica**: «Seguinte» / «Anterior» / «Primeiro» / «Último» ficam no mesmo output e dão a volta à lista; uma ligação a um item de outro output toca lá e pára este; se esse item já estiver no ar noutro output, este pára; «Congelar últ.» mantém a última imagem; a pausa (ms) antes do seguinte fica a preto; repetir N vezes; o countdown mantém a última imagem.
- **Botões**: Anterior / Seguinte do output, Reproduzir (o item selecionado se for desse output, senão o primeiro dele) e Parar iguais à clássica; «Congelar 1º» começa em pausa; o Silenciar do item e o ganho são aplicados ao tocar; o aspeto do item (ajustar, preencher, esticar, original, 16:9, 4:3) é respeitado.
- **Aleatório**: a janela da clássica, por output (todos os itens dele ou só os selecionados), sem repetir itens até passar por todos; «Anterior» volta pelo histórico.
- **Ecrã preto**: o output inteiro fica a preto (ecrã e monitores), como na clássica.
- **Atalhos de teclado**: os mesmos da clássica — lidos da mesma configuração (os que definiste lá funcionam no Qt), Esc para todos; a janela Atalhos mostra e altera as mesmas ações, com «Atalhos clássicos».
- **⛶ no cartão**: alterna o output entre ecrã inteiro e janela, como na clássica.
- **Countdown com «Ao Reproduzir: Retomar»**: pára com o Parar do output.
- **API / Companion**: o /api/state do Qt tem exatamente os mesmos campos e valores que o da clássica.

## English
**Qt6 interface — check: it works the same way as the classic one**
- **Shows**: a show saved by the classic interface, opened and saved in Qt, stays exactly the same; a show changed in Qt (items, fades, opacity, countdowns, «Next» links, layers, presets, volume, transform, transition) opens in the classic interface losing nothing. Fixed: Freeze first / Freeze last, pause between items, repeat N times, marks, aspect, schedule and item mute now use the classic keys; new items carry the same fields; the file carries the same id and version.
- **End of an item, as in the classic interface**: Next / Previous / First / Last stay on the same output and wrap around; a link to another output's item plays there and stops this one; if that item is already on air elsewhere, this output stops; Freeze last keeps the last picture; the pause (ms) before the next item is black; repeat N times; a countdown keeps its last picture.
- **Buttons**: the output's Previous / Next, Play (the selected item if it is that output's, else its first) and Stop as in the classic interface; Freeze first starts paused; the item's mute and gain apply on play; the item's aspect (fit, fill, stretch, original, 16:9, 4:3) is honoured.
- **Shuffle**: the classic window, per output (all its items or only the selected ones), no repeats until all have played; Previous goes back through the history.
- **Blackout**: the whole output goes black (screen and monitors), as in the classic interface.
- **Keyboard shortcuts**: the same as the classic interface — read from the same settings (the ones you set there work in Qt), Esc stops all; the Shortcuts window shows and changes the same actions, with «Classic shortcuts».
- **⛶ on the card**: switches the output between full screen and a window, as in the classic interface.
- **Countdown with «On Play: Resume»**: pauses with the output's Stop.
- **API / Companion**: Qt's /api/state has exactly the same fields and values as the classic one.
