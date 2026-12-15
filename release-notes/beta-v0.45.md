# Beta V0.45 (build v5.38.243)

## Português
- **Saídas NDI da app na lista de entradas NDI**: a app escondia de propósito as suas próprias saídas NDI, no menu «Entradas NDI» e na janela de importação NDI. Passam a aparecer como as outras fontes, e um output pode receber a saída NDI de outro (por exemplo, para monitorização). Receber um output nele próprio cria um ciclo de imagem: fica à tua escolha.
- **MMP - Virtual Camera na lista de dispositivos de vídeo**: as câmaras virtuais da app (uma por output: «MMP - Virtual Camera», «MMP - Virtual Camera 2»…) só existem no Windows enquanto a câmara desse output está ligada, para não encherem a lista de câmaras dos outros programas. A janela «Dispositivo de vídeo» passa a mostrá-las sempre. Ao escolher uma que está desligada, a app liga a câmara desse output e, uns segundos depois, lê os modos e mostra a pré-visualização.

## English
- **The app's NDI outputs in the NDI input list**: the app deliberately hid its own NDI outputs, in the «NDI Inputs» menu and in the NDI import window. They are now listed like any other source, and one output can receive another output's NDI (for monitoring, say). Receiving an output on itself makes a picture loop: your choice.
- **MMP - Virtual Camera in the video device list**: the app's virtual cameras (one per output: «MMP - Virtual Camera», «MMP - Virtual Camera 2»…) only exist in Windows while that output's camera is on, so they don't fill other programs' camera lists. The «Video device» window now always lists them. Picking one that is off turns that output's camera on and, a few seconds later, reads its modes and shows the preview.
