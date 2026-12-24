# Beta V0.91

## Português

**Mute e Listen**
- «Silenciar» passa para baixo do VU meter.
- Nova checkbox «Listen» ao lado, sempre ligada quando a app abre. Desligada, o som do output deixa só de se ouvir no computador: continua na gravação, no NDI, no live stream, no microfone virtual e no ST 2110, e o VU meter continua a mexer.

**Gravação**
- Nova lista «Conteúdo»: Vídeo + Áudio, Áudio Only ou Vídeo Only.
- Áudio Only grava em WAV (24-bit), MP3, AAC (.m4a) ou FLAC, e não precisa de resolução nem de frames por segundo escolhidos no output.
- Vídeo Only grava sem faixa de áudio.
- Mac: a gravação em MP3 passa a funcionar (faltava o codificador no ffmpeg incluído na app).

**Dispositivos de áudio com baixa latência**
- O som do dispositivo passa diretamente da memória da app para o leitor, sem codificação nem rede local. No nosso teste em Linux, o atraso desceu de cerca de 720 ms para cerca de 90 ms. No Mac e no Windows o valor depende do dispositivo e do buffer escolhido.

**Câmara no Mac**
- Como item da lista, a câmara abre da mesma forma que na videochamada: 720p e com a cadência que a própria câmara escolhe, exceto se definires outro tamanho ou fps.
- Abre uma só vez: o output, o monitor e a pré-visualização partilham a mesma sessão. Antes podiam abri-la até três vezes e disputavam o modo da câmara.

## English

**Mute and Listen**
- «Mute» moves below the VU meter.
- New «Listen» checkbox beside it, always on when the app opens. When off, the output's sound is only not heard on the computer: it goes on in the recording, NDI, live stream, virtual microphone and ST 2110, and the VU meter keeps moving.

**Recording**
- New «Content» list: Video + Audio, Audio Only or Video Only.
- Audio Only records to WAV (24-bit), MP3, AAC (.m4a) or FLAC, and needs no resolution or frame rate chosen on the output.
- Video Only records with no audio track.
- Mac: recording to MP3 now works (the encoder was missing from the ffmpeg that comes with the app).

**Low-latency audio devices**
- The device's sound goes straight from the app's memory to the player, with no encoding and no local network. In our test on Linux the delay went from about 720 ms to about 90 ms. On the Mac and on Windows it depends on the device and on the buffer chosen.

**Camera on the Mac**
- As a list item, the camera opens the same way as in the video call: 720p at the rate the camera itself chooses, unless you set another size or fps.
- It opens only once: the output, the monitor and the preview share the same session. They could open it up to three times before and fought over the camera's mode.
