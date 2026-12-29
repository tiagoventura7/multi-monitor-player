# Beta V0.119

## Português

**Engasgos ao ativar um PiP (contagem decrescente)**
- O índice das fontes instaladas, usado pelas cenas da contagem, passa a ser criado em segundo plano pouco depois do arranque. Fica guardado em disco e só volta a ser criado quando há fontes novas. Antes era criado no momento em que o primeiro PiP de contagem entrava: centenas de fontes abertas uma a uma bloqueavam a app até 80 ms de cada vez, e o vídeo engasgava até o PiP aparecer.
- As imagens descodificadas pelo processador (descodificação por hardware em modo «copy», contagens, câmaras, NDI) passam a ser enviadas para a placa gráfica de forma assíncrona. Uma contagem 1080p num PiP ocupava cerca de 7 ms de cada imagem de 16 ms a 60 fps.
- Deixou de haver uma espera completa pela placa gráfica (glFinish) sempre que o tamanho de um PiP muda, exceto no macOS.

**Stutters com o NDI de saída ligado**
- A cópia da imagem do output para o NDI, a gravação e a câmara virtual deixou de bloquear a app: o thread que desenha o output já não fica à espera dessa cópia de 8 MB, 60 vezes por segundo.
- A imagem enviada pelo NDI é virada pelo OpenCV, também sem bloquear a app.

**Fonte NDI a preto na janela de importação**
- A pré-visualização segue o caminho novo do input NDI (imagens diretamente da memória da app).

**Waveform muito mais rápida em ficheiros longos**
- Um ficheiro longo é lido por vários ffmpeg em paralelo (até 12, conforme os núcleos do processador), cada um a partir do seu ponto do ficheiro. Ficheiros com mais de 1 hora são lidos com menos amostras por segundo, o que chega para a waveform.
- A waveform fica guardada em disco: da segunda vez aparece logo.

- Nas duas interfaces.

## English

**Stutters when a PiP (countdown) is turned on**
- The installed-font index used by the countdown scenes is now built in the background shortly after start. It is kept on disk and only rebuilt when new fonts are installed. Before, it was built the moment the first countdown PiP came in: hundreds of fonts opened one by one blocked the app for up to 80 ms at a time, and the video stuttered until the PiP showed.
- Pictures decoded by the processor (hardware decoding in «copy» mode, countdowns, cameras, NDI) are now sent to the graphics card asynchronously. A 1080p countdown in a PiP took about 7 ms of every 16 ms frame at 60 fps.
- There is no longer a full wait for the graphics card (glFinish) every time a PiP changes size, except on macOS.

**Stutters with the NDI output on**
- Copying the output's picture for NDI, recording and the virtual camera no longer blocks the app: the thread that draws the output no longer waits for that 8 MB copy, 60 times a second.
- The picture sent over NDI is flipped by OpenCV, also without blocking the app.

**NDI source showing black in the import window**
- The preview uses the new NDI input path (pictures straight from the app's memory).

**Much faster waveform for long files**
- A long file is read by several ffmpeg in parallel (up to 12, depending on the processor's cores), each from its own point in the file. Files longer than 1 hour are read with fewer samples per second, which is enough for the waveform.
- The waveform is kept on disk: the second time it shows at once.

- In both interfaces.
