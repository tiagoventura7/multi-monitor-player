## Novidades da Beta V0.18

**Gravação**
- Corrigido «começa atrasada e depois acelera»: o codificador (NVENC sobretudo) demora ~1 s a começar a ler as imagens, e o vídeo ficava esse tempo à frente do som e encolhido. Agora cada imagem leva a hora a que chega e o ficheiro é feito a ritmo constante a partir disso; o atraso do arranque é medido e o vídeo é reposto no sítio quando o ficheiro é fechado (o log diz quanto). As imagens vão para o codificador em YUV 4:2:0 (2,7 × menos dados que antes, a 60 fps).

**Triggers**
- Novo **Quando: Countdown** — estados «chega ao minuto» (valor: minutos, ex. 5, ou mm:ss, ex. 4:30), «chega a zero», «começa a contar» e «em pausa».
- Nova ação **PiP: mudar estado**, com **Fullscreen** e **Manual** no Alvo para cada PiP de cada output.

**Countdown**
- Enquanto um countdown está no output, os tempos por baixo do monitor (posição / duração / restante) deixam de aparecer.

## What's new in Beta V0.18

**Recording**
- Fixed «starts late, then speeds up»: the encoder (NVENC above all) takes ~1 s to start reading the pictures, and the video was that much ahead of the sound and squeezed. Now every picture carries the time it arrives and the file is made at a constant rate from that; the start-up delay is measured and the video is put back in place when the file is closed (the log says by how much). Pictures go to the encoder as YUV 4:2:0 (2.7 × less data than before, at 60 fps).

**Triggers**
- New **When: Countdown** — states «reaches the minute» (value: minutes, e.g. 5, or mm:ss, e.g. 4:30), «reaches zero», «starts counting» and «paused».
- New action **PiP: change state**, with **Fullscreen** and **Manual** in the Target for each PiP of each output.

**Countdown**
- While a countdown is on the output, the times under the monitor (position / length / remaining) are no longer shown.
