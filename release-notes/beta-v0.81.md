# Beta V0.81 (build v5.38.279)

## Português

**Interface Qt6 mais leve (outputs e inputs sem engasgos)**
- Cada output desenhava o vídeo no fio principal da interface e o mpv esperava dentro dessa chamada até à hora de mostrar cada frame (até 50 ms por frame e por output). Durante essa espera a interface inteira ficava parada. A espera foi desligada, como já estava na interface clássica. Numa medição com um vídeo a tocar, o fio principal passou de 84 % do tempo à espera para ~24 %, e a resposta da interface de 123 ms (picos de 250–600 ms) para 3–8 ms.
- A barra de tempo e os tempos de cada output eram redesenhados a cada frame (30–60 vezes por segundo), com a waveform desenhada linha a linha de cada vez. Agora: no máximo 20 vezes por segundo, só quando o cursor anda, e a waveform fica guardada como imagem.

**Menos processamento sem necessidade (as duas interfaces)**
- Inputs ISF, cenas de countdown e capturas de ecrã: sem nenhum output ou pré-visualização a vê-los (por exemplo, só a miniatura), deixam de converter os frames para os players e abrandam para ~8 imagens por segundo.
- Câmaras e «Output as Input»: deixam de converter frames que nenhum player está a ler.

**Vista Layers (as duas interfaces)**
- «Remover» no menu de um item num espaço limpa só esse espaço. O input fica na lista e nos outros espaços.
- O clip na coluna à direita do que está a tocar (na mesma camada) fica marcado como **NEXT**, com contorno tracejado na cor do output. Ao colocar lá um input, a barra de estado diz que vai ser o próximo. O ⏭ do output toca-o e, quando um clip acaba e as suas definições passam a um próximo item, toca esse.
- Dois quadrados ao lado de «Entradas» escolhem como os inputs aparecem: **Lista** (miniatura pequena e nome) ou **Miniaturas** (imagens grandes). A escolha fica guardada.

## English

**Lighter Qt6 interface (outputs and inputs no longer stutter)**
- Each output drew its video on the interface's main thread, and mpv waited inside that call until each frame's display time (up to 50 ms per frame and per output). During that wait the whole interface stood still. The wait is now off, as it already was in the classic interface. Measured with one video playing, the main thread went from waiting 84 % of the time to ~24 %, and the interface's response from 123 ms (peaks of 250–600 ms) to 3–8 ms.
- The time bar and the times of every output were redrawn on every frame (30–60 times a second), with the waveform drawn line by line each time. Now: at most 20 times a second, only when the playhead moves, and the waveform is kept as a picture.

**Less needless processing (both interfaces)**
- ISF inputs, countdown scenes and screen captures: with no output or preview showing them (only the thumbnail, say), they no longer convert frames for the players and slow down to ~8 pictures a second.
- Cameras and «Output as Input»: no longer convert frames that no player is reading.

**Layers view (both interfaces)**
- «Remove» in the menu of an item in a slot clears only that slot. The input stays in the list and in its other slots.
- The clip in the column right of the one playing (same layer) is marked **NEXT**, with a dashed outline in the output's colour. Putting an input there, the status bar says it will play next. The output's ⏭ plays it, and so does the end of a clip whose settings go on to a next item.
- Two squares next to «Inputs» choose how the inputs are shown: **List** (small picture and name) or **Thumbnails** (big pictures). The choice is kept.
