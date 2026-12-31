# Release Candidate 4

## Português

**Lista de itens mais leve a fazer scroll**
- As caixas de Fade e os botões dos PiPs desenhados sobre a lista saem da frente enquanto a lista se move e voltam quando ela para. Antes, a cada passo da roda do rato, a lista tinha de mover dezenas de pequenas janelas. Durante o scroll as células mostram os mesmos valores em texto.
- Na interface Qt 6, as colunas Fade in / Fade out passam a ser células de texto: um clique no ☑ liga ou desliga, um clique nos segundos edita-os ali mesmo.
- A numeração dos itens, que a interface web e o Companion pedem para cada item, deixou de percorrer a lista inteira a cada pedido. Em listas longas isso fazia a interface prender.
- A verificação do Anular / Refazer adapta-se ao tamanho da lista e não corre enquanto a lista está a fazer scroll.

**Velocity (menu de contexto dos itens de vídeo e áudio)**
- Abre uma janela com a duração original do vídeo, um slider de velocidade em percentagem (100 % = normal, mais = mais rápido, menos = mais lento, de 25 % a 400 %) e a duração a essa velocidade, atualizada enquanto se move o slider.
- Tem botões rápidos (50, 75, 90, 100, 110, 125, 150, 200 %).
- Funciona com vários itens selecionados.
- A velocidade fica guardada no item (e no show) e aplica-se nos outputs, nos PiPs e nos monitores. O som mantém o tom.
- O tempo restante e os fades acompanham a velocidade. A coluna Duração mostra a velocidade (ex.: «0:00:16 · 150%»).
- Novo trigger «Velocity: velocidade do item (%)», que também se pode usar pelo Companion (/api/trigger).

**Abrir a pasta**
- Nova opção no menu de contexto dos itens importados do PC. Abre a pasta do ficheiro com o ficheiro selecionado (Explorador do Windows, Finder, gestor de ficheiros no Linux).

**LEDWALL: mais funções do NovaLCT**
- A janela tem agora três separadores: Processador, Screen Configuration e Avançado.
- Screen Configuration (como no NovaLCT), com tudo guardado no show:
  - tamanho do módulo (cabinet) em píxeis, colunas e linhas, início X / Y;
  - ligação dos dados (primeiro módulo, por linhas ou colunas, serpentina);
  - portas Ethernet da placa de envio, frequência e profundidade de cor.
- Mostra o mapa do ecrã com cada módulo numerado «porta-ordem» e o cabo de cada porta. Indica a resolução total, quantos módulos leva cada porta e a carga de cada uma, e avisa quando faltam portas.
- «Mostrar mapa no output» desenha esse mapa no ecrã do output, na posição certa, para confirmar a ligação no próprio LED. «Copiar resumo» copia a cablagem em texto.
- O mapeamento das placas recetoras não é enviado para o processador: esse passo continua a fazer-se no NovaLCT, para não arriscar apagar o ecrã.
- Separador Avançado (com os mesmos comandos que o módulo NovaStar do Companion envia):
  - escala da entrada, para VX4S e NovaPro HD;
  - modo de trabalho direto / switcher e Take (preview → program), para VX6s e J6.
- Presets do processador até 32 (o VX4S usa o seu próprio registo).
- Novos triggers: escala, modo de trabalho, Take, mostrar / esconder o mapa dos módulos.

## English

**Smoother scrolling in the item list**
- The Fade boxes and PiP buttons drawn over the list step aside while the list moves, and come back when it stops. Before, the list had to move dozens of small windows on every step of the mouse wheel. While scrolling, the cells show the same values as text.
- In the Qt 6 interface, the Fade in / Fade out columns are now text cells: a click on the ☑ turns the fade on or off, and a click on the seconds edits them in place.
- Item numbering, which the web interface and Companion ask for on every item, no longer goes through the whole list on each request. On long lists this made the interface stall.
- The Undo / Redo check adapts to the size of the list and does not run while the list is scrolling.

**Velocity (context menu of video and audio items)**
- Opens a window with the video's original duration, a speed slider in percent (100 % = normal; higher is faster, lower is slower; from 25 % to 400 %) and the duration at that speed, updated as the slider moves.
- Has quick buttons (50, 75, 90, 100, 110, 125, 150, 200 %).
- Works with several selected items.
- The speed is kept in the item (and the show) and applies on outputs, PiPs and monitors. The sound keeps its pitch.
- The remaining time and the fades follow the speed. The Duration column shows the speed (e.g. «0:00:16 · 150%»).
- New trigger «Velocity: the item's speed (%)», also usable from Companion (/api/trigger).

**Open the folder**
- New option in the context menu of items imported from the PC. It opens the file's folder with the file selected (Windows Explorer, Finder, the file manager on Linux).

**LEDWALL: more NovaLCT functions**
- The window now has three tabs: Processor, Screen Configuration and Advanced.
- Screen Configuration (as in NovaLCT), all kept in the show:
  - cabinet size in pixels, columns and rows, start X / Y;
  - data flow (first cabinet, by rows or columns, snake);
  - the sending card's Ethernet ports, frame rate and bit depth.
- Shows the screen map with every cabinet numbered «port-order» and each port's cable. It gives the total resolution, how many cabinets each port carries and each port's load, and warns when ports are short.
- «Show map on the output» draws the map on the output's screen, in place, to check the cabling on the LED itself. «Copy summary» copies the cabling as text.
- The receiving cards' mapping is not sent to the processor: that step is still done in NovaLCT, so the screen is never put at risk.
- Advanced tab (with the same commands Companion's NovaStar module sends):
  - input scaling, for VX4S and NovaPro HD;
  - direct / switcher working mode and Take (preview → program), for VX6s and J6.
- Processor presets up to 32 (the VX4S uses its own register).
- New triggers: scaling, working mode, Take, show / hide the cabinet map.
