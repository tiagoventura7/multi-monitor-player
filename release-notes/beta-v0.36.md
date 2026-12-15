# Beta V0.36 (build v5.38.234)

## Português
Testado no Windows (GTX 1060) com 2 outputs a tocar vídeos em Loop e NDI nos dois. Confirmado da V0.35: com a NDI pelo compositor passam a sair 300 imagens novas em cada 10 s, sem repetidas nem perdidas (antes perdiam-se ~20); o seek por segundos é exato e `play` num output errado dá um erro claro. Também testados o Multiview, o Composite Output e os comandos select_next / select_prev / go / next / prev da API.

**Correções**
- **NDI com vídeos em Loop**: a NDI descodificava o ficheiro com um ffmpeg à parte, que tinha de recomeçar em cada volta. No teu PC isso dava ~26 imagens repetidas e ~20 perdidas a cada 10 s (imagem parada e saltos). Com o motor de 2 decks, os itens em Loop e os outputs com transição passam a usar a imagem do compositor, que é exatamente a do output. Assim, a transição (crossfade…) também passa a aparecer na NDI, o que antes não acontecia.
- **Seek por percentagem** (`/api/seek?pct=…`) e **saltos relativos** (`delta`, setas do teclado): também iam parar ao keyframe anterior (seek a 50 % levava a 0 s). Passam a ser exatos, e o monitor do output acompanha logo.
- **Multiview**: os outputs e itens só entravam na grelha arrastando-os, e a janela não o dizia. O duplo clique passa a pôr o mosaico no próximo lugar livre, e a lista tem uma dica a explicar.

## English
Tested on Windows (GTX 1060) with 2 outputs playing looped videos and NDI on both. Confirmed from V0.35: with NDI through the compositor, 300 new pictures go out every 10 s, with none repeated or lost (~20 were lost before); seeking in seconds is exact and `play` on the wrong output gives a clear error. Also tested the Multiview, the Composite Output and the API's select_next / select_prev / go / next / prev commands.

**Fixes**
- **NDI with looped videos**: NDI decoded the file with a separate ffmpeg, which had to start again at each loop. On the test PC that meant ~26 repeated and ~20 lost pictures every 10 s (frozen picture and jumps). With the 2-deck engine, looped items and outputs with a transition now use the compositor's picture, which is exactly the output's. So the transition (crossfade…) now shows on NDI too, which it did not before.
- **Seek by percentage** (`/api/seek?pct=…`) and **relative jumps** (`delta`, keyboard arrows): they also landed on the keyframe before (seeking to 50 % went to 0 s). They are now exact, and the output's monitor follows at once.
- **Multiview**: outputs and items only went into the grid by dragging them, and the window did not say so. A double click now puts the tile in the next free place, and the list has a tip explaining it.
