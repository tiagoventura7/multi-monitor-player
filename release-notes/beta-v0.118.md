# Beta V0.118

## Português

**Gravações sem imagens repetidas**
- A gravação (e também o NDI de saída e a câmara virtual) passou a copiar cada imagem nova do output no momento em que ela existe. Antes copiava ao ritmo de um relógio próprio de 30 imagens por segundo, separado do vídeo: os dois relógios, com alguns ms de diferença, faziam com que a mesma imagem fosse copiada duas vezes e a seguinte se perdesse. No vídeo de teste eram cerca de 5 imagens repetidas por segundo, sem o mpv ter perdido nenhuma.
- A gravação tem agora uma pequena reserva de 2 imagens, que absorve as variações de tempo do computador. O som é atrasado na mesma medida, para continuar sincronizado com a imagem.

**Input NDI direto, com a menor latência possível**
- O input NDI deixou de passar pelo ffmpeg. Antes: NDI → ffmpeg (codificação x264) → MPEG-TS por UDP → mpv (descodificação). A 1080p60 o codificador não acompanhava a fonte, a ligação caía a cada ~10 s e a imagem não aparecia.
- Agora as imagens do NDI, no formato da própria fonte (UYVY, ou BGRA quando há transparência), seguem diretamente da memória da app para o player: sem codificar, sem descodificar, sem rede local e sem fila. O mpv mostra sempre a imagem mais recente.
- O som do NDI segue pelo mesmo caminho, alguns ms atrás da fonte e com correção automática do desvio de relógio.
- Nos computadores sem a biblioteca nativa (Linux), a imagem segue por uma ligação TCP local, também sem codificação (nesse caso sem som).
- Para voltar ao caminho antigo: variável de ambiente PLAYER_NDI_FFMPEG=1.

- Nas duas interfaces.

## English

**Recordings without repeated pictures**
- The recording (and also the NDI output and the virtual camera) now copies each new picture of the output the moment it exists. Before, it copied on a 30 fps clock of its own, separate from the video: the two clocks, a few ms apart, made the same picture get copied twice and the next one get lost. In the test video that was about 5 repeated pictures a second, with mpv having lost none.
- The recording now has a small 2-picture buffer that absorbs the computer's timing variations. The sound is delayed by the same amount, so it stays in sync with the picture.

**Direct NDI input, with the lowest possible latency**
- The NDI input no longer goes through ffmpeg. Before: NDI → ffmpeg (x264 encode) → MPEG-TS over UDP → mpv (decode). At 1080p60 the encoder could not keep up with the source, the connection dropped every ~10 s and the picture did not show.
- Now the NDI pictures, in the source's own format (UYVY, or BGRA when there is transparency), go straight from the app's memory to the player: no encoding, no decoding, no local network and no queue. mpv always shows the newest picture.
- The NDI sound takes the same path, a few ms behind the source, with automatic clock-drift correction.
- On computers without the native library (Linux), the picture goes over a local TCP connection, also without encoding (without sound in that case).
- To go back to the old path: environment variable PLAYER_NDI_FFMPEG=1.

- In both interfaces.
