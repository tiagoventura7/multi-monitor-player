# Beta V0.46 (build v5.38.244)

## Português
**Split Output**
- **Ligado logo**: um split guardado num show ficava só como definição até carregar em «Ligar», sem imagem. Passa a ligar-se sozinho ao abrir o show e, se o output tiver um ecrã escolhido, aparece logo nesse ecrã.
- **Cópia exata mais robusta**: o monitor do split usa a mesma moldura que os monitores dos outros outputs. Se o Windows não criar a janela OpenGL da cópia exata, isso fica registado no log e o split passa a tocar no seu próprio player, sincronizado com a origem (em vez de ficar sem imagem e sem aviso).

**MMP - Virtual Camera como entrada**
- **Pré-visualização com erro do Media Foundation e output a preto**: as câmaras da app são filtros DirectShow, que o Media Foundation do Windows 10 não abre. Passam a ser lidas pelo ffmpeg (DirectShow).
- **«Could not set video options»**: quando uma câmara recusa o tamanho, os fps ou o formato pedidos (a câmara MMP só oferece o tamanho com que o output a abriu; a «NDI Webcam» também falhava assim), a app volta a abri-la no modo próprio da câmara.

**Recursos**
- **Disco**: além da percentagem, mostra o que todos os discos estão a ler e a escrever: «Disco 9% · R 0.3 · W 314 MB/s».

## English
**Split Output**
- **On at once**: a split saved in a show stayed as a setting only until «Turn On», with no picture. It now turns on by itself when the show opens and, if the output has a screen chosen, shows on that screen at once.
- **Sturdier exact copy**: the split's monitor uses the same frame as the other outputs' monitors. If Windows does not create the exact copy's OpenGL window, the log says so and the split plays on its own player, synchronised with the source (instead of showing nothing, with no notice).

**MMP - Virtual Camera as an input**
- **Media Foundation error in the preview and a black output**: the app's cameras are DirectShow filters, which Windows 10's Media Foundation cannot open. They are now read through ffmpeg (DirectShow).
- **«Could not set video options»**: when a camera refuses the size, frame rate or format asked for (the MMP camera only offers the size its output opened it with; «NDI Webcam» failed the same way), the app opens it again in the camera's own mode.

**Resources**
- **Disk**: besides the percentage, it shows what all the disks read and write: «Disk 9% · R 0.3 · W 314 MB/s».
