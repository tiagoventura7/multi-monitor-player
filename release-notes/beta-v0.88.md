# Beta V0.88

## Português

**Câmaras e placas de captura: leitura direta**
- Mac: a própria app abre a câmara e entrega as imagens ao leitor na memória.
  - Já não passa por ffmpeg, codificação, pipe nem rede local.
  - A câmara fica a um ritmo fixo no fps escolhido, quando o modo dela o permite.
  - Se a leitura direta não der imagem, a app volta sozinha à leitura anterior por ffmpeg.
- Windows: as imagens NV12, YUY2, UYVY ou I420 da câmara vão tal como chegam para o leitor, sem conversão para RGB e de volta. Os modos MJPEG continuam a ter de ser descodificados.
- A pré-visualização da janela Importar › Captura usa a mesma leitura direta. Antes recebia uma cópia H.264 por UDP, e os pacotes perdidos apareciam como barras cinza.
- A pré-visualização já não altera as definições de uma câmara que está no ar.
- Interface Qt6 no Mac: as câmaras deixam de passar pela cópia H.264.

**Mac**
- O macOS já não abranda a app quando ela fica atrás de outra janela (App Nap).
- A pré-visualização da janela de captura passa de 20 para até 30 imagens por segundo.

## English

**Cameras and capture cards: read directly**
- Mac: the app opens the camera itself and hands the pictures to the player in memory.
  - They no longer go through ffmpeg, an encoder, a pipe or the local network.
  - The camera runs at a steady rate at the chosen fps, when its mode allows it.
  - If the direct reading gives no picture, the app goes back to the previous ffmpeg reading by itself.
- Windows: the camera's NV12, YUY2, UYVY or I420 pictures go to the player as they arrive, with no conversion to RGB and back. MJPEG modes still have to be decoded.
- The preview in the Import › Capture window uses the same direct reading. It used to get an H.264 copy over UDP, and lost packets showed as grey bars.
- The preview no longer changes the settings of a camera that is on air.
- Qt6 interface on the Mac: cameras no longer go through the H.264 copy.

**Mac**
- macOS no longer slows the app down when it is behind another window (App Nap).
- The capture window's preview goes from 20 to up to 30 pictures a second.
