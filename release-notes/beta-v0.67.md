# Beta V0.67 — Qt6: Videochamada e transformação de entrada (fase 15, última) / Qt6: Video call and input transform (phase 15, last)

A interface clássica (Tk) continua a ser a interface por defeito. A interface Qt6 continua disponível com `--qt` ou com o atalho «Multi-Monitor Player (Qt6 beta)».
The classic (Tk) interface is still the default. The Qt6 interface is still available with `--qt` or the «Multi-Monitor Player (Qt6 beta)» shortcut.

## PT
Interface Qt6 (beta):
- **Videochamada** (Importar › Videochamada e «Opções da videochamada»): sala com link e QR, título e palavra-passe, chamada simples ou de grupo, vídeo e áudio enviados aos participantes, cartão de cada participante (no ar, falar, silenciar, expulsar, adicionar à lista), «Falar para todos», microfones, «Ouvir os participantes», nomes no ar e editor do ecrã de grupo. Os participantes entram na lista de itens como entradas de baixa latência; comandos `vc_*` na API.
- **Transformação de entrada** de cada item (menu do item): janela de transformação, espelhar na horizontal / vertical e repor; também nos PiP, na pré-visualização e no Output Composto.
- **Slideshow**: efeitos por ficheiro com o botão direito (rotação, aspeto, espelhos, tamanho, repor); «✦» nos ficheiros com efeitos.
- **Output Composto**: as fatias de um output mostram também as suas camadas PiP.
- **Vista Pré-visualização/Programa**: Transform, DMX, padrão de teste, ecrã inteiro, «+ Grupo», caixas NDI / câmara virtual / áudio / timecode / estatísticas, «Transmitir» e «Gravar» passam a funcionar para o output PROGRAM; o tempo e a linha do tempo seguem esse output.

## EN
Qt6 interface (beta):
- **Video call**: room with link and QR, title and password, single or group call, video and audio sent to the participants, a card per participant (on air, talk, mute, kick, add to the list), «Talk to all», microphones, «Listen to the participants», names on air and group-screen editor. Participants go into the item list as low-latency inputs; `vc_*` API commands.
- **Input transform** per item (item menu): transform window, mirror H / V and reset; also on PiPs, the preview and the Composite Output.
- **Slideshow**: per-file effects with the right button (rotation, aspect, mirrors, size, reset); «✦» on files with effects.
- **Composite Output**: an output's slices also show its PiP layers.
- **Preview/Program view**: Transform, DMX, test pattern, fullscreen, «+ Group», the NDI / virtual camera / audio / timecode / statistics boxes, «Stream» and «Record» now work for the PROGRAM output; time and timeline follow that output.
