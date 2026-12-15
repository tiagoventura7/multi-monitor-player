# Beta V0.39 (build v5.38.237)

## Português
**Correções**
- **Next com itens de outro output pelo meio**: quando um item com «Next» acabava e o item seguinte da lista era de outro output, o output parava (se esse item já estava a tocar) ou o item ia tocar no outro output. Next, Previous, First e Last passam a ir para o item seguinte **do mesmo output**, saltando os dos outros outputs, como já faziam os botões ⏮ / ⏭ do output. Se o output não tiver mais nenhum item, o Next termina, em vez de repetir o mesmo item.
- **Rede e Disco sempre a 0 %**: no Windows, o disco passa a ser medido pelo contador do sistema (tempo ativo de cada disco físico). A rede mostra a percentagem com uma casa decimal e a velocidade real (por exemplo «Rede 0.4% · 3.1 Mb/s»): 3 Mbit/s numa placa de 1 Gbit/s são 0,3 %, que arredondado dava sempre 0.

**Novidades**
- **Barra de recursos** (CPU · GPU · RAM · Rede · Disco) passa para entre os botões («Adicionar Output» … «2 decks») e os outputs.
- **Aviso de OpenGL ao arrancar**: a app verifica o OpenGL logo ao arrancar. Se a placa ou o driver não suportarem o motor de 2 decks (OpenGL abaixo de 2.0, ou o OpenGL por software do Windows), aparece logo no primeiro arranque, depois da janela de boas-vindas, um aviso com a placa, a versão de OpenGL e a lista do que não funciona (e as contagens animadas, se faltar OpenGL 3.3). Antes só aparecia depois de um output ter falhado, no arranque seguinte. «Não mostrar outra vez» vale para essa placa / driver.
- **Servidor web**:
  - Barra geral: Reproduzir tudo, Parar tudo, GO, ▲ / ▼ selecionar, Ecrã preto e Silenciar tudo.
  - Por output: ▶ e ⏸ separados, 🔁 Loop, Câmara virtual, imagem do output ao vivo (👁), barra de tempo clicável (seek), VU e os PiPs no ar (clique para parar). Cada cartão tem a cor do output.
  - Na lista: botão ▶ em cada item e, nas contagens, ⏯ e ⟲.
  - Quando um comando falha, a página mostra o motivo.
- **Módulo do Companion 2.0.0** (código na pasta `companion-module` do repositório; para gerar o `.tgz`: `npm install` e `npm run package` nessa pasta):
  - Ações novas: Play, Play all, Stop all, Seek (tempo / ± segundos / %), Loop, Contagem (iniciar, pausar, repor, reiniciar, definir, somar tempo, para cima / para baixo) e Câmara virtual.
  - Feedbacks novos: Loop, câmara, cor do output, contagem a correr / chegou a zero.
  - Variáveis novas: `outN_loop`, `outN_vcam`, `outN_ndi`, `outN_pct`, `outN_kind`, `countdown`, `countdown_state`, `itemK_cd` e `release`.
  - Botões prontos novos, e o motivo dos comandos que falham fica no log.
  - Todas as ações da 1.x mantêm o nome, por isso os botões que já existem continuam a funcionar.
  - Para atualizar: Companion › Settings › Modules › Import module package › `multimonitor-player-2.0.0.tgz`.
- A API passa a dizer também a cor de cada output (`color`).

## English
**Fixes**
- **Next with items of another output in between**: when an item with «Next» ended and the list's next item belonged to another output, the output stopped (if that item was already playing) or the item went to play on the other output. Next, Previous, First and Last now go to the next item **of the same output**, skipping the other outputs' items, as the output's ⏮ / ⏭ buttons already did. If the output has no other item, Next ends instead of repeating the same item.
- **Network and Disk always at 0 %**: on Windows the disk is now measured with the system's counter (active time of each physical disk). Network shows the percentage with one decimal and the real rate (e.g. «Network 0.4% · 3.1 Mb/s»): 3 Mbit/s on a 1 Gbit/s card is 0.3 %, which always rounded to 0.

**New**
- **Resource bar** (CPU · GPU · RAM · Network · Disk) moves between the buttons («Add Output» … «2 decks») and the outputs.
- **OpenGL notice at start**: the app checks OpenGL right at start. If the card or its driver cannot run the 2-deck engine (OpenGL below 2.0, or Windows' software OpenGL), a notice shows at the very first start, after the welcome window, with the card, the OpenGL version and the list of what does not work (plus animated countdowns when OpenGL 3.3 is missing). Before, it only showed after an output had failed, at the next start. «Don't show again» applies to that card / driver.
- **Web server**:
  - General bar: Play all, Stop all, GO, ▲ / ▼ select, Black screen and Mute all.
  - Per output: separate ▶ and ⏸, 🔁 Loop, virtual camera, live picture of the output (👁), clickable time bar (seek), VU and the PiPs on air (click to stop). Each card has the output's colour.
  - In the list: a ▶ button on each item and, on countdowns, ⏯ and ⟲.
  - When a command fails, the page shows why.
- **Companion module 2.0.0** (code in the repository's `companion-module` folder; to build the `.tgz`: `npm install` and `npm run package` in that folder):
  - New actions: Play, Play all, Stop all, Seek (time / ± seconds / %), Loop, Countdown (start, pause, reset, restart, set, add time, up / down) and virtual camera.
  - New feedbacks: Loop, camera, output colour, countdown running / reached zero.
  - New variables: `outN_loop`, `outN_vcam`, `outN_ndi`, `outN_pct`, `outN_kind`, `countdown`, `countdown_state`, `itemK_cd` and `release`.
  - New preset buttons, and commands that fail log why.
  - Every 1.x action keeps its name, so existing buttons keep working.
  - To update: Companion › Settings › Modules › Import module package › `multimonitor-player-2.0.0.tgz`.
- The API now also gives each output's colour (`color`).
