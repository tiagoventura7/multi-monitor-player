# Beta V0.82 (build v5.38.280)

## Português

**«Output as Input» fica guardado no show / preset**
- Ao abrir um show, as duas interfaces descartavam os itens «Output as Input» (resto de uma versão antiga em que esse input tinha sido retirado). Agora voltam com o output que mostram.

**Engasgos regulares (as duas interfaces)**
- **Saída NDI:** sem nenhum recetor ligado, a biblioteca NDI não marcava o ritmo e a app reenviava a última imagem ~100 vezes por segundo, num output a 24 fps. Cada imagem é comprimida pelo NDI, por isso o processador ficava ocupado com isso e tudo engasgava. Agora a app marca o ritmo ela própria: exatamente o fps do output. Com «Low latency», cada imagem nova sai logo e uma repetida no máximo a cada 1,5 frames.
- O monitor de CPU · GPU · RAM · rede · disco lia a velocidade das placas de rede a cada segundo, uma chamada lenta no Windows que bloqueia as outras tarefas da app enquanto corre. Agora lê-a a cada 30 s.
- Qt6: a cópia da imagem do output (NDI, câmara virtual, «Output as Input») perguntava ao mpv o fps do ficheiro duas vezes por frame, no fio da interface. Agora pergunta uma vez por segundo.
- Diagnóstico: o registo «UI slow» passa a dizer também que **outros** fios estavam ocupados durante cada pausa, e a Qt6 passa a ter o mesmo registo.

**Qt6 · vista Preview/Program**
- O painel ao lado de PREVIEW (nome, cor, ligar/desligar, ecrã e volume do output PROGRAM) só era preenchido ao escolher o output. Agora acompanha o output (ligado no próprio output, outro ecrã, volume…), e a janela PROGRAM mostra sempre esse output.
- Por baixo de PREVIEW aparecem agora o nome do item e o seu tempo, como na interface clássica.

## English

**«Output as Input» is kept in the show / preset**
- Opening a show, both interfaces dropped the «Output as Input» items (a leftover from an old version in which that input had been removed). They now come back with the output they show.

**Regular stutters (both interfaces)**
- **NDI output:** with no receiver connected, the NDI library set no pace and the app re-sent the last picture ~100 times a second on a 24 fps output. NDI compresses every picture, so the processor was kept busy with that and everything stuttered. The app now paces it itself: exactly the output's fps. With «Low latency», a new picture goes out at once and a repeated one at most every 1.5 frames.
- The CPU · GPU · RAM · network · disk monitor read the network cards' speeds every second, a slow call on Windows that blocks the app's other tasks while it runs. It now reads them every 30 s.
- Qt6: the copy of the output's picture (NDI, virtual camera, «Output as Input») asked mpv for the file's fps twice per frame, on the interface's thread. It now asks once a second.
- Diagnostics: the «UI slow» log line now also says which **other** threads were busy during each pause, and the Qt6 interface gets the same log line.

**Qt6 · Preview/Program view**
- The panel next to PREVIEW (name, colour, on/off, screen and volume of the PROGRAM output) was only filled when the output was picked. It now follows the output (turned on from the output itself, another screen, volume…), and the PROGRAM window always shows that output.
- Under PREVIEW, the item's name and its time now show, as in the classic interface.
