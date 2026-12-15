# Beta V0.34 (build v5.38.232)

## Português
Testado no Windows (GTX 1060) com vídeos reais (1080p, H.264 + som): importar uma pasta, sequência com Next e Crossfade de 1 s, Loop, marca In, PiP com vídeo por cima de vídeo e gravação de um output. Tudo funcionou: o crossfade começa 1 s antes do fim, o Loop tem prioridade sobre o Next, o In arranca no ponto certo em menos de 0,6 s e a gravação guardou o MP4 sem falhas.

**Novidades e correções**
- **Janela About**: parte do conteúdo (e o botão OK) ficava fora da janela. Passa a ter scroll vertical (também com a roda do rato) e um tamanho inicial maior; o OK fica sempre visível em baixo.
- **API / Companion — erros reais**: os comandos respondiam sempre «ok», mesmo quando falhavam (por exemplo, gravar um output com Resolução e FPS em «Original»). A resposta passa a esperar pelo comando (até 2,5 s) e devolve `{"ok": false, "error": …}` com o motivo.
- **Parar uma gravação pelo Companion, por um trigger ou ao remover / fechar um output**: deixa de abrir a caixa «Gravação guardada… Abrir a pasta?» no ecrã do operador a meio de um espetáculo. A barra de estado indica onde ficou o ficheiro.
- **«Abrir a pasta?» no Mac e no Linux**: responder «Sim» não fazia nada. Passa a abrir a pasta da gravação.
- **Log**: deixa de registar como erro do VU meter a fração de segundo em que um ficheiro está a abrir; só regista se o medidor falhar de forma contínua.

## English
Tested on Windows (GTX 1060) with real videos (1080p, H.264 + sound): importing a folder, a Next sequence with a 1 s Crossfade, Loop, an In mark, PiP with video over video and recording an output. Everything worked: the crossfade starts 1 s before the end, Loop wins over Next, the In mark starts at the right point in under 0.6 s and the recording saved the MP4 without errors.

**New and fixed**
- **About window**: part of its content (and the OK button) was outside the window. It now has a vertical scroll bar (mouse wheel too) and a larger starting size; OK always stays visible at the bottom.
- **API / Companion — real errors**: commands always answered «ok», even when they failed (for example, recording an output whose Resolution and FPS are «Original»). The answer now waits for the command (up to 2.5 s) and returns `{"ok": false, "error": …}` with the reason.
- **Stopping a recording from Companion, a trigger or by removing / closing an output**: no longer opens the «Recording saved… Open the folder?» box on the operator's screen in the middle of a show. The status bar says where the file went.
- **«Open the folder?» on Mac and Linux**: answering «Yes» did nothing. It now opens the recording's folder.
- **Log**: the split second while a file opens is no longer logged as a VU meter error; only a meter that keeps failing is.
