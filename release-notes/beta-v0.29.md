# Beta V0.29 (build v5.38.227)

## Português
**Contagem decrescente — nova área «Ao Reproduzir»**
- **Reiniciar** (como até agora): cada Play começa a contagem do início.
- **Retomar**: o Play continua a contagem de onde ficou. O Stop e a Pausa do output também pausam a contagem. Uma contagem que já chegou a zero recomeça do início.
- A opção «Iniciar a contagem ao dar Play» passou para esta área. Com ela desligada, as duas opções ficam inativas.

**Mais rápido**
- **API / Companion**: o estado (`/api/state`) é atualizado logo a seguir a cada comando. Antes podia demorar até ~240 ms, e os botões do Companion mostravam o resultado com atraso.
- **Saída NDI**: a imagem vem da placa gráfica já em BGRA, o formato da NDI, sem conversão de cor no processador. Na V0.28 a NDI já tinha passado de ~9 para ~21 imagens novas por segundo (a 25 fps).
- **Arranque**: o resultado do teste dos codificadores da placa (NVENC / AMF / QSV) fica guardado. Já não se repetem 2 a 4 codificações de teste em cada arranque enquanto o ffmpeg e o driver forem os mesmos.

**Correções**
- Ao mudar de idioma, os botões «Light theme / Tema claro» e «View / Vista» passam também a mudar.
- No tema claro, o aviso «Sem outputs» já não fica numa caixa escura.

Confirmado nesta ronda (V0.28): o Black screen escurece a imagem inteira, incluindo a contagem; a NDI está a ~21 de 25 imagens novas por segundo; funcionam o tema, o bloqueio do teclado, o menu de idioma e o × do output.

## English
**Countdown — new «On Play» area**
- **Restart** (as before): every Play starts the count from the beginning.
- **Resume**: Play carries on with the count from where it was. The output's Stop and Pause also pause the count. A count that already reached zero starts again from the beginning.
- «Start counting on Play» moved into this area. With it off, the two options are disabled.

**Faster**
- **API / Companion**: the state (`/api/state`) is updated right after each command. Before it could take up to ~240 ms, and Companion's buttons showed the result late.
- **NDI output**: the picture comes from the graphics card already in BGRA, NDI's own layout, with no colour conversion on the processor. In V0.28 NDI had already gone from ~9 to ~21 new pictures a second (at 25 fps).
- **Start-up**: the result of the graphics card's encoder test (NVENC / AMF / QSV) is kept. 2 to 4 test encodes are no longer repeated at every start while ffmpeg and the driver stay the same.

**Fixes**
- Changing the language now also changes the «Light theme» and «View» buttons.
- In the light theme, the «No outputs» note no longer sits in a dark box.

Confirmed in this round (V0.28): Black screen darkens the whole picture, countdown included; NDI runs at ~21 of 25 new pictures a second; the theme, keyboard lock, language menu and the output's × all work.
