# Beta V0.50 (build v5.38.248)

## Português
**Novidades**
- **Nova interface Qt6 (beta, fase 1)**: uma interface nova, em Qt6, ao lado da atual, sobre o mesmo motor e os mesmos ficheiros de show (.mmp). No Windows abre-se pelo atalho «Multi-Monitor Player (Qt6 beta)» do menu Iniciar; em qualquer sistema, arrancando a app com `--qt`.
  - Cada output tem um único leitor que desenha a imagem **uma só vez** numa textura OpenGL; o monitor dentro da janela, o ecrã em fullscreen e os outputs em split mostram essa mesma textura — sem cópias pelo processador e sem janelas «coladas» à interface.
  - Nesta fase: abrir / guardar / novo show, lista de itens com miniaturas (importar e arrastar ficheiros), output, «Seguinte» (Parar / Seguinte / Primeiro) e Loop por item, outputs com monitor, ecrã, Ligar/Desligar, volume, mudo, posição e transporte (anterior, play/pausa, stop, seguinte), outputs em split, Identificar Ecrãs, PT/EN, tema escuro/claro, CPU e RAM.
  - As restantes funções passam para o Qt nas próximas fases; até lá, a interface atual continua a ser a completa. Os shows guardados no Qt mantêm as opções que ele ainda não trata.

**Alterações**
- **Releases**: o ficheiro `player.py` deixa de ser publicado nas releases, e fica só a release da versão atual.

## English
**New**
- **New Qt6 interface (beta, phase 1)**: a new Qt6 interface beside the current one, on the same engine and the same show files (.mmp). On Windows it opens from the «Multi-Monitor Player (Qt6 beta)» Start menu shortcut; on any system, by starting the app with `--qt`.
  - Each output has a single player that draws the picture **only once** into an OpenGL texture; the monitor inside the window, the full-screen window and split outputs all show that same texture — no copies through the CPU and no windows «glued» into the interface.
  - In this phase: open / save / new show, item list with thumbnails (import and drag & drop), output, «Next» (Stop / Next / First) and Loop per item, outputs with monitor, screen, Turn On/Off, volume, mute, position and transport (previous, play/pause, stop, next), split outputs, Identify Screens, PT/EN, dark/light theme, CPU and RAM.
  - The other functions move to Qt in the next phases; until then the current interface stays the complete one. Shows saved from Qt keep the options it does not handle yet.

**Changes**
- **Releases**: `player.py` is no longer published in the releases, and only the current version's release is kept.
