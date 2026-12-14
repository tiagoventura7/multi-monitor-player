# Beta V0.30 (build v5.38.228)

## Português
**Nova barra de recursos**: por baixo de «Reproduzir» / «Parar» aparece a utilização do computador inteiro, atualizada a cada segundo: CPU, GPU, RAM, Rede e Disco, em % e a verde / amarelo / vermelho conforme a carga. A GPU é lida pelo driver nas placas NVIDIA e pelos contadores do Windows nas outras; onde não é possível medir aparece «—».

**Tradução completa para português**: cerca de 130 textos que estavam em inglês, incluindo os termos técnicos (Saída, Aleatório, Estatísticas, Transmissão em direto, Câmara virtual, Multivista, Padrão de teste, filtros de redimensionamento, DMX…). Os controlos dos efeitos ISF incluídos na app passam a aparecer em inglês quando a app está em inglês.

**Desempenho** (teste de carga com 4 outputs em simultâneo: contagem, teleponto, ISF e captura de ecrã, todos com NDI):
- Cada mpv usa no máximo 8 threads para descodificar vídeo. Antes era uma por núcleo lógico: num processador de 32 threads, cada deck de cada output abria ~33, e com 4 outputs chegava a 367 threads e 3,4 GB de memória.
- O arranque ficou mais rápido: as verificações iniciais demoram ~1 s em vez de ~6 s (efeito da V0.29, confirmado aqui).
- No teste, a interface respondeu sempre em 25–70 ms, mesmo com trocas rápidas de play, stop e pausa nos 4 outputs ao mesmo tempo, sem bloqueios nem erros.

**Correções**
- **Captura de ecrã** (Windows): não arrancava e dava «argument 1: OverflowError: int too long to convert».
- O nome de um teleponto novo vinha com o ícone do botão («☰ Teleprompter 1»).
- Ao remover um output sem ecrã e sem nada a tocar, a app avisava que ele «está ligado». Agora só pergunta quando o output mostra, toca, grava ou envia alguma coisa.

## English
**New resource bar**: under «Play» / «Stop», the whole computer's use, updated every second: CPU, GPU, RAM, Network and Disk, in % and green / amber / red by load. The GPU is read through the driver on NVIDIA cards and through Windows' counters on others; where it cannot be measured it shows «—».

**Complete Portuguese translation**: about 130 texts that were in English, technical terms included. The controls of the ISF effects that come with the app now show in English when the app is in English.

**Performance** (load test with 4 outputs at once: countdown, teleprompter, ISF and screen capture, all with NDI):
- Each mpv uses at most 8 threads to decode video. Before it was one per logical core: on a 32-thread processor each deck of each output opened ~33, and with 4 outputs this reached 367 threads and 3.4 GB of memory.
- Faster start-up: the initial checks take ~1 s instead of ~6 s (an effect of V0.29, confirmed here).
- In the test the interface always answered in 25–70 ms, even with quick play, stop and pause switches on the 4 outputs at once, with no freezes or errors.

**Fixes**
- **Screen capture** (Windows): it did not start and showed «argument 1: OverflowError: int too long to convert».
- A new teleprompter's name came with the button's icon («☰ Teleprompter 1»).
- Removing an output with no screen and nothing playing warned that it «is on». Now it only asks when the output shows, plays, records or sends something.
