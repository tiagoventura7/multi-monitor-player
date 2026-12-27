# Beta V0.108

## Português

**Reproduzir só o áudio / só o vídeo de um item (menu de contexto dos itens)**
- **Reproduzir só o áudio (mantém o vídeo no ar):** o som do item passa a tocar no seu output, e a imagem que estava no ar continua. O som próprio desse conteúdo fica desligado enquanto isto durar.
- **Reproduzir só o vídeo (mantém o áudio no ar):** a imagem do item entra no output e o som que estava no ar continua, a partir do ponto onde estava. O novo som só entra depois de o anterior já estar a tocar, para não haver falha. O som do novo item fica desligado.
- O som separado segue o output: dispositivo de áudio, volume (com as transições), Silenciar, Ouvir, e as marcas In / Out e o Loop do item.
- Quando o som separado chega ao fim:
  - em "só o áudio", o output volta a ter o seu próprio som;
  - em "só o vídeo", fica em silêncio até ao próximo Reproduzir.
- Um Reproduzir normal ou um Parar no output volta ao normal (som e imagem do mesmo item).
- Funciona com ficheiros e endereços (incluindo YouTube). Não funciona com contagens, slideshows, capturas ou inputs ao vivo.
- Nesta versão, o som separado não entra no medidor de VU, nas gravações, no NDI, na transmissão nem no microfone virtual do output: estes continuam a ter o som do conteúdo do output (sem som enquanto a separação durar).
- Nas duas interfaces (Tk e Qt6).

## English

**Play only the audio / only the video of an item (items' context menu)**
- **Play audio only (keeps the video on air):** the item's sound plays on its output, and the picture on air goes on. That content's own sound is off while this lasts.
- **Play video only (keeps the audio on air):** the item's picture goes on the output and the sound on air goes on, from the point where it was. The new picture only comes in once that sound is already playing, so there is no gap. The new item's sound is off.
- The split sound follows the output: audio device, volume (with transitions), Mute, Listen, and the item's In / Out marks and Loop.
- When the split sound reaches its end:
  - with "audio only", the output gets its own sound back;
  - with "video only", it stays silent until the next Play.
- A normal Play or a Stop on the output goes back to normal (sound and picture of the same item).
- Works with files and addresses (YouTube included). Not with countdowns, slideshows, captures or live inputs.
- In this version, the split sound does not reach the output's VU meter, recordings, NDI, live stream or virtual microphone: those keep the sound of the output's content (silent while the split lasts).
- In both interfaces (Tk and Qt6).
