# Beta V0.28 (build v5.38.226)

## Português
Correções de uma segunda ronda de testes no Windows (GTX 1060), já com a V0.27:

- **Black screen** escurece agora a imagem inteira dos outputs com o motor de 2 decks. Antes só escurecia o vídeo: uma contagem, um teleponto ou legendas continuavam visíveis no output, no NDI e na câmara virtual. Um output ligado com o Black screen ativo arranca já preto.
- **Saída NDI mais fluida** no motor de 2 decks: contagens, imagens, teleponto e entradas ao vivo sem PiPs passam a usar a imagem que a placa gráfica já compôs, como nas gravações. Antes eram capturadas ao mpv frame a frame (~90 ms cada numa GTX 1060), o que dava só 9 a 14 imagens novas por segundo. Os ficheiros de vídeo locais sem PiPs continuam a usar a descodificação própria com ffmpeg.

Confirmado nesta ronda (V0.27): `/api/play` retoma um output em pausa, os pedidos impossíveis dão erro, as contagens mostram os tempos na API, os pedidos vindos de outros sites são bloqueados, o botão ▶ aparece certo com o output parado e a atualização automática arranca a app só uma vez.

## English
Fixes from a second test round on Windows (GTX 1060), already on V0.27:

- **Black screen** now darkens the whole picture of outputs on the 2-deck engine. Before, it only darkened the video: a countdown, a teleprompter or subtitles stayed visible on the output, on NDI and on the virtual camera. An output turned on while Black screen is active starts black.
- **Smoother NDI output** on the 2-deck engine: countdowns, images, the teleprompter and live inputs without PiPs now use the picture the graphics card has already composed, as recordings do. Before, they were captured from mpv frame by frame (~90 ms each on a GTX 1060), which gave only 9 to 14 new pictures a second. Local video files without PiPs keep their own ffmpeg decoding.

Confirmed in this round (V0.27): `/api/play` resumes a paused output, impossible requests return errors, countdowns show their times in the API, requests from other sites are blocked, the ▶ button is right on a stopped output and the automatic update starts the app only once.
