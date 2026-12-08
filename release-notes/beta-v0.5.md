## Novidades da Beta V0.5

- **Imagem mais fluida no motor de 2 decks**: o output deixou de esperar pelo mpv dentro de cada ciclo, o monitor e a pré-visualização são lidos da placa gráfica sem a fazer esperar, e o contador de **stutters** das Statistics passou a medir de forma correta (antes podia subir sempre).
- **«Janela maior»**: segue a taxa de frames do próprio vídeo (25, 30, 50, 60…), em vez de 25 fixos, e tem a opção **Sempre visível**.
- **Output Transform** com a imagem do output ao lado dos controlos: cada alteração vê-se logo.
- **Sliders com caixa de valor**: DMX (master e moving heads), equalizador e ganhos de áudio, microfone virtual, test pattern e countdown — escreve o valor e carrega Enter.
- **Lista**: quando um item mais abaixo começa a tocar, a lista desloca-se para o mostrar, com a sua waveform.
- **Coluna Loop**: Sem loop / Infinito / 2, 3, 4, 5, 10 vezes / outro número.
- **Marcadores**: arrastam-se na waveform do item para os mudar de sítio.
- **Cartão do output**: título centrado (seta, cor, nome, ecrãs, Ligar); Output Transform, DMX e Test pattern numa linha por baixo; slider de volume mais curto.
- **Texto do Windows a 125 % / 150 %**: lista, outputs e janela de verificação do hardware ajustam-se (os botões «Não mostrar ao abrir» e «Fechar» ficam sempre visíveis).
- **Statistics** desenhadas pelo próprio output, com a duração do último stutter e as etapas que mais demoraram.
- **Correções**: output a preto no primeiro play; processos que ficavam a correr no Windows depois de fechar a app; correções de segurança (CodeQL) e remoção de uma chave de API do Google do código.

## What's new in Beta V0.5

- **Smoother picture with the 2-deck engine**: the output no longer waits for mpv inside each loop, the monitor and preview are read from the graphics card without stalling it, and the **stutters** counter in Statistics now measures correctly (it could keep rising before).
- **«Bigger window»**: follows the video's own frame rate (25, 30, 50, 60…) instead of a fixed 25, and has an **Always on top** option.
- **Output Transform** shows the output's picture next to the controls: every change is seen at once.
- **Sliders with a value box**: DMX (master and moving heads), equaliser and audio gains, virtual microphone, test pattern and countdown — type the value and press Enter.
- **List**: when an item further down starts playing, the list scrolls to show it with its waveform.
- **Loop column**: No loop / Infinite / 2, 3, 4, 5, 10 times / another number.
- **Markers**: drag them on the item's waveform to move them.
- **Output card**: centred title (arrow, colour, name, screens, Turn on); Output Transform, DMX and Test pattern on a row below; shorter volume slider.
- **Windows text size 125 % / 150 %**: the list, the outputs and the hardware-check window adapt (the «Do not show at start» and «Close» buttons always stay visible).
- **Statistics** drawn by the output itself, with the length of the last stutter and the stages that took longest.
- **Fixes**: black output on the first play; processes left running on Windows after closing the app; security fixes (CodeQL) and a Google API key removed from the code.
