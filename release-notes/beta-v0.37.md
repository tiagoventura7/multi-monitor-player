# Beta V0.37 (build v5.38.235)

## Português
Testado no Windows (GTX 1060) em todas as vistas — Details, Thumbnails, Icons, Preview/Program (CUT, outputs à direita), Presets (arrastar para o PREVIEW, TAKE) e Layers (Main + PiP, tocar coluna) — com 2 outputs a tocar em Loop e NDI ligada. Confirmado da V0.36: a NDI dos vídeos em Loop passa a enviar 300 imagens novas em cada 10 s, sem nenhuma perdida, mesmo a mudar de vista.

**Correções**
- **A app não abria depois de fechada**: no Windows, o processo ficava em memória ~2 minutos depois de a janela fechar (presa na limpeza dos drivers / libmpv / NDI), e durante esse tempo abrir a app não fazia nada. O processo passa a terminar de imediato. A proteção contra o arranque duplicado a seguir a uma atualização passa de 2 minutos para 30 segundos.
- **Preview/Program**: o duplo clique na imagem de um output à direita (para o tornar PROGRAM) só funcionava nas margens pretas, porque a imagem estava por cima. Passa a funcionar em toda a imagem.
- **Dicas no limite do ecrã**: ficavam cortadas (por exemplo «Double click: this output be…»). Passam a ficar sempre dentro do ecrã e a quebrar a linha quando são compridas.
- **Caixa «Escolhe um dispositivo de áudio.» do Timecode LTC**: aparecia sempre, em todos os outputs, como se fosse uma dica esquecida. Passa a aparecer só quando há um dispositivo de LTC escolhido ou o LTC está ligado (também na vista Preview/Program).
- **Cor do Output 2**: era o mesmo azul da seleção, por isso um item a tocar no Output 2 parecia selecionado. A cor por defeito do Output 2 passa a verde (o azul fica para o 7.º output), e a ajuda da lista explica que a linha fica na cor do output onde toca.
- **Vista Layers**: o nome dos clips ficava cortado em baixo pela moldura. A altura passa a ser medida, e os nomes compridos terminam em «…».

## English
Tested on Windows (GTX 1060) in every view — Details, Thumbnails, Icons, Preview/Program (CUT, outputs on the right), Presets (drag to PREVIEW, TAKE) and Layers (Main + PiP, play column) — with 2 outputs playing looped videos and NDI on. Confirmed from V0.36: NDI of looped videos now sends 300 new pictures every 10 s with none lost, even while switching views.

**Fixes**
- **The app would not open after being closed**: on Windows the process stayed in memory for ~2 minutes after the window closed (stuck in the drivers' / libmpv / NDI clean-up), and opening the app meanwhile did nothing. The process now ends at once. The protection against a double start right after an update now lasts 30 seconds instead of 2 minutes.
- **Preview/Program**: double-clicking an output's picture on the right (to make it PROGRAM) only worked on its black borders, because the picture sat on top. It now works on the whole picture.
- **Tooltips at the edge of the screen**: they were cut off (e.g. «Double click: this output be…»). They now always stay on screen and wrap when long.
- **The Timecode LTC «Pick an audio device.» box**: it always showed on every output, like a tooltip left behind. It now shows only when an LTC device is chosen or LTC is on (also in the Preview/Program view).
- **Output 2's colour**: it was the same blue as the selection, so an item playing on Output 2 looked selected. Output 2's default colour is now green (blue moves to the 7th output), and the list's help explains that a row takes the colour of the output it plays on.
- **Layers view**: clip names were cut off at the bottom by the border. The height is now measured, and long names end in «…».
