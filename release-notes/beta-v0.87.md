# Beta V0.87

## Português

**Countdown em PiP**
- Quando os triggers desligavam o «Fundo transparente» de um countdown com tema de cena (Countdown Arena), o countdown no PiP ficava parado. Acontecia, por exemplo, com um trigger a mudar ao mesmo tempo o estado do PiP para ecrã inteiro.
  - A cena fecha a ligação ao mudar de formato de imagem. O PiP ficava em pausa e continuava em pausa depois de se ligar de novo.
  - Agora a pausa é sempre retirada quando a imagem do countdown é reaberta.

**Mac (testado a partir do MacBook Intel com macOS 11 Big Sur)**
- A câmara FaceTime HD volta a abrir.
  - A app pedia ao macOS um buffer de rede maior do que ele aceita, e pedia 24 fps a uma câmara que só aceita 30.
  - Com 24 fps escolhidos, a app lê a 30 e salta as imagens a mais.
- O yt-dlp da app instalada volta a funcionar no Mac (endereços, waveforms, lista de qualidades).
- No macOS 11, o Deno (motor JavaScript para o YouTube) é descarregado na última versão que abre nesse sistema.

**YouTube**
- Um vídeo já não volta ao início ao fim de ~12 s quando o YouTube recusa o endereço (HTTP 403). A app pede outro endereço do mesmo stream e continua no mesmo ponto. Notava-se sobretudo com Loop ligado.

## English

**Countdown in a PiP**
- When triggers switched off a scene-themed countdown's "Transparent background" (Countdown Arena), the countdown in the PiP froze. It happened, for example, with a trigger changing the PiP's state to full screen at the same time.
  - The scene closes its connection when its picture format changes. The PiP was left paused and stayed paused after reconnecting.
  - The pause is now always cleared when the countdown's picture is reopened.

**Mac (tested from an Intel MacBook on macOS 11 Big Sur)**
- The FaceTime HD camera opens again.
  - The app asked macOS for a bigger network buffer than it allows, and asked a camera that only takes 30 fps for 24 fps.
  - With 24 fps chosen, the app reads at 30 and skips the extra pictures.
- yt-dlp of the installed app works again on the Mac (addresses, waveforms, quality list).
- On macOS 11, Deno (the JavaScript runtime for YouTube) is downloaded in the last version that opens on that system.

**YouTube**
- A video no longer goes back to the start after ~12 s when YouTube refuses its address (HTTP 403). The app asks for another address of the same stream and goes on from the same point. This was mostly noticed with Loop on.
