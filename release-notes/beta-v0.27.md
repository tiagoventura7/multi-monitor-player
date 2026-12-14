# Beta V0.27 (build v5.38.225)

## Português
Correções encontradas num teste completo da app no Windows (GTX 1060):

**API de controlo (Companion)**
- `/api/play` sem item volta a tocar um output em pausa (antes respondia «ok» e não fazia nada; só o `/api/pause`, que alterna, retomava). Com o output parado, toca o item seguinte dele.
- Pedidos impossíveis passam a dar erro com o motivo: output inexistente, item inexistente, `volume` sem valor, `seek` sem posição (antes respondiam `ok: true`).
- Contagens decrescentes: `pos`, `dur`, `rem` e `pct` do output passam a mostrar o tempo da contagem (antes vinham a 0).
- O teleponto aparece como `"kind": "teleprompter"` (antes aparecia como `countdown`).
- Segurança: páginas web de outros sites abertas num browser já não conseguem enviar comandos à app (só com a `api_key`). O Companion, o curl e os scripts não são afetados.

**Interface**
- O botão ▶/⏸ de um output parado volta a mostrar ▶ (ficava ⏸ como se estivesse a tocar).
- As dicas (tooltips) já não ficam presas no ecrã (p. ex. «Pick an audio device.»).
- Um teleponto novo tem o nome no idioma da app («Teleprompter 1» em inglês, «Teleponto 1» em português).

**Atualização automática (Windows)**
- Se a app arrancar duas vezes ao mesmo tempo logo após uma atualização, a segunda cópia fecha-se sozinha.
- Uma segunda cópia aberta à mão já não regista no log que «a execução anterior não terminou bem».

## English
Fixes from a full test of the app on Windows (GTX 1060):

**Control API (Companion)**
- `/api/play` with no item resumes a paused output (before it answered «ok» and did nothing; only the toggling `/api/pause` resumed). On a stopped output it plays its next item.
- Impossible requests now fail with a reason: unknown output or item, `volume` without a value, `seek` without a position (before: `ok: true`).
- Countdowns: the output's `pos`, `dur`, `rem` and `pct` show the countdown's time (they were 0).
- The teleprompter shows as `"kind": "teleprompter"` (it showed as `countdown`).
- Security: web pages of other sites open in a browser can no longer send commands to the app (only with the `api_key`). Companion, curl and scripts are not affected.

**Interface**
- The ▶/⏸ button of a stopped output shows ▶ again (it stayed ⏸ as if playing).
- Tooltips no longer stay stuck on the screen (e.g. «Pick an audio device.»).
- A new teleprompter is named in the app's language («Teleprompter 1» in English, «Teleponto 1» in Portuguese).

**Automatic update (Windows)**
- If the app starts twice at the same moment right after an update, the second copy closes by itself.
- A second copy opened by hand no longer logs that «the previous run did NOT end cleanly».
