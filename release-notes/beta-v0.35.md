# Beta V0.35 (build v5.38.233)

## Português
Testado no Windows (GTX 1060) com 2 outputs, vídeos reais e NDI ligada nos dois: janela About com scroll, comandos da API (play, pausa, seek, volume, mute, Black screen, NDI, Stop all / Play all), guardar o espetáculo, fechar e reabrir com «Abrir último espetáculo» (outputs, volumes, NDI e atribuição dos itens voltaram iguais) e o menu de Loop na lista.

**Correções**
- **NDI mais fluida**: o compositor lia a imagem para a NDI ~32 vezes por segundo para um emissor a 30 fps; a fila enchia e deitava fora ~2 imagens por segundo (pequenos saltos e ~100 ms de atraso). A leitura passa a ter uma cadência exata (os fps escolhidos). Também beneficia a Câmara Virtual.
- **Seek pela API / Companion** (`/api/seek?value=…`): ia parar ao keyframe anterior. Num vídeo com keyframes espaçados, «seek 6» levava a 0 s. Passa a ser exato, como a barra de tempo da app. O mesmo para largar a barra de tempo do output e para a sincronização do modo Backup, que ficava a ressincronizar a cada 1,5 s.
- **`/api/play?output=2&item=3`** com o item 3 atribuído ao Output 1: tocava-o no Output 1 (substituindo o que estava no ar) e respondia «ok». Passa a devolver um erro claro e não muda nada.
- **Textos em inglês**: a janela de guardar dizia «Save playlist» e a confirmação «Preset … was saved». Passam a «Save show» / «Open show» / «The show … was saved», e o nome sugerido é «show» em vez de «playlist».
- **Log**: a linha da NDI que estava em português passa a inglês, como o resto do log.

## English
Tested on Windows (GTX 1060) with 2 outputs, real videos and NDI on both: the About window with its scroll bar, API commands (play, pause, seek, volume, mute, Black screen, NDI, Stop all / Play all), saving the show, closing and reopening with «Open Last Show» (outputs, volumes, NDI and item assignments came back the same) and the Loop menu in the list.

**Fixes**
- **Smoother NDI**: the compositor read the picture for NDI ~32 times a second for a 30 fps sender; the queue filled up and ~2 pictures a second were thrown away (small stutters and ~100 ms of delay). Reading now has an exact cadence (the chosen fps). The Virtual Camera benefits too.
- **Seek from the API / Companion** (`/api/seek?value=…`): landed on the keyframe before. In a video with sparse keyframes, «seek 6» went to 0 s. It is now exact, like the app's timeline. The same for releasing an output's timeline and for Backup mode sync, which kept re-syncing every 1.5 s.
- **`/api/play?output=2&item=3`** with item 3 assigned to Output 1: played it on Output 1 (replacing what was on air) and answered «ok». It now returns a clear error and changes nothing.
- **English texts**: the save window said «Save playlist» and the confirmation «Preset … was saved». They now say «Save show» / «Open show» / «The show … was saved», and the suggested name is «show» instead of «playlist».
- **Log**: the NDI line that was in Portuguese is now in English, like the rest of the log.
