# Beta V0.48 (build v5.38.246)

## Português
**MMP - Virtual Camera como entrada**
- **Output a preto ao pôr a câmara MMP num output**: nesse caminho (a câmara aberta diretamente pelo output, sem ffmpeg), a app pedia sempre 30 fps. A câmara MMP só oferece o tamanho e o ritmo com que o seu output a abriu (por exemplo 1920x1080 a 24 fps), e a abertura falhava. As câmaras da app passam a ser abertas no seu próprio modo.
- **«MMP - Virtual Camera 2» não encontrada**: uma entrada que lê a câmara de um output cuja câmara virtual está desligada liga-a primeiro (o Windows só a lista enquanto está ligada) e abre-a uns segundos depois.
- **Janela de importação**: ao escolher uma câmara MMP, os fps passam a «Automático», em vez dos 30 por defeito que a câmara recusava.

## English
**MMP - Virtual Camera as an input**
- **Black output when putting the MMP camera on an output**: on that path (the camera opened straight by the output, without ffmpeg), the app always asked for 30 fps. The MMP camera only offers the size and rate its output opened it with (e.g. 1920x1080 at 24 fps), and opening failed. The app's cameras are now opened in their own mode.
- **«MMP - Virtual Camera 2» not found**: an input reading the camera of an output whose virtual camera is off switches it on first (Windows only lists it while it is on) and opens it a few seconds later.
- **Import window**: picking an MMP camera sets the fps to «Automatic» instead of the default 30, which the camera refused.
