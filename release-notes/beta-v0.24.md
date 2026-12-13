# Beta V0.24 (build v5.38.222)

## Português
**Outputs: «Bits» (8 bits / 10 bits ST2110)**
- Nova lista entre a Resolução e a Taxa de frames. Em «10 bits ST2110» o output passa a ser enviado também na rede em SMPTE ST 2110:
  - vídeo ST 2110-20: YCbCr 4:2:2 10-bit não comprimido (RFC 4175), BT.709, por RTP;
  - áudio ST 2110-30 (opcional): L24 48 kHz estéreo, pacotes de 1 ms.
- A janela de opções (abre ao escolher 10 bits; depois com clique direito na lista) tem destino multicast (por defeito 239.100.0.<n.º do output>), portas de vídeo e áudio, TTL, IP da placa de rede e o débito estimado (aviso quando passa de 1 Gbit/s).
- É gerado um ficheiro SDP com os atributos ST 2110 (colorimetria, exactframerate, PM, SSN, ptime), na pasta de dados da app (`st2110/<output>.sdp`), para os recetores.
- Precisa de Resolução e FPS fixos (não «Original»). Mudar o formato reinicia o envio; voltar a «Original» desliga-o.
- Limitação: sem relógio PTP — os streams seguem o relógio do computador. Serve para monitorização e equipamentos que aceitam fontes sem PTP, não substitui um gateway ST 2110 com PTP.

**Saída NDI: botão «⇉ Saída NDI…»**
- O texto passou a botão e abre uma janela com: ligar/desligar, nome da fonte (como aparece na rede), grupos NDI, formato, cor (automática UYVY 4:2:2 / BGRA sempre), qualidade e o estado do envio em tempo real.
- **HX3** aparece na lista de formatos mas desativado: enviar em HX3 (H.264/H.265) só é possível com o NDI Advanced SDK (licença comercial da NDI). Com o runtime NDI normal a app envia NDI High Bandwidth. Receber HX3 de outras fontes continua a funcionar.
- As opções NDI e ST 2110 ficam guardadas com o show.

Testado aqui (Linux): envio ST 2110 de um output 1280x720 a 30 fps recebido por outro ffmpeg só com o SDP (30 fps, vídeo 10-bit); janela NDI com nome e grupos personalizados. Não testado em rede ST 2110 real nem em Windows/Mac.

## English
**Outputs: «Bits» (8 bits / 10 bits ST2110)**
- New list between Resolution and Frame rate. With «10 bits ST2110» the output is also sent on the network as SMPTE ST 2110:
  - ST 2110-20 video: uncompressed YCbCr 4:2:2 10-bit (RFC 4175), BT.709, over RTP;
  - ST 2110-30 audio (optional): L24 48 kHz stereo, 1 ms packets.
- The options window (opens when choosing 10 bits; later by right-clicking the list) has the multicast destination (default 239.100.0.<output no.>), video and audio ports, TTL, network card IP and the estimated rate (warning above 1 Gbit/s).
- An SDP file with the ST 2110 attributes (colorimetry, exactframerate, PM, SSN, ptime) is written to the app's data folder (`st2110/<output>.sdp`) for receivers.
- Needs a fixed Resolution and FPS (not «Original»). Changing the format restarts the stream; going back to «Original» switches it off.
- Limitation: no PTP clock — the streams follow the computer's clock. Good for monitoring and devices that accept non-PTP sources; not a replacement for a PTP-locked ST 2110 gateway.

**NDI output: «⇉ NDI output…» button**
- The text is now a button opening a window with: on/off, source name (as seen on the network), NDI groups, format, colour (automatic UYVY 4:2:2 / always BGRA), quality and the live sending status.
- **HX3** is listed as a format but disabled: sending HX3 (H.264/H.265) needs the NDI Advanced SDK (a commercial NDI licence). With the normal NDI runtime the app sends NDI High Bandwidth. Receiving HX3 from other sources still works.
- NDI and ST 2110 options are saved with the show.

Tested here (Linux): ST 2110 from a 1280x720 30 fps output received by another ffmpeg from the SDP alone (30 fps, 10-bit video); NDI window with custom name and groups. Not tested on a real ST 2110 network nor on Windows/Mac.
