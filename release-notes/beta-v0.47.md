# Beta V0.47 (build v5.38.245)

## Português
**MMP - Virtual Camera / Virtual Audio**
- **A causa**: depois de «Atualizar app», a app era reaberta pelo script de atualização, que corre como administrador, e ficava também em modo administrador. O Windows ignora, nesses programas, as câmaras e os microfones registados por utilizador (como os da app). A câmara aparecia na lista mas não abria («Unable to BindToObject») e o microfone nem aparecia. A app passa a ser reaberta como utilizador normal (pelo Explorador do Windows). O instalador também a abre como utilizador normal no fim da instalação. O log indica, em cada arranque, se a app está a correr como administrador.
- **Microfones MMP na lista de dispositivos de áudio**: tal como as câmaras, só existem no Windows enquanto estão ligados. A janela «Dispositivo de áudio» passa a mostrá-los sempre, e escolher um desligado liga-o.

**Interface mais rápida** (medido com o medidor de lentidão no teu PC)
- **Monitores dentro da app**: no Windows, o driver recusava criar a janela OpenGL de cada monitor, porque ela partilhava texturas com a janela do motor, que está sempre a desenhar noutro processo. Todos os monitores (e o split) passavam a imagens copiadas e redesenhadas pelo Tk na interface, dezenas de vezes por segundo, e por isso contrair/expandir outputs e trocar de vista ficavam lentos com recursos livres. Todas as janelas OpenGL passam a partilhar através de uma janela escondida que nunca desenha.
- **Contrair / expandir outputs**: deixa de forçar o cálculo da geometria de toda a janela (até 1 s por clique).
- **Trocar para a vista Presets**: os ecrãs dos presets são desenhados depois de o Tk arrumar a vista, sem forçar o cálculo (pausas de 2 a 3,7 s).
- **Miniaturas do countdown e do ISF**: a fonte de letra era procurada percorrendo toda a pasta de fontes do Windows em cada miniatura. Passa a ser carregada uma vez.
- **Saída NDI ligada**: cada alteração a um player esperava até 0,3 s pelas capturas de imagem da saída NDI (70–150 ms cada). Deixa de esperar.

## English
**MMP - Virtual Camera / Virtual Audio**
- **The cause**: after «Update app» the app was reopened by the update script, which runs as administrator, so it ran as administrator too. Windows ignores per-user registered cameras and microphones (the app's own) in such programs. The camera was listed but did not open («Unable to BindToObject») and the microphone was not even listed. The app is now reopened as the normal user (through Windows Explorer). The installer also starts it as the normal user at the end. The log says, at each start, if the app runs as administrator.
- **MMP microphones in the audio device list**: like the cameras, they only exist in Windows while they are on. The «Audio device» window now always lists them, and picking one that is off turns it on.

**Faster interface** (measured with the slowness meter on your PC)
- **Monitors inside the app**: on Windows the driver refused to create each monitor's OpenGL window, because it shared textures with the engine's window, which is always drawing on another thread. Every monitor (and the split) fell back to pictures copied and redrawn by Tk on the interface, dozens of times a second, so collapsing/expanding outputs and switching views were slow with resources to spare. All OpenGL windows now share through a hidden window that never draws.
- **Collapsing / expanding outputs**: no longer forces the whole window's layout (up to 1 s per click).
- **Switching to the Presets view**: the preset screens are drawn after Tk lays the view out, without forcing it (2–3.7 s pauses).
- **Countdown and ISF thumbnails**: the font was looked for by walking the whole Windows fonts folder for every thumbnail. It is now loaded once.
- **NDI output on**: every change to a player waited up to 0.3 s for the NDI output's screenshots (70–150 ms each). Not any more.
