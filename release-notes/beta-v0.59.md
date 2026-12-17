# Beta V0.59 (build v5.38.257)

## Português
**Interface Qt6 — fase 7: as saídas de cada output (NDI, gravação, câmara virtual)**
- **Imagem final do output lida da placa gráfica** ("Output Tap"): a saída NDI, a gravação e a câmara virtual recebem exatamente o que o ecrã do output mostra — PiPs (com cortes e rotação), contagem decrescente, transições, Transformação da saída, padrão de teste e Ecrã preto. A leitura é assíncrona (dois buffers de píxeis), por isso a interface não fica à espera da placa, e só trabalha enquanto alguma saída está ligada. Uma imagem que não mudou não é lida outra vez.
- **Saída NDI**: a caixa liga / desliga e «Saída NDI…» abre a janela da clássica (nome da fonte e como é vista na rede, grupos, formato, cor, Low latency, qualidade 1 · 1/2 · 1/4, o que está a ser enviado agora). Usa o mesmo motor de envio NDI da clássica.
- **Gravar**: a janela da clássica (formato, bitrates, pasta, codificador por hardware ou processador, preset, som pré / pós-efeitos), com o som do output; o botão mostra «⏺ REC 0:00:12» a piscar; ao parar o ficheiro é guardado e a app pergunta se abre a pasta. Ao fechar a app ou remover o output a gravação é guardada.
- **MMP - Câmara virtual**: liga / desliga com a caixa, o lápis muda o nome da câmara; no Windows a app compila / instala a câmara própria como na clássica; no macOS 14+ usa a saída NDI + NDI Virtual Input.
- **Resolução e Imagens/s** dos outputs passam a funcionar (definem o tamanho e o ritmo da saída NDI, da gravação e da câmara) e ficam no show.
- Os atalhos de cada output para NDI, gravação e câmara virtual já funcionam.
- A saída NDI e a câmara virtual que estavam ligadas no show voltam a ligar-se ao abri-lo.

## English
**Qt6 interface — phase 7: each output's sends (NDI, recording, virtual camera)**
- **The output's finished picture read from the graphics card** ("Output Tap"): the NDI output, the recording and the virtual camera get exactly what the output's screen shows — PiPs (with cut and rotation), countdown, transitions, Output Transform, test pattern and Blackout. It is read asynchronously (two pixel buffers), so the interface never waits for the card, and it only works while a send is on. A picture that did not change is not read again.
- **NDI output**: the checkbox turns it on / off and «NDI output…» opens the classic window (source name and how it is seen on the network, groups, format, colour, Low latency, quality 1 · 1/2 · 1/4, what is being sent now). It uses the classic interface's NDI sending engine.
- **Record**: the classic window (format, bitrates, folder, hardware or processor encoder, preset, pre / post-effects sound), with the output's sound; the button shows a blinking «⏺ REC 0:00:12»; when stopped the file is saved and the app offers to open the folder. Closing the app or removing the output saves the recording.
- **MMP - Virtual Camera**: on / off with the checkbox, the pencil renames the camera; on Windows the app builds / installs its own camera as in the classic interface; on macOS 14+ it uses the NDI output + NDI Virtual Input.
- The outputs' **Resolution and Frames/s** now work (they set the size and rate of the NDI output, the recording and the camera) and are saved in the show.
- Each output's shortcuts for NDI, recording and virtual camera now work.
- An NDI output and virtual camera that were on in the show turn on again when it opens.
