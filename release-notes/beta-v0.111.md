# Beta V0.111

## Português

**Engasgos no output: duas causas a menos e diagnóstico exato**
- As Estatísticas mostravam engasgos de 31 ms em que o desenho, a cópia da imagem e a espera pelo ecrã juntos davam só 16 ms: a outra metade do tempo estava gasta noutro ponto da volta do motor de 2 decks.
- Dois desses pontos eram sincronizações com o controlador gráfico (com a "otimização por threads" da NVIDIA, fazem esperar pelo próprio controlador). Ambos eram feitos em todas as imagens e deixam de o ser:
  - a verificação de erros de OpenGL passa a ser feita de 2 em 2 s;
  - o contexto de OpenGL do motor passa a ser ativado uma só vez, e não em cada imagem.
- **Estatísticas:** "last stutter" passa a mostrar onde foi gasto o tempo do engasgo, por etapa da volta: lock, prep, decks, plan+stats, mirror, draw, swap, read-back, wait, report, check e "outside" (fora da volta).
- **player.log:** regista um engasgo a cada 10 s com essas etapas. Se ainda houver engasgos, o registo mostra exatamente em que etapa estão.

## English

**Output stutters: two causes fewer and an exact diagnosis**
- The Statistics showed 31 ms stutters in which drawing, copying the picture and waiting for the screen together came to only 16 ms: the other half of the time was spent elsewhere in the 2-deck engine's loop.
- Two of those places were sync points with the graphics driver (with NVIDIA's "threaded optimization" they wait for the driver itself). Both ran on every picture and no longer do:
  - the OpenGL error check now runs every 2 s;
  - the engine's OpenGL context is now made current once, not on every picture.
- **Statistics:** "last stutter" now shows where the stutter's time went, per step of the loop: lock, prep, decks, plan+stats, mirror, draw, swap, read-back, wait, report, check and "outside" (outside the loop).
- **player.log:** logs one stutter every 10 s with those steps. If stutters remain, the log shows exactly which step they are in.
