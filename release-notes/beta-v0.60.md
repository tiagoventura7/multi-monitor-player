# Beta V0.60 (build v5.38.258)

## Português
**Interface Qt6 — fase 8: Transmitir, microfone virtual, timecode LTC, ST 2110 e DMX**
- **Transmitir**: o botão abre o menu da clássica (Iniciar todos / Parar todos, cada destino, Definições) e a janela com um separador por destino — 3 × RTMP, SRT, MPEG2-TS e Stream to LAN — com nome, servidor, chave, codec (x264 / x265 / NVENC / AMF / QuickSync), resolução, fps, bitrates, GOP, preset, perfil, CBR, baixa latência, fonte de áudio («Áudio do Output» ou um dispositivo) e o estado de cada stream. O botão fica vermelho no ar (amarelo se a ligação não acompanhar). A imagem é a do output completo (PiPs, contagem, transições…).
- **Microfone virtual** (Windows): liga / desliga com a caixa; o lápis muda o nome; o som é o que o output toca.
- **Código de tempo LTC**: a caixa liga / desliga; o lápis abre a janela do timecode (dispositivo e canal, fps, nível, timecode inicial, só enquanto reproduz, reprodução automática, LTC e Σ em tempo real). Σ (posição na lista / tempo total) aparece no output enquanto o LTC está ligado, como na clássica.
- **10 bits (ST 2110)**: escolher «10 bits» nos Bits abre as opções (destino, portas, som, TTL, placa de rede, largura de banda) e envia o output em ST 2110 (SDP guardado); botão direito na lista abre as opções.
- **DMX / Art-Net**: janela da clássica com a imagem do output e os projetores por cima (arrastar / redimensionar), Art-Net (placa de rede, destino, difundir, porta, fps, geral, ArtSync, pacotes de 512 canais, sem imagem), lista de projetores com modos (incluindo cabeças móveis), células, ganho, gama, ordem das cores e células. As cores enviadas são as da imagem final do output.
- Tudo isto fica guardado no show (as chaves de stream não, como na clássica) e volta a ligar-se ao abri-lo.

## English
**Qt6 interface — phase 8: Live Stream, virtual microphone, LTC timecode, ST 2110 and DMX**
- **Live Stream**: the button opens the classic menu (Start all / Stop all, each destination, Settings) and the window with one tab per destination — 3 × RTMP, SRT, MPEG2-TS and Stream to LAN — with name, server, key, codec (x264 / x265 / NVENC / AMF / QuickSync), resolution, fps, bitrates, GOP, preset, profile, CBR, zero latency, audio source («Output audio» or a device) and each stream's state. The button turns red on air (yellow if the connection cannot keep up). The picture is the whole output (PiPs, countdown, transitions…).
- **Virtual microphone** (Windows): on / off with the checkbox; the pencil renames it; the sound is what the output plays.
- **LTC timecode**: the checkbox turns it on / off; the pencil opens the timecode window (device and channel, fps, level, start timecode, only while playing, auto play, live LTC and Σ). Σ (list position / total time) shows on the output while LTC is on, as in the classic interface.
- **10 bits (ST 2110)**: choosing «10 bits» in Bits opens the options (destination, ports, sound, TTL, network card, bandwidth) and sends the output as ST 2110 (SDP saved); right click on the list opens the options.
- **DMX / Art-Net**: the classic window with the output's picture and the fixtures over it (drag / resize), Art-Net (network card, destination, broadcast, port, fps, master, ArtSync, 512-channel packets, without picture), fixture list with modes (moving heads included), cells, gain, gamma, colour and cell order. The colours sent are those of the output's finished picture.
- All of this is saved in the show (not the stream keys, as in the classic interface) and turns on again when it opens.
