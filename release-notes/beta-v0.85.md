# Beta V0.85

## Português

**Grupos: numeração própria**
- Um grupo passa a ter o seu próprio número, como qualquer item, e já não «rouba» o número do item seguinte.
- Os itens dentro de um grupo ficam numerados como subitens: se o grupo for o 2, os itens são 2.1, 2.2, 2.3…
- Os itens depois do grupo continuam a numeração normal.
- A mesma numeração aparece na vista de ícones, no Preview/Program, nas listas dos triggers, nos atalhos, no «simultâneo →», na lista de alvos dos efeitos e na API web (campo `num`).
- O trigger «PiP: reproduzir item» aceita o número tal como aparece na lista (por ex. `2.1`).

**Countdown em PiP**
- Com «Fundo transparente» ligado, o countdown num PiP aparecia como uma caixa preta por cima do vídeo (Qt6). Agora fica transparente.
- Um PiP com «Saída gradual» desligava-se logo ao entrar quando tinha um countdown, porque o countdown não tem fim de ficheiro. Afetava tanto o clique no número do PiP como os triggers (interface clássica).
- Mudar a saída gradual de um PiP enquanto ele está no ar já não o desliga.
- O fade out automático antes do fim aplica-se só a ficheiros com duração real. Não se aplica a countdown, teleponto, entradas ao vivo nem slideshows.

## English

**Groups: their own numbers**
- A group now has its own number, like any item, and no longer "takes" the next item's number.
- Items inside a group are numbered as sub-items: if the group is 2, its items are 2.1, 2.2, 2.3…
- Items after the group keep the normal numbering.
- The same numbering is used in the icon view, Preview/Program, trigger lists, shortcuts, the "simultaneous →" label, the effects target list and the web API (`num` field).
- The "PiP: play item" trigger accepts the number as shown in the list (e.g. `2.1`).

**Countdown in a PiP**
- With "Transparent background" on, a countdown in a PiP showed as a black box over the video (Qt6). It is now transparent.
- A PiP with a "Fade out" switched itself off as soon as it came in when it held a countdown, because a countdown has no end of file. This affected both clicking the PiP number and triggers (classic interface).
- Changing a PiP's fade out while it is on air no longer switches it off.
- The automatic fade out before the end applies only to files with a real duration. It does not apply to countdowns, teleprompter, live inputs or slideshows.
