# Release Candidate 9

## Português

**Interface web (Basic Settings)**
- O nome do ficheiro em reprodução aparece por baixo dos botões de controlo e acima da waveform.
- A waveform passa a ser a mesma que a app já calculou: aparece de imediato e deixa de ser calculada em duplicado.
- O cursor de tempo só se move arrastando o próprio cursor. Tocar noutro sítio da waveform já não salta para essa posição, o que evita toques acidentais.

**Countdown**
- A janela tem um ecrã simulado maior à direita, sempre visível. Os minutos, segundos, controlos, tema e resolução ficam por baixo dele.
- Nova opção «Multitextura» por baixo do tema: dá materiais realistas aos temas animados (relevo, reflexos e desgaste).
  - Vem desligada e pode ser ligada com o countdown no ar.
  - Funciona a partir de OpenGL 3.2 (GLSL 1.50).

**Interfaces clássica e Qt6**
- A caixa «Black Screen» passa a ser um botão «Blackout», que pisca a vermelho enquanto está ativo.
- Shuffle por grupo: no menu de contexto de um grupo, «Shuffle deste grupo» tem três opções.
  - Seguir o Shuffle do output.
  - Aleatório: os itens do grupo tocam em ordem aleatória, cada um uma vez, e depois a reprodução continua para lá do grupo.
  - Por ordem: o grupo toca sempre por ordem, mesmo com o Shuffle ligado.
  - A escolha aparece no nome do grupo e fica guardada na playlist.

## English

**Web interface (Basic Settings)**
- The name of the playing file is shown under the control buttons and above the waveform.
- The waveform is now the same one the app has already computed: it shows at once and is no longer computed twice.
- The time cursor only moves by dragging the cursor itself. Tapping elsewhere on the waveform no longer jumps there, which prevents accidental touches.

**Countdown**
- The window has a larger simulated screen on the right, always visible. The minutes, seconds, controls, theme and resolution sit under it.
- New «Multitexture» option under the theme: it gives the animated themes realistic materials (relief, reflections and wear).
  - It is off by default and can be turned on with the countdown on air.
  - It works from OpenGL 3.2 (GLSL 1.50).

**Classic and Qt6 interfaces**
- The «Black Screen» checkbox is now a «Blackout» button that flashes red while it is on.
- Shuffle per group: in a group's context menu, «Shuffle of this group» has three options.
  - Follow the output's Shuffle.
  - Random: the group's items play in random order, each once, and then playback goes on past the group.
  - In order: the group always plays in order, even with Shuffle on.
  - The choice shows next to the group's name and is saved in the playlist.
