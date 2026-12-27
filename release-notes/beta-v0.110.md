# Beta V0.110

## Português

**Engasgos no output (3 a 4 por segundo)**
- Nas Estatísticas, cada engasgo era uma volta do motor de 2 decks com duas esperas pela atualização do ecrã em vez de uma: uma na troca de imagem e outra logo a seguir, quando o mpv desenhava a imagem seguinte ("decode+upload" 16 ms).
- O controlador gráfico punha a troca de imagem em fila e fazia esperar a primeira chamada de OpenGL da imagem seguinte. De vez em quando as duas esperas calhavam na mesma volta, perdia-se uma atualização e via-se um engasgo.
- Agora a espera pela atualização do ecrã acontece sempre no fim da imagem (glFinish logo a seguir à troca, sem segurar o resto da app). A imagem seguinte começa logo a seguir a essa atualização, com o tempo todo de uma atualização para ser desenhada.
- Também nos ecrãs dos outputs compostos e no monitor dentro da app.
- **Estatísticas:** a espera pelo ecrã ("swap") passa a aparecer separada do desenho ("compose").

## English

**Output stutters (3 to 4 a second)**
- In the Statistics, every stutter was a loop of the 2-deck engine with two waits for the screen's refresh instead of one: one in the swap and another right after, when mpv drew the next picture ("decode+upload" 16 ms).
- The graphics driver queued the swap and held back the next picture's first OpenGL call. Now and then both waits landed in the same loop, one refresh was lost and a stutter showed.
- The wait for the screen's refresh now always happens at the end of the picture (glFinish right after the swap, without holding the rest of the app). The next picture starts right after that refresh, with a whole refresh's time to be drawn.
- Also on composite outputs' screens and on the monitor inside the app.
- **Statistics:** the wait for the screen ("swap") is now shown apart from the drawing ("compose").
