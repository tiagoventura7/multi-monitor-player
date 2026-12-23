# Beta V0.83 (build v5.38.281)

## Português

**«Turn on» deixava o ecrã preto (interface clássica)**
- Num output que estava a tocar sem janela (por exemplo com NDI ou câmara virtual) e com o motor dual-deck, «Turn on» só fazia aparecer a janela que tinha sido criada escondida. No Windows essa janela ficava preta no ecrã, enquanto a imagem continuava no monitor, no NDI e no «Output as Input». Com «Turn off», o vídeo voltava a aparecer. Agora «Turn on» reabre o output já com a janela, a partir da mesma posição, que é o caminho de um output que começa com janela. Um output que começou com janela continua só a mostrar/esconder a janela.
- Interface Qt6: verificada. «Turn on» / «Turn off» / «Turn on» mostram e tiram o vídeo corretamente.

**Menos pausas na interface clássica**
- O medidor VU lia o nível de áudio ao mpv no fio da interface, a cada ciclo, e cada leitura esperava pelo núcleo do mpv, que está ocupado enquanto descodifica ou lê um stream. O registo «UI slow» mostrava pausas de 1–2 s aí. Agora a leitura é feita num fio próprio e a interface usa o último valor, sem esperar (de até 5 ms por leitura para 0,05 ms). As leituras de volume e de mute vêm do valor que o mpv comunica.

## English

**«Turn on» left the screen black (classic interface)**
- On an output playing without a window (with NDI or the virtual camera, say) on the dual-deck engine, «Turn on» only showed the window that had been created hidden. On Windows that window stayed black on the screen, while the picture went on in the monitor, NDI and «Output as Input». With «Turn off», the video showed again. «Turn on» now opens the output again with its window, from the same position, which is the path of an output started with its window. An output that started with its window still just shows / hides it.
- Qt6 interface: checked. «Turn on» / «Turn off» / «Turn on» show and take away the video correctly.

**Fewer pauses in the classic interface**
- The VU meter asked mpv for the audio level on the interface's thread on every tick, and each read waited for mpv's core, which is busy while it decodes or reads a stream. The «UI slow» log showed 1–2 s pauses there. It is now read on its own thread and the interface uses the last value, with no wait (from up to 5 ms per read to 0.05 ms). Volume and mute come from the values mpv reports.
