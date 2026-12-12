## Novidades da Beta V0.19

**Atualizações**
- Corrigido «a app fechou e não atualizou» (Windows): o script de instalação esperava com «timeout», que não funciona sem consola — a espera de 10 minutos passava num instante e nada era copiado. Agora espera com «ping»; o que o script fez fica no player.log da arranque seguinte («update script: …»).
- Nova checkbox **«Procurar atualizações (Search Updates)»** no Sobre: desligada, a app deixa de procurar sozinha e o botão Sobre não pisca.
- O botão **Sobre** pisca só com a cor (vermelho / normal), sempre do mesmo tamanho: a barra deixou de se reajustar.

**Gravação**
- Os primeiros segundos já não ficam sem vídeo: o ffmpeg «analisava» a entrada de som durante 1 – 4 s antes de ler a primeira imagem; agora abre as entradas sem análise (0,06 s nos testes). Se ainda houver atraso, o som anterior à primeira imagem é cortado — o ficheiro começa sempre com imagem.

## What's new in Beta V0.19

**Updates**
- Fixed «the app closed and did not update» (Windows): the install script waited with «timeout», which does not work without a console — the 10-minute wait went by in a blink and nothing was copied. It now waits with «ping»; what the script did goes into the next start's player.log («update script: …»).
- New **«Search Updates»** checkbox in About: off, the app stops looking by itself and the About button does not blink.
- The **About** button blinks with its colour only (red / normal), always the same size: the bar no longer re-arranges itself.

**Recording**
- The first seconds no longer have no picture: ffmpeg «analysed» the sound input for 1 – 4 s before reading the first picture; inputs now open without analysis (0.06 s in the tests). If there is still a delay, the sound before the first picture is cut — the file always starts with a picture.
