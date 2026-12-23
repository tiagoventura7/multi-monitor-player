# Beta V0.79 (build v5.38.277)

## Português

**Novo input «Output as Input»** (Importar › Captura › Output as Input › Output n)
- Mostra a imagem final de outro output (aspeto, PiPs, transições, Output Transform…), lida dentro da app: sem câmara virtual, sem NDI, sem codificação. Tem cerca de uma imagem de atraso.
- As câmaras da própria app («MMP - Virtual Camera») e as fontes NDI que a app envia deste computador passam a ser lidas da mesma forma. Antes davam a volta pelo driver da câmara virtual ou por uma cópia H.264 em UDP, com um atraso grande e falhas na imagem.

**Dispositivos de vídeo**
- Interface Qt6: as câmaras passam a ser lidas uma só vez pelo Media Foundation e partilhadas por todas as janelas, como na interface clássica, com imagens em bruto e sem codificação.
- Interface clássica: as miniaturas que mostram inputs em direto já não bloqueiam a interface. Antes, cada miniatura copiava e reduzia a imagem completa 5 vezes por segundo, o que travava a app inteira e atrasava os dispositivos e as miniaturas.

**Miniaturas**
- As miniaturas animadas dos vídeos mostram agora 4 segundos seguidos do vídeo, em ciclo, em vez de imagens espalhadas pelo vídeo que pareciam saltos aleatórios.
- Um item em reprodução mostra a imagem do seu output.
- Vista Preview/Program (interface clássica): as miniaturas dos vídeos também reproduzem o seu conteúdo.

**Outros**
- Disparar vários itens selecionados (Enter ou «Reproduzir» no menu do item) inicia todos ao mesmo tempo, cada um no seu output. Antes só iniciava um.
- Um output em split mostra a imagem do output de origem também nas vistas Preview/Program e Layers. Antes ficava a preto.
- Interface Qt6:
  - Arrastar a partir de uma zona vazia da lista seleciona vários itens.
  - Arrastar um item muda-o de posição, com uma linha a mostrar onde fica.
  - Nas opções do «Video device», «Automático» nos FPS já não dá o erro «1 - 240 fps».
- Memória: os leitores de pré-visualização e os PiPs usam menos processos de descodificação, e cada leitor guarda menos dados em memória.

## English

**New input «Output as Input»** (Import › Capture › Output as Input › Output n)
- Shows another output's finished picture (aspect, PiPs, transitions, Output Transform…), read inside the app: no virtual camera, no NDI, no encode. About one frame of delay.
- The app's own cameras («MMP - Virtual Camera») and the NDI sources the app sends from this computer are now read the same way. Before, they went through the virtual camera driver or an H.264 copy on UDP, with a long delay and broken pictures.

**Video devices**
- Qt6 interface: cameras are now read once through Media Foundation and shared by every window, as in the classic interface, as raw pictures with no encode.
- Classic interface: thumbnails that show live inputs no longer block the interface. Before, each thumbnail copied and resized the whole picture 5 times a second, which stalled the whole app and delayed the devices and the thumbnails.

**Thumbnails**
- Videos' animated thumbnails now show 4 seconds of the video in a row, in a loop, instead of pictures spread over the video that looked like random jumps.
- An item that is playing shows its output's picture.
- Preview/Program view (classic interface): video thumbnails play their content too.

**Other**
- Playing several selected items (Enter or «Play» in the item menu) starts all of them at once, each on its own output. Before, only one started.
- A split output shows its source output's picture in the Preview/Program and Layers views too. Before, it was black.
- Qt6 interface:
  - Dragging from an empty part of the list selects several items.
  - Dragging an item moves it, with a line showing where it goes.
  - In the «Video device» options, «Automatic» FPS no longer gives the «1 - 240 fps» error.
- Memory: preview players and PiPs use fewer decoding threads, and each player keeps less data in memory.
