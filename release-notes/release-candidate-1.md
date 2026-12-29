# Release Candidate 1

## Português

**Composite input (Importar › Composite input)**
- Um input novo que junta o vídeo de uma fonte com o áudio de outra. Entra logo na lista e abre a sua janela, com os campos **Vídeo** e **Áudio**:
  - **Vídeo:** qualquer input da lista (ficheiros, YouTube, capturas, NDI, contagens…) ou um ficheiro / endereço que não está na lista (escrever o caminho ou o URL, ou usar «Ficheiro…»).
  - **Áudio:** qualquer ficheiro ou endereço, da lista ou não.
- Com Play, o output mostra o vídeo de uma fonte e toca o áudio da outra. Ao mudar uma das fontes com o input no ar, a mudança é imediata e a outra fonte continua sem cortes.
- Fica guardado com o espetáculo. Botão direito no item › «Definições do Composite input…».
- As opções do menu do item «Reproduzir só o áudio / só o vídeo» continuam como estavam.

**Menu de contexto das janelas de output**
- Botão direito na janela de output (no ecrã) ou no monitor de saída: **«Voltar ao áudio original»** (o som volta a ser o do vídeo no ar) e **«Voltar ao vídeo original»** (volta a imagem do som que se está a ouvir, no ponto em que ele está).

**Triggers**
- Ações novas: Reproduzir só o áudio do item, Reproduzir só o vídeo do item, Output: voltar ao áudio original, Output: voltar ao vídeo original, Composite input: mudar o vídeo, Composite input: mudar o áudio (valor: nº do item, caminho ou URL).

**Interface web**
- Uma janela aberta na app já não aparece na interface web, e uma janela aberta na web já não aparece no computador: fica só no browser e não bloqueia o rato nem o teclado de quem está no PC. Uma janela já aberta no PC que a web peça aparece nos dois.
- Composite input no menu Importar e na sua janela. Botão ⧉ (ou botão direito no monitor) em cada output, com «Voltar ao áudio / vídeo original».

**PiP**
- Fade in dos PiPs: começa na primeira imagem desenhada. Antes começava quando o mpv tinha posição, até 0,8 s antes da imagem, e o PiP entrava quase sem fade, sobretudo com ficheiros pesados ou descodificação por hardware. Testado nos PiPs 1 a 4, em Fullscreen e em Manual.
- Um fade out já não volta a subir para 100 % quando uma recuperação automática do PiP tinha sido agendada pouco antes do Stop.
- Depois de «só o áudio / só o vídeo», o deck seguinte do output volta a ter som.

## English

**Composite input (Import › Composite input)**
- A new input that joins the video of one source with the audio of another. It goes into the list at once and opens its window, with the **Video** and **Audio** fields:
  - **Video:** any input of the list (files, YouTube, captures, NDI, countdowns…) or a file / address that is not in the list (type the path or the URL, or use «File…»).
  - **Audio:** any file or address, in the list or not.
- With Play, the output shows the video of one source and plays the audio of the other. Changing one of the sources while the input is on air takes effect at once, and the other source goes on without a cut.
- It is saved with the show. Right click on the item › «Composite input settings…».
- The item menu's «Play audio only / video only» options stay as they were.

**Output windows' context menu**
- Right click on the output window (on the screen) or on the output monitor: **«Return to original audio»** (the sound is the on-air video's own again) and **«Return to original video»** (the picture of the sound being heard comes back, at the point where that sound is).

**Triggers**
- New actions: Play the item's audio only, Play the item's video only, Output: return to original audio, Output: return to original video, Composite input: change the video, Composite input: change the audio (value: item no., path or URL).

**Web interface**
- A window opened in the app no longer shows in the web interface, and a window opened in the web no longer shows on the computer: it stays in the browser only and does not lock the mouse or keyboard of whoever is at the PC. A window already open on the PC that the web asks for shows in both.
- Composite input in the Import menu and in its window. A ⧉ button (or right click on the monitor) on each output, with «Return to original audio / video».

**PiP**
- PiP fade in: it starts with the first picture drawn. It used to start when mpv had a position, up to 0.8 s before the picture, so the PiP came in almost without a fade, mostly with heavy files or hardware decoding. Tested on PiPs 1 to 4, in Fullscreen and in Manual.
- A fade out no longer goes back up to 100 % when an automatic PiP recovery had been scheduled shortly before Stop.
- After «audio only / video only», the output's next deck has sound again.
