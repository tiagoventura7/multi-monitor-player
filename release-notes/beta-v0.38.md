# Beta V0.38 (build v5.38.236)

## Português
Testado no Windows (GTX 1060) com o máximo de funcionalidades ao mesmo tempo: 4 outputs — vídeo em Loop + PiP + gravação 720p + Crossfade + NDI + câmara virtual + áudio virtual + Statistics no Output 1; vídeo em Loop + NDI + câmara virtual + áudio virtual + Statistics no Output 2; contagem + NDI no Output 3; captura de ecrã + NDI no Output 4 — e, por cima, Black screen, volume, mute, pausa, seek, PiP e contagem pela API. Os comandos responderam em 7–226 ms (o estado da API em 5–12 ms), a gravação guardou ~128 s sem falhas, a NDI não perdeu imagens e o CPU ficou nos 25 % e o GPU nos 34 %. Confirmado da V0.37: a app volta a abrir logo depois de fechada, mesmo com tudo a correr.

**Correções**
- **Alterações perdidas ao fechar**: fechar a janela saía logo, mesmo com o espetáculo alterado e por guardar (outputs, itens, definições). Agora pergunta: Sim (guarda) / Não (fecha sem guardar) / Cancelar (a app fica aberta). O mesmo com Cmd+Q no Mac.
- **Câmara virtual ligada antes de o output tocar**: esperava 60 s e desligava-se sozinha, avisando só no log. Agora fica à espera enquanto estiver ligada, começa assim que o output reproduz alguma coisa e a barra de estado diz que está à espera.
- **NDI com muita carga**: com 4 outputs, gravação e câmaras, o leitor da NDI às vezes chegava tarde e uma imagem do compositor era substituída antes de ser enviada (260–290 imagens novas em cada 10 s, em vez de 300). Passa a verificar com o dobro da frequência, e essas imagens saltadas passam a contar como perdidas no log.
- **Log mais limpo**: «a enviar preto» passa a ser registado só quando começa (era a cada 10 s, por output), e as estatísticas da NDI sem problemas passam a uma linha por minuto (com 4 outputs eram ~1400 linhas por hora).

## English
Tested on Windows (GTX 1060) with as many features at once as possible: 4 outputs — looped video + PiP + 720p recording + Crossfade + NDI + virtual camera + virtual audio + Statistics on Output 1; looped video + NDI + virtual camera + virtual audio + Statistics on Output 2; countdown + NDI on Output 3; screen capture + NDI on Output 4 — plus Black screen, volume, mute, pause, seek, PiP and countdown from the API on top. Commands answered in 7–226 ms (API state in 5–12 ms), the recording saved ~128 s cleanly, NDI lost no pictures, and CPU stayed at 25 % and GPU at 34 %. Confirmed from V0.37: the app opens again right after being closed, even with everything running.

**Fixes**
- **Changes lost on closing**: closing the window quit at once, even with the show changed and not saved (outputs, items, settings). It now asks: Yes (save) / No (close without saving) / Cancel (the app stays open). The same for Cmd+Q on the Mac.
- **Virtual camera turned on before the output plays**: it waited 60 s and switched itself off, saying so only in the log. It now waits as long as it is on, starts as soon as the output plays something, and the status bar says it is waiting.
- **NDI under heavy load**: with 4 outputs, a recording and cameras, the NDI reader was sometimes late and a compositor picture was replaced before it was sent (260–290 new pictures every 10 s instead of 300). It now checks twice as often, and those skipped pictures are counted as lost in the log.
- **Cleaner log**: «sending black» is logged only when it starts (it was every 10 s per output), and NDI statistics with no problems are logged once a minute (with 4 outputs it was ~1400 lines an hour).
