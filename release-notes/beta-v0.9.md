## Novidades da Beta V0.9

**Vista de Presets (nova)** — inspirada na área «Programming» do Barco Event Master:
- À esquerda os **inputs** (miniaturas): arrastam-se para os ecrãs simulados de cada output.
- **PROGRAM** (em cima): o que se mexe aqui muda os outputs **em tempo real**. **PREVIEW** (em baixo): prepara-se sem tocar no ar; **TAKE** põe o Preview no Program.
- Num ecrã vazio o input fica como imagem principal (ecrã inteiro); por cima entram até **4 camadas**, que se movem e redimensionam (canto; Shift mantém a forma). Botão direito: ecrã inteiro, metades, quartos, passar a fundo, remover.
- A barra de cima tem os mesmos botões das outras vistas (Opções de Áudio, PiP Settings, Triggers, VideoCall Options, Sobre, ▲▼, Adicionar Output, Identificar Ecrãs, Multiview, Output Composto, 2 decks).
- À esquerda, separadores **Inputs** e **Outputs** (área redimensionável): arrastar com o **botão esquerdo substitui** o conteúdo (numa camada mantém a posição e o tamanho; um output copia o ecrã inteiro de outro), com o **botão direito entra como PiP**. Um output não pode ir para dentro de si próprio.
- Botões **View All / Output 1 / Output 2…** por cima do Program: todos os ecrãs lado a lado ou só um.
- Clicar no nome por cima de um ecrã muda o nome do output; a caixa ✓ escolhe que outputs ficam guardados nas presets.
- À direita, os botões dos outputs (Adicionar Output, Identificar Ecrãs, Multiview, Output Composto, 2 decks) e, por baixo, os separadores **Presets** e **Outputs** (os painéis dos outputs, como nas outras vistas); área redimensionável.
- **Program** e **Preview** redimensionáveis pela linha entre eles.
- **Guardar / importar lista** de presets (ficheiro .mmppresets; os itens são procurados pelo caminho, pelo nome ou pela posição).
- À direita a **lista de presets**: *Create New Preset From Program / Preview*, *Overwrite Preset From Program / Preview*, enviar para o Preview ou para o Program, mudar o nome e apagar. Os presets ficam guardados no show.

**Outputs**
- Um item removido da lista pára em todos os sítios onde está a tocar (outputs, PiPs, presets).
- **Legendas do YouTube** passam a ser obtidas pelo yt-dlp para um ficheiro local (os endereços diretos do YouTube chegavam vazios e nada aparecia no output).

**YouTube**
- **Mudança de qualidade sem pausa** (motor de 2 decks): a nova qualidade prepara-se no outro deck, parada uns segundos à frente, e o output corta exatamente no mesmo instante — sem salto, sem pausa e sem falha de som.
- **Qualidade Automática**: começa em 1080p (ou no que a ligação aguentou da última vez) em vez de uma qualidade baixíssima, mede a velocidade real da ligação e sobe quando o buffer se mantém cheio.

## What's new in Beta V0.9

**Presets view (new)** — inspired by Barco Event Master's «Programming» area:
- On the left the **inputs** (thumbnails): drag them onto each output's simulated screens.
- **PROGRAM** (top): what is changed here changes the outputs **live**. **PREVIEW** (bottom): prepared without touching the air; **TAKE** puts Preview on Program.
- On an empty screen the input becomes the main picture (full screen); up to **4 layers** go on top, moved and resized (corner; Shift keeps the shape). Right click: full screen, halves, quarters, make it the background, remove.
- The top bar has the same buttons as the other views (Audio Options, PiP Settings, Triggers, VideoCall Options, About, ▲▼, Add Output, Identify Screens, Multiview, Composite Output, 2 decks).
- On the left, **Inputs** and **Outputs** tabs (resizable area): dragging with the **left button replaces** the content (on a layer it keeps its place and size; an output copies another's whole screen), with the **right button it goes in as a PiP**. An output cannot go into itself.
- **View All / Output 1 / Output 2…** buttons above Program: every screen side by side or just one.
- Clicking the name above a screen renames the output; the ✓ box chooses which outputs are saved in the presets.
- On the right, the outputs' buttons (Add Output, Identify Screens, Multiview, Composite Output, 2 decks) and, below them, the **Presets** and **Outputs** tabs (the outputs' panels, as in the other views); resizable area.
- **Program** and **Preview** resizable by the line between them.
- **Save / import** the presets list (.mmppresets file; items are found by path, name or position).
- On the right the **presets list**: *Create New Preset From Program / Preview*, *Overwrite Preset From Program / Preview*, send to Preview or to Program, rename and delete. Presets are saved in the show.

**Outputs**
- An item removed from the list stops everywhere it plays (outputs, PiPs, presets).
- **YouTube subtitles** are now fetched by yt-dlp into a local file (YouTube's direct addresses came back empty and nothing showed on the output).

**YouTube**
- **Quality change without a pause** (2-deck engine): the new quality is prepared on the other deck, paused a few seconds ahead, and the output cuts at exactly the same instant — no jump, no pause, no sound gap.
- **Automatic quality**: starts at 1080p (or what the connection carried last time) instead of a very low quality, measures the line's real speed and goes up while the buffer stays full.
