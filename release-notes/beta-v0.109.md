# Beta V0.109

## Português

**Engasgos no output (4 a 5 por segundo) — corrigido na origem**
- As Estatísticas do output num PC com uma GTX 1060 mostraram a causa: em cada engasgo, o desenho do output e a cópia da imagem do vídeo demoravam cada um uma atualização inteira do ecrã (16 ms em vez de menos de 1 ms).
- Desde a V0.105, as chamadas de OpenGL seguravam o "cadeado" do Python. Quando o controlador gráfico fazia esperar uma dessas chamadas (algo que acontece em chamadas normais, e não só na troca de imagem), todas as outras partes da app ficavam paradas durante essa espera.
- Esse comportamento passa a estar desligado: as chamadas de OpenGL voltam a largar o cadeado, como até à V0.104.
- Continuam as outras melhorias da V0.105, que não tinham este efeito:
  - o cadeado passa entre partes da app a cada 1 ms;
  - prioridade alta e agendador multimédia do Windows para as partes que desenham os outputs;
  - a recolha de memória já não pára a app meio segundo a cada minuto;
  - scroll mais leve na lista.
- Nas duas interfaces.

## English

**Output stutters (4 to 5 a second) — fixed at the source**
- The output's Statistics on a PC with a GTX 1060 showed the cause: in every stutter, drawing the output and copying the video's picture each took a whole screen refresh (16 ms instead of under 1 ms).
- Since V0.105, OpenGL calls held Python's lock. When the graphics driver made one of those calls wait (which happens in ordinary calls, not only in the swap), every other part of the app stood still for that wait.
- That behaviour is now off: OpenGL calls let go of the lock again, as up to V0.104.
- The other V0.105 improvements stay, as they did not have this effect:
  - the lock passes between parts of the app every 1 ms;
  - high priority and Windows' multimedia scheduler for the parts that draw the outputs;
  - memory collection no longer stops the app for half a second every minute;
  - lighter scrolling in the list.
- In both interfaces.
