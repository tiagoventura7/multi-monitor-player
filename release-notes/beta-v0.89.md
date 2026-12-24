# Beta V0.89

## Português

**Importar › Stream ao vivo: testar antes de adicionar**
- A janela do endereço tem agora um ecrã e um VU meter (L/R, em dB) com o sinal da stream.
  - O teste começa sozinho quando o endereço é válido. O som é medido, mas não se ouve.
  - Por baixo aparecem a resolução, os fps e os codecs, ou o motivo de não haver sinal.
- Nome: quando a stream traz um nome (MPEG-TS, SRT, RTSP, RTMP, HLS, DASH, Icecast), ele é preenchido na janela e fica no item da lista. Um nome escrito à mão nunca é alterado.
  - Um item que ainda tenha o nome automático recebe o nome da stream quando ela liga.
- Buffer em milissegundos (0 a 30000) por stream. Com 0, a stream é mostrada com o menor atraso, como até aqui.
  - O buffer é aplicado à entrada, por isso a imagem, o som, os PiPs e as gravações continuam sincronizados.
- Botão direito no item › «Opções da stream…» abre a mesma janela. Se a stream já estiver em uso, mostra esse sinal sem abrir outra ligação ao servidor.

Nas interfaces clássica e Qt6, em Windows, macOS e Linux.

## English

**Import › Live stream: test before adding**
- The address window now has a screen and a VU meter (L/R, in dB) with the stream's signal.
  - The test starts by itself when the address is valid. The sound is measured but not heard.
  - Resolution, fps and codecs are shown below, or the reason why there is no signal.
- Name: when the stream carries a name (MPEG-TS, SRT, RTSP, RTMP, HLS, DASH, Icecast), it is filled in and goes to the item in the list. A name typed by hand is never changed.
  - An item that still has its automatic name takes the stream's name when it connects.
- Buffer in milliseconds (0 to 30000) per stream. With 0 the stream is shown with the lowest delay, as before.
  - The buffer is applied at the input, so picture, sound, PiPs and recordings stay in sync.
- Right click on the item › "Stream options…" opens the same window. If the stream is already in use, it shows that signal without opening another connection to the server.

In the classic and Qt6 interfaces, on Windows, macOS and Linux.
