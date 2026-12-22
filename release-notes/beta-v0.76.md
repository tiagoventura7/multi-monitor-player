# Beta V0.76 (build v5.38.274)

## Português

**Interface clássica**
- **Output preto ao dar Play** (Countdown, Teleponto, ISF, Slideshow…): um quadro preto ficava por cima do monitor do output e tapava a imagem toda ou uma faixa larga. Era uma imagem antiga, lida no instante antes de o monitor passar a ser desenhado por OpenGL. Corrigido.
- **Countdown num output com resolução larga** (ex.: 3480x1080): o anel deixa de ficar esticado numa elipse. O countdown mantém a sua forma, ao centro.

**As duas interfaces**
- **Window Capture com menos atraso:** uma janela que nada tapa é copiada diretamente do ecrã, com o que está a mostrar nesse instante. Uma janela tapada continua a ser lida como antes.
- **Inputs em direto sem acumular atraso:** as capturas de ecrã e de janela, os ISF, as câmaras e as cenas do Countdown deixam de acumular imagens à espera (havia até 2-3 imagens atrasadas).
- **Browser com menos atraso:** o leitor deixa de fazer buffer à entrada do Browser (cache, leitura antecipada, análise longa).

**Código-fonte**
- O código-fonte deixou de ser público. Este repositório fica com as releases, a página e o README.

## English

**Classic interface**
- **Black output on Play** (Countdown, Teleprompter, ISF, Slideshow…): a black picture stayed over the output's monitor and covered the whole picture or a wide band of it. It was an old picture, read back in the moment before the monitor started being drawn by OpenGL. Fixed.
- **Countdown on a wide output resolution** (e.g. 3480x1080): the ring is no longer stretched into an ellipse. The countdown keeps its shape, centred.

**Both interfaces**
- **Less delay on Window Capture:** a window that nothing covers is copied straight from the screen, with what it shows right now. A covered window is still read as before.
- **Live inputs no longer build up delay:** screen and window captures, ISF, cameras and Countdown scenes no longer queue pictures (up to 2-3 late pictures were waiting).
- **Less delay on Browser inputs:** the player no longer buffers the Browser input (cache, read-ahead, long probing).

**Source code**
- The source code is no longer public. This repository keeps the releases, the landing page and the README.
