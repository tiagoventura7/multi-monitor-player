# Beta V0.52 (build v5.38.250)

## Português
**Interface Qt6 — fase 3** (atalho «Multi-Monitor Player (Qt6 beta)» no Windows, ou a app com `--qt`)
- **Shows totalmente compatíveis com a interface clássica**: os ficheiros .mmp abrem e guardam-se com o mesmo formato (countdowns, capturas, NDI, RTMP, grupos, ligações «Seguinte» para outro item, fades em milissegundos). As opções que o Qt ainda não trata são mantidas ao guardar.
- **Entradas ao vivo** (botão «Adicionar ▾»): câmaras / dispositivos de vídeo (com o áudio da câmara), captura de ecrã, captura de janela (Windows), ISF (biblioteca e ficheiros .fs), NDI (fontes da rede, com «Low latency» e «Largura de banda reduzida» no menu do item) e streams (HLS, RTSP, SRT, RTMP…). Usam os mesmos leitores do motor da app e mostram «A aguardar sinal…» até a imagem chegar; também aparecem no Preview.
- **Controlo pelo Companion / API**: a interface Qt responde na mesma porta (47810) e com os mesmos comandos que a clássica — play, select, go, select_next / select_prev, next, prev, pause, stop, output, volume, mute, seek, loop, countdown, blackout — e com o mesmo /api/state.
- **Blackout** (Ctrl+B: os ecrãs ficam a preto, os monitores continuam a mostrar) e **Mudo geral** (Ctrl+M) na barra de cima.
- «Seguinte» também com Anterior, Último e ligação a um item específico (vindos da interface clássica).
- A janela lembra o tamanho e a posição.
- Ainda só na interface clássica: slideshows, YouTube, teleprompter, vistas Presets e Layers, gravação, NDI de saída, câmara virtual, videochamada.

## English
**Qt6 interface — phase 3** («Multi-Monitor Player (Qt6 beta)» shortcut on Windows, or the app with `--qt`)
- **Shows fully compatible with the classic interface**: .mmp files open and save in the same format (countdowns, captures, NDI, RTMP, groups, «Next» links to another item, fades in milliseconds). Options the Qt interface does not handle yet are kept on save.
- **Live inputs** («Add ▾» button): cameras / video devices (with the camera's audio), screen capture, window capture (Windows), ISF (library and .fs files), NDI (network sources, with «Low latency» and «Low bandwidth» in the item's menu) and streams (HLS, RTSP, SRT, RTMP…). They use the app engine's own readers and show «Waiting for signal…» until the picture arrives; they also show in the Preview.
- **Companion / API control**: the Qt interface answers on the same port (47810) with the same commands as the classic one — play, select, go, select_next / select_prev, next, prev, pause, stop, output, volume, mute, seek, loop, countdown, blackout — and the same /api/state.
- **Blackout** (Ctrl+B: the screens go black, the monitors keep showing) and **Mute all** (Ctrl+M) in the top bar.
- «Next» also with Previous, Last and links to a given item (from the classic interface).
- The window remembers its size and position.
- Still only in the classic interface: slideshows, YouTube, teleprompter, Presets and Layers views, recording, NDI output, virtual camera, video call.
