# Beta V0.63 — Qt6: Rede (fase 11) / Qt6: Network (phase 11)

## PT
Interface Qt6 (beta, `--qt` ou atalho «Multi-Monitor Player (Qt6 beta)»):
- **Servidor web** (clicar em «Web» na barra de cima): a app num browser da rede (telemóvel, tablet, outro PC) — outputs com imagem ao vivo (MJPEG), lista, comandos, e a janela **DMX** completa. Mesma porta, chave, placa de rede e nome .local (mDNS) da interface clássica; indicador «● Web (n)» com os dispositivos ligados.
- **Sincronização Main / Backup** (botão «Sincronizar»): o Main envia o show e os ficheiros; o Backup segue a reprodução (item, posição, pausa, volume, silenciar, ecrã preto, bloqueio do teclado, aleatório) e assume como Main se o Main deixar de responder. Compatível entre as duas interfaces.
- **API / Companion**: novos comandos `action`, `pip`, `ndi`, `rec`, `vcam`; o estado indica gravação, NDI, câmara virtual, PiPs e o nível VU reais.
- Automações: corrigidas as ações de gravação e NDI.

## EN
Qt6 interface (beta):
- **Web server** (click «Web» in the top bar): the app in a browser on the network — outputs with live picture (MJPEG), list, commands and the full **DMX** window. Same port, key, network card and .local name (mDNS) as the classic interface; «● Web (n)» indicator.
- **Main / Backup synchronisation** («Sync» button): the Main sends the show and the files; the Backup follows playback and takes over if the Main stops answering. Works between both interfaces.
- **API / Companion**: new `action`, `pip`, `ndi`, `rec`, `vcam` commands; state reports real recording, NDI, virtual camera, PiPs and VU.
- Automations: recording and NDI actions fixed.
