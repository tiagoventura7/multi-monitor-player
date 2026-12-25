# Beta V0.97

## Português

**Itens ativos / desativados (Tk e Qt6)**
- Cada item da lista tem agora uma caixa ☑ antes do número. Um clique na caixa ativa ou desativa o item.
- Um item desativado fica a cinza e não é reproduzido nos outputs. Isto vale para reproduzir, PiP, Camadas, Presets, triggers, horários e a API web.
- O «Seguinte», o «Anterior» e o aleatório saltam os itens desativados. Um cabeçalho de grupo reproduz o primeiro item ativo do grupo.
- No menu de contexto há a opção «Ativar / Desativar» em todas as vistas (Detalhes, Miniaturas, Ícones, Pré-visualização/Programa, Presets e Camadas). Num cabeçalho de grupo, a opção vale para todos os itens do grupo.
- O estado fica guardado no show.

**Triggers: countdown completo e numeração (Tk e Qt6)**
- Os triggers aparecem numerados (coluna «Nº»). O número também aparece nas referências a outros triggers e na mensagem quando um trigger dispara.
- Novos estados do countdown:
  - entra no aviso (últimos segundos);
  - passa do zero (tempo extra);
  - é reposto;
  - chega a metade do tempo;
  - chega a uma percentagem do tempo.
- Novas ações do countdown:
  - iniciar / pausa;
  - contar para baixo / para cima;
  - permitir ou não o negativo;
  - mostrar ou esconder o nome, a hora, a data, o dia da semana e o anel;
  - ligar ou desligar a Tension e o vermelho no zero;
  - começar ou não ao reproduzir;
  - barra de progresso;
  - cores do fundo, do contador, do texto e do anel;
  - opacidade do fundo;
  - tamanho e posição;
  - segundos do aviso e da Tension.
- Novo alvo «Todos os countdowns», tanto para os estados como para as ações.
- As alterações feitas por um trigger não param a contagem.

**Sala de espera da videochamada**
- Quando a câmara do operador é o feed de um output e o compositor desse output não dá imagem, a imagem passa a ser tirada diretamente do leitor do output (cerca de 12 imagens/s). Os participantes deixam de ver preto.
- O registo (player.log) indica de onde vem a imagem e qualquer erro.
- Corrigida a captura de imagem do mpv em versões do libmpv que não aceitam o formato como argumento.

**Funcionamento 24/7 e fecho da aplicação**
- No Windows, as ferramentas auxiliares (ffmpeg, cloudflared, yt-dlp…) ficam num Job Object do sistema. São terminadas sempre que a app termina, mesmo que rebente ou seja fechada pelo Gestor de Tarefas.
- No macOS e no Linux, essas ferramentas também são terminadas ao fechar.
- A interface Qt6 escreve, a cada 5 minutos, uma linha de estado no registo (memória, handles, threads, ferramentas ativas, o que cada output reproduz), como a interface clássica. As duas indicam agora quantas ferramentas auxiliares estão a correr.
- A lista interna de processos lançados deixa de crescer sem limite.

**Outros**
- O texto «Listen» do output aparece como «Ouvir» em português.
- A coluna «Próximo» e os menus de contexto mostram a numeração dos itens com os grupos (ex.: 2.1).

## English

**Enabled / disabled items (Tk and Qt6)**
- Each list item now has a ☑ box in front of its number. A click on the box turns the item on or off.
- A disabled item is greyed out and is not played on the outputs. This applies to play, PiP, Layers, Presets, triggers, schedules and the web API.
- «Next», «Previous» and shuffle skip disabled items. A group header plays the group's first enabled item.
- The context menu has «Enable / Disable» in every view (Details, Thumbnails, Icons, Preview/Program, Presets and Layers). On a group header, it applies to every item of the group.
- The state is saved in the show.

**Triggers: full countdown support and numbering (Tk and Qt6)**
- Triggers are numbered (column «No.»). The number also shows in references to other triggers and in the message when a trigger fires.
- New countdown states:
  - enters the warning (last seconds);
  - goes past zero (overtime);
  - is reset;
  - reaches half the time;
  - reaches a percentage of the time.
- New countdown actions:
  - start / pause;
  - count down / up;
  - allow negative or not;
  - show or hide the name, time of day, date, day of week and ring;
  - Tension and red at zero on or off;
  - start on play or not;
  - progress bar;
  - background, counter, text and ring colours;
  - background opacity;
  - size and position;
  - warning and Tension seconds.
- New target «All countdowns», for both states and actions.
- Changes made by a trigger do not stop the count.

**Video-call waiting room**
- When the operator's camera is an output's feed and that output's compositor gives no picture, the picture is now taken directly from the output's player (about 12 pictures/s). Participants no longer see black.
- The log (player.log) says where the picture comes from and reports any error.
- Fixed mpv picture capture on libmpv versions that do not take the format as an argument.

**24/7 operation and closing the app**
- On Windows, the helper tools (ffmpeg, cloudflared, yt-dlp…) are placed in a system Job Object. They are ended whenever the app ends, even if it crashes or is closed from the Task Manager.
- On macOS and Linux, those tools are also ended on close.
- The Qt6 interface writes a status line to the log every 5 minutes (memory, handles, threads, running tools, what each output plays), as the classic interface does. Both now show how many helper tools are running.
- The internal list of started processes no longer grows without limit.

**Other**
- The output's «Listen» text shows as «Ouvir» in Portuguese.
- The «Next» column and the context menus show item numbers with groups (e.g. 2.1).
