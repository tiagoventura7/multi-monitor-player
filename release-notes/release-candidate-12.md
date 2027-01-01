# Release Candidate 12

## Português

**YouTube**
- Com «Cookies do browser» escolhido e o Chrome (ou o Edge) aberto no Windows, o yt-dlp não conseguia ler os cookies («Could not copy Chrome cookie database» / «Failed to decrypt with DPAPI»). Nesse caso não tocava nenhum vídeo do YouTube, nem os públicos.
- Agora, quando os cookies do browser não podem ser lidos, a app continua sem eles até ser fechada. Os vídeos públicos tocam logo. Fica uma nota no log.
- As waveforms dos vídeos do YouTube fazem o mesmo.

**Countdown**
- Corrigido: um countdown posto a tocar enquanto um vídeo do YouTube ainda estava a carregar era trocado por esse vídeo uns segundos depois. Um endereço do YouTube que chega atrasado já não substitui o que está a tocar.
- O mesmo vale para qualquer outro ficheiro posto a tocar nesse intervalo.

**Log**
- O início de cada sessão no log mostra o build certo.

## English

**YouTube**
- With «Browser cookies» chosen and Chrome (or Edge) open on Windows, yt-dlp could not read the cookies («Could not copy Chrome cookie database» / «Failed to decrypt with DPAPI»). No YouTube video played then, not even public ones.
- Now, when the browser's cookies cannot be read, the app goes on without them until it is closed. Public videos play at once. A note goes to the log.
- YouTube waveforms do the same.

**Countdown**
- Fixed: a countdown started while a YouTube video was still loading was replaced by that video a few seconds later. A YouTube address that arrives late no longer replaces what is playing.
- The same holds for any other file started in that window.

**Log**
- The start of each session in the log shows the right build.
