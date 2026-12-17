# Beta V0.61 — Qt6: Opções de Áudio (fase 9) / Qt6: Audio Options (phase 9)

## PT
Interface Qt6 (beta, `--qt` ou atalho «Multi-Monitor Player (Qt6 beta)»):
- **Opções de Áudio** completas, iguais à interface clássica:
  - **Equipamento**: dispositivo de áudio por output (todas as APIs do mpv + PortAudio/ASIO), canais da fonte e do dispositivo, frequência, bits, grelha de encaminhamento estilo Dante Controller (1:1, Mono → todos, Limpar) e grelha do **código de tempo LTC** (dispositivo + canal por output, ♪ nos canais usados pelo som).
  - **Efeitos**: volume e AGC de cada item, AGC geral, influência do AGC por output, **equalizador de 12 bandas** (geral ou de um item) com curva e **RTA** (barras ou montanha).
  - **VST**: cadeias de plug-ins VST3 por input e por output (adicionar, editar na janela do plug-in, bypass, ordenar, remover).
- Medidor de nível (VU) real na barra de volume de cada output; filtros de áudio seguem o item em reprodução.
- EQ/AGC gerais, encaminhamento e VST guardados no show (compatível com a interface clássica).
- A janela de Timecode passa a indicar o dispositivo/canal escolhidos nas Opções de Áudio, como no Tk.

## EN
Qt6 interface (beta):
- Full **Audio Options**, matching the classic interface: Hardware (per-output device, channels, rate, bits, Dante-style routing grid, LTC timecode grid), Effects (item volumes and AGC, master AGC, AGC influence, 12-band EQ with curve and RTA), VST (VST3 chains per input and output).
- Real VU meter on each output's volume bar; audio filters follow the playing item.
- Master EQ/AGC, routing and VST saved in the show (compatible with the classic interface).
- The Timecode window now shows the device/channel chosen in Audio Options, as in Tk.
