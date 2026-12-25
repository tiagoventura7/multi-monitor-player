# Beta V0.99

## Português

**Engasgos da interface: memória que crescia sem parar**
- O leitor de áudio do analisador de espectro (RTA) lançava um ffmpeg que descodificava o som do ficheiro o mais depressa possível. Esse som ficava todo guardado em memória. O mesmo leitor serve o microfone virtual, o som das transmissões e o som do output na videochamada.
- Com um vídeo longo, a memória da app subia vários GB em minutos (no teste: de 1,2 GB para 8,6 GB em 20 minutos). O Windows passava memória para o disco e a interface parava durante vários segundos.
- Agora o leitor guarda no máximo 3 segundos de som à frente, e o ffmpeg espera enquanto o buffer está cheio. A memória fica estável. Vale para as duas interfaces.

**Triggers**
- Um countdown com o «Qual» vazio, nas condições ou nas ações, conta agora como «Todos os countdowns», e a lista mostra-o assim. Antes, um trigger sem countdown escolhido nunca disparava.
- Ao mudar o «Quando» ou a ação, o «Qual» e o «Alvo» passam a ter logo a primeira opção escolhida, também nas linhas extra (E/OU). Deixam de ficar vazios sem se notar.

## English

**Interface stutters: memory that kept growing**
- The audio reader behind the spectrum analyser (RTA) started an ffmpeg that decoded the file's sound as fast as it could. All of that sound was kept in memory. The same reader feeds the virtual microphone, the sound of live streams and the output's sound in the video call.
- With a long video, the app's memory grew by several GB in minutes (in the test: from 1.2 GB to 8.6 GB in 20 minutes). Windows paged memory to disk and the interface stopped for several seconds.
- Now the reader keeps at most 3 seconds of sound ahead, and ffmpeg waits while the buffer is full. Memory stays steady. This applies to both interfaces.

**Triggers**
- A countdown with an empty «Which», in conditions or actions, now counts as «All countdowns», and the list shows it that way. Before, a trigger with no countdown chosen never fired.
- When «When» or the action changes, «Which» and «Target» now get their first option straight away, in the extra (AND/OR) rows too. They no longer stay empty unnoticed.
