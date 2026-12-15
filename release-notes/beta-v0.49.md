# Beta V0.49 (build v5.38.247)

## Português
**Novidades**
- **Feeds ao vivo nas vistas**: o ISF, o countdown, o teleprompter, as entradas NDI e as câmaras (incluindo a «MMP - Virtual Camera») deixam de mostrar uma imagem fixa nas vistas Ícones, Preview/Program, Presets e Layers: mostram o seu próprio feed a correr (cerca de 5 imagens por segundo; o countdown com o tempo atual). As fontes ISF e NDI que aparecem numa vista arrancam sozinhas.
- **Miniaturas das entradas NDI**: logo que a fonte envia imagem, a app guarda uma miniatura dela (renovada a cada minuto), para identificar as entradas NDI em todas as vistas, também quando a fonte está parada.
- **Presets: output em split**: o ecrã de um output em split mostra o mesmo item que o seu output de origem, com o rótulo «Split Output N».
- **NDI «Low latency»**:
  - **Entrada** (janela de importação NDI e menu do item): o feed é aberto sem buffer nem leitura antecipada, e cada imagem é mostrada logo que é descodificada, sem esperar pelo relógio.
  - **Saída** (opções da saída NDI): cada imagem sai logo que existe, sem esperar pelo ritmo exato do NDI (menos atraso, ritmo um pouco menos regular).

**Correções**
- **Risco vertical ao centro de alguns outputs**: desde que os monitores passaram a ser desenhados por OpenGL (V0.47), a etiqueta que mostrava as imagens do Tk ficava colocada ao centro, vazia, por cima do monitor.
- **MMP - Virtual Camera** (já na V0.48): aberta no seu próprio modo também quando vai diretamente para um output (o pedido de 30 fps deixava o output a preto); a câmara do output de origem é ligada quando está desligada; fps «Automático» na importação.

## English
**New**
- **Live feeds in the views**: ISF, countdown, teleprompter, NDI inputs and cameras (the «MMP - Virtual Camera» included) no longer show a still picture in the Icons, Preview/Program, Presets and Layers views: they show their own running feed (about 5 pictures a second; the countdown with its current time). ISF and NDI sources shown in a view start by themselves.
- **NDI input thumbnails**: as soon as the source sends a picture, the app keeps a thumbnail of it (renewed every minute), so NDI inputs can be told apart in every view, also while the source is stopped.
- **Presets: split output**: a split output's screen shows the same item as its source output, labelled «Split Output N».
- **NDI «Low latency»**:
  - **Input** (NDI import window and the item's menu): the feed is opened without buffering or read-ahead, and each picture is shown as soon as it is decoded, without waiting for the clock.
  - **Output** (NDI output options): each picture goes out as soon as it exists, without waiting for the exact NDI frame pacing (less delay, slightly less even timing).

**Fixes**
- **Vertical line in the middle of some outputs**: since the monitors are drawn by OpenGL (V0.47), the label that showed Tk's pictures stayed at the centre, empty, over the monitor.
- **MMP - Virtual Camera** (already in V0.48): opened in its own mode also when it goes straight to an output (asking for 30 fps left the output black); the source output's camera is switched on when it is off; «Automatic» fps on import.
