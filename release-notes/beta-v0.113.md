# Beta V0.113

## Português

**Engasgos: o relógio da app no Windows media o tempo em degraus de ~15,6 ms**
- O vigia da V0.112 mostrou que, durante a reprodução, nenhuma parte da app segurava o "cadeado" do Python: os ~14 ms "fora da volta" não eram uma espera real.
- A causa: no Windows com Python 3.12, o relógio que a app usava para todas as medições de tempo das imagens (time.monotonic) só avança em degraus de ~15,6 ms. Uma atualização do ecrã de 16,7 ms era medida como 15,6 ou 31,2 ms.
- Consequências:
  - o contador de "stutters" das Estatísticas subia cerca de 4 vezes por segundo mesmo com a imagem certa;
  - o ritmo do motor sem janela, as transições, os fades e os fades dos PiPs avançavam em degraus desiguais de 15,6 ms, o que dá engasgos reais à vista.
- Agora a app usa no Windows o relógio de alta precisão (QueryPerformanceCounter, com degraus de menos de um microssegundo). É o mesmo que o Python 3.13 passou a usar.
- Nas duas interfaces.

## English

**Stutters: the app's clock on Windows measured time in ~15.6 ms steps**
- The V0.112 watcher showed that, during playback, no part of the app was holding Python's lock: the ~14 ms "outside the loop" were not a real wait.
- The cause: on Windows with Python 3.12, the clock the app used for every timing of the pictures (time.monotonic) only moves in ~15.6 ms steps. A 16.7 ms screen refresh was measured as 15.6 or 31.2 ms.
- Consequences:
  - the Statistics "stutters" counter rose about 4 times a second even with a correct picture;
  - the window-less engine's pacing, transitions, fades and PiP fades moved in uneven 15.6 ms steps, which gives real visible stutters.
- On Windows the app now uses the high-precision clock (QueryPerformanceCounter, with steps under a microsecond). It is the one Python 3.13 switched to.
- In both interfaces.
