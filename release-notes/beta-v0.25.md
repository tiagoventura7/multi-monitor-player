# Beta V0.25 (build v5.38.223)

## Português
**Câmara FaceTime HD (Mac)**
- A câmara do Mac deixa de ser codificada em H.264 e enviada por UDP local (perdas de pacotes = imagem com falhas e blocos). Agora o ffmpeg lê a câmara como imagens raw, partilhadas com todas as janelas por TCP local — o mesmo método das câmaras no Windows (Media Foundation). Escolhe um modo que a câmara suporta (1280x720 quando existe) e, se falhar, tenta outros. Erros ficam no player.log.

**MMP - Virtual Camera no macOS 14+ (Sonoma, Sequoia)**
- O macOS 14+ já não carrega câmaras virtuais do tipo antigo (DAL) e uma câmara moderna exige uma app assinada pela Apple. Nesses Macs a caixa «MMP - Virtual Camera» passa a ligar a saída NDI do output e a abrir o «NDI Virtual Input» (NDI Tools, gratuito), que o transforma em câmara para o Zoom / Teams / Meet. Se não estiver instalado, a app explica e abre a página de download.
- O «Sobre › Instalar» deixa de tentar instalar a câmara antiga nesses Macs (era o erro «macOS 14 or later no longer loads…»).

**ISF**
- Não consegui reproduzir aqui o erro ao mudar a taxa de frames / resolução (a imagem volta sempre). Os erros das fontes ISF / câmara e os streams que terminam com erro passam a ficar no player.log, para identificar a causa.

## English
**FaceTime HD camera (Mac)**
- The Mac camera is no longer H.264-encoded and sent over local UDP (lost packets = glitchy, blocky picture). ffmpeg now reads it as raw pictures shared with every window over local TCP — the same method as cameras on Windows (Media Foundation). A mode the camera supports is chosen (1280x720 when available), other ways are tried on failure, errors go to player.log.

**MMP - Virtual Camera on macOS 14+ (Sonoma, Sequoia)**
- macOS 14+ no longer loads old-style (DAL) virtual cameras and a modern camera needs an Apple-signed app. On those Macs the «MMP - Virtual Camera» box now turns on the output's NDI output and opens «NDI Virtual Input» (NDI Tools, free), which turns it into a camera for Zoom / Teams / Meet. If it isn't installed, the app explains and opens the download page.
- About › Install no longer tries to install the old camera on those Macs (the «macOS 14 or later no longer loads…» error).

**ISF**
- The error when changing frame rate / resolution could not be reproduced here (the picture always comes back). ISF / camera source errors and streams ending with an error are now written to player.log to find the cause.
