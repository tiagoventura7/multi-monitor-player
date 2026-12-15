# Beta V0.40 (build v5.38.238)

## Português
**Correções**
- **Split output exatamente igual ao output de origem**: o split deixa de ter um leitor próprio a tentar acompanhar a origem. Passa a mostrar a própria imagem que o motor de 2 decks desenha para o output de origem, na pré-visualização da app e no ecrã. Fica sem atraso e sempre sincronizado, frame a frame. (Sem o motor de 2 decks, usa-se o modo anterior, sincronizado de 200 em 200 ms.)
- **Remover o split**: quando se escolhe «Sem Split», o output deixa de replicar a origem. Para, limpa a imagem e volta a «Monitor de saída».
- **Espaço entre «Adicionar Output» e «Identificar Ecrãs»**: os botões passam a ficar lado a lado, cada um com a sua largura, e passam para uma linha nova quando a janela é estreita. Nas vistas Preview/Program e Detalhes / Miniaturas / Ícones já não se escondem botões.
- **Preview/Program: mudar o output do Program** fica mais rápido. A app só redesenha os dois monitores que mudaram, em vez de todos.
- **Miniaturas pretas dos vídeos**: a miniatura deixa de ser tirada do segundo 0. A app experimenta 10 %, 25 % e 50 % do vídeo, escolhe a imagem mais representativa de cada zona e fica com a primeira que não seja escura. Os vídeos que começam com fade a partir do preto já não aparecem pretos.
- **Countdown e ISF sem miniatura** nas vistas Layers e Presets: o countdown passa a mostrar o anel com o tempo, e o ISF um fundo colorido com «ISF» e o nome do efeito.

**Novidades**
- **Vista Presets**: os indicadores de recursos (CPU · GPU · RAM · Rede · Disco) aparecem também por baixo de «Guardar lista…» e «Importar lista…».
- **Indicadores de recursos centrados**, e passam para duas linhas se não couberem.
- **«Opções da videochamada»** nas vistas Detalhes, Miniaturas, Ícones e Camadas (antes só existia nas vistas Preview/Program e Presets).
- **Vista Preview/Program**: a lista «Bits» (8 / 10 bits) aparece nas opções de cada output, a seguir à Resolução, como nas outras vistas.
- **Importar do YouTube**: sai o botão «Procurar no YouTube». Basta colar o link do vídeo ou do direto.
- **Windows: instalador e Portable**:
  - O zip de sempre passa a chamar-se `Multi-Monitor-Player-Portable-…-windows-x64.zip`: basta descompactar e abrir, sem instalação.
  - Novo `…-windows-x64-installer.zip`, que contém um instalador (`…-setup.exe`) em português e inglês. Instala em Programas (ou só para o utilizador), cria o atalho no menu Iniciar, opcionalmente no ambiente de trabalho, e acrescenta o desinstalador nas Definições do Windows.
  - «Atualizar app» funciona nas duas versões. As definições ficam na pasta do utilizador e mantêm-se ao desinstalar.

## English
**Fixes**
- **Split output exactly like its source output**: the split no longer runs a player of its own trying to keep up with the source. It now shows the very picture the 2-deck engine draws for the source output, both in the app's preview and on the screen. There is no delay and it stays in sync, frame by frame. (Without the 2-deck engine the previous mode is used, synchronised every 200 ms.)
- **Removing the split**: choosing «No Split» stops the output replicating the source. It stops, clears the picture and goes back to «Output monitor».
- **Gap between «Add Output» and «Identify Screens»**: the buttons now sit side by side, each at its own width, and wrap onto a new line when the window is narrow. No buttons are hidden in the Preview/Program and Details / Thumbnails / Icons views any more.
- **Preview/Program: changing the Program output** is faster. The app only redraws the two monitors that changed instead of all of them.
- **Black video thumbnails**: the thumbnail is no longer taken at second 0. The app tries 10 %, 25 % and 50 % of the video, picks the most representative picture around each point and keeps the first that is not dark. Videos that fade in from black no longer show black.
- **Countdown and ISF had no thumbnail** in the Layers and Presets views: the countdown now shows its ring with the time, and the ISF a coloured field with «ISF» and the effect's name.

**New**
- **Presets view**: the resource indicators (CPU · GPU · RAM · Network · Disk) also appear under «Save list…» and «Import list…».
- **Resource indicators centred**, and they wrap onto two lines when they don't fit.
- **«Videocall options»** in the Details, Thumbnails, Icons and Layers views (it was only in the Preview/Program and Presets views).
- **Preview/Program view**: the «Bits» list (8 / 10 bits) appears in each output's options, after Resolution, as in the other views.
- **YouTube import**: the «Browse YouTube» button is gone. Just paste the link to the video or live stream.
- **Windows: installer and Portable**:
  - The usual zip is now named `Multi-Monitor-Player-Portable-…-windows-x64.zip`: unzip and run, no installation.
  - New `…-windows-x64-installer.zip`, with an installer (`…-setup.exe`) in Portuguese and English. It installs to Program Files (or for the current user only), creates a Start menu shortcut and an optional desktop shortcut, and adds the uninstaller to Windows Settings.
  - «Update app» works in both. Settings live in the user folder and are kept when uninstalling.
