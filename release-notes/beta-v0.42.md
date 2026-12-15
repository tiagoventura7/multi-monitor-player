# Beta V0.42 (build v5.38.240)

## Português
**Interface mais rápida**
- **Abrir a videochamada bloqueava a janela 8–11 s** na versão instalada: as bibliotecas pesadas (WebRTC, PyAV/FFmpeg, criptografia, OpenCV) eram carregadas pela primeira vez no processo da interface, e o Windows Defender verifica cada DLL da pasta de instalação. Passam a ser carregadas em segundo plano poucos segundos depois do arranque: a videochamada, as capturas e as outras janelas que as usam abrem sem bloquear a app.
- **Medidor de lentidão da interface** (no log `player_logs\player.log`): quando a janela se atrasa mais de 0,15 s, a app regista a cada 30 s quantas pausas houve, a mais longa e em que funções foi gasto o tempo («UI slow: …»). Serve para encontrar e corrigir as próximas lentidões com dados reais.

## English
**Faster interface**
- **Opening the video-call froze the window for 8–11 s** in the installed version: the heavy libraries (WebRTC, PyAV/FFmpeg, cryptography, OpenCV) were loaded for the first time on the interface's thread, and Windows Defender checks each DLL of the installation folder. They are now loaded in the background a few seconds after the start: the video-call, captures and the other windows that use them open without blocking the app.
- **Interface slowness meter** (in the log `player_logs\player.log`): when the window is more than 0.15 s late, every 30 s the app logs how many pauses there were, the longest one and in which functions the time went («UI slow: …»). It is there to find and fix the next slowdowns with real data.
