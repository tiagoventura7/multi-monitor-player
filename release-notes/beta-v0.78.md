# Beta V0.78 (build v5.38.276)

## Português

**As duas interfaces**
- **Aspecto:** a opção «Fill» passa a 9 opções, conforme o lado da imagem que fica visível: Fill from Top, Top-Left, Top-Right, Center, Center-Left, Center-Right, Bottom, Bottom-Left e Bottom-Right. Os shows antigos com «Fill» abrem como «Fill from Center».
- **Sincronização Vertical** nos outputs, por baixo do «Filtro de redimensionamento». Ligada (o normal): cada imagem espera pelo refrescamento do ecrã, sem cortes. Desligada: a imagem aparece logo, com menos atraso, mas pode cortar. Fica guardada no show.

**Interface Qt6**
- **Outputs fluidos:** a janela de cada ecrã e a janela maior passam a ser desenhadas num processo próprio, como na interface clássica. A interface deixa de esperar pelos ecrãs, por isso os outputs, a janela maior, os monitores e o scroll das janelas (ex.: opções do countdown) deixam de engasgar uns aos outros.
- **Saída NDI, MMP Virtual Camera e gravação:** cada imagem é lida logo que o vídeo a mostra, e não num ritmo próprio que repetia imagens.
- **Pré-visualização:** o monitor de preview (vista Detalhes e Preview/Program) mostra o item parado, como na interface clássica, em vez de começar a reproduzi-lo.
- **Clicar numa área vazia da lista** tira a seleção e pára e limpa a pré-visualização.
- **Waveform** na barra de tempo dos outputs, como na interface clássica.
- **Qualidade do YouTube:** mudar a qualidade continua o vídeo no mesmo ponto (e em pausa, se estava em pausa), em vez de recomeçar.

## English

**Both interfaces**
- **Aspect:** «Fill» becomes 9 options, by the side of the picture that stays visible: Fill from Top, Top-Left, Top-Right, Center, Center-Left, Center-Right, Bottom, Bottom-Left and Bottom-Right. Old shows with «Fill» open as «Fill from Center».
- **Vertical Sync** on the outputs, under «Resize filter». On (the usual): each picture waits for the screen's refresh, no tearing. Off: the picture is shown at once, with less delay, but it may tear. Saved in the show.

**Qt6 interface**
- **Smooth outputs:** each screen window and the bigger window are now drawn on a thread of their own, as in the classic interface. The interface no longer waits for the screens, so the outputs, the bigger window, the monitors and the scrolling of windows (e.g. countdown options) no longer make one another stutter.
- **NDI output, MMP Virtual Camera and recording:** each picture is read as soon as the video shows it, not at a pace of its own that repeated pictures.
- **Preview:** the preview monitor (Details and Preview/Program views) shows the item stopped, as in the classic interface, instead of starting to play it.
- **Clicking an empty part of the list** clears the selection and stops and empties the preview.
- **Waveform** on the outputs' time bar, as in the classic interface.
- **YouTube quality:** changing the quality goes on from the same point (and paused, if it was paused) instead of starting again.
