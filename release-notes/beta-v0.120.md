# Beta V0.120

## Português

**Interface web nova**
- A página do web server foi reescrita e passa a funcionar como a vista de miniaturas da app. Os inputs aparecem como miniaturas, com número, tipo, duração, PiP e cor do output. Um toque seleciona, um duplo toque reproduz, e o botão ⋯ (ou um toque longo) abre o menu do item, igual ao da app.
- A barra de cima mostra os botões da própria app: Importar, Vista, Grupo, Opções de Áudio, Definições de PiP, Automações, Abrir, Guardar, idioma, tema e os restantes. Os menus abrem no browser, com os submenus.
- As janelas que se abrem na app (Definições de PiP, Automações, Opções de Áudio, gravação, NDI, LEDWALL, contagem decrescente, slideshow…) aparecem no browser com os mesmos campos, listas, separadores e botões. O que se muda no browser muda na janela da app.
- Cada output tem o seu cartão: imagem em direto, transporte, barra de progresso, volume, VU, Ligar, NDI, Câmara, REC, DMX e PiPs no ar. O botão ⚙ abre todas as definições do output.
- Importação a partir do telemóvel ou de outro PC: o botão 📤 (ou arrastar ficheiros para a página) envia os ficheiros para a pasta «Vídeos\Multi-Monitor Player\Uploads» e importa-os. Quando uma opção do menu Importar abriria uma janela de ficheiros no computador, o browser abre a escolha de ficheiros do próprio dispositivo.
- No telemóvel a página adapta-se: os botões da app ficam no menu ☰ e há separadores Entradas / Saídas.
- Funciona nas duas interfaces (clássica e Qt6). A página antiga continua disponível em /simple.

**Acesso por mmp.local**
- O nome .local passa a apontar primeiro para a placa de rede da ligação principal. Antes, uma placa virtual (VirtualBox, Hyper-V, VPN) listada em primeiro lugar fazia com que mmp.local apontasse para um endereço que os telemóveis não alcançam.
- No Windows, o nome é anunciado em cada placa de rede, cada uma com o seu endereço.
- A regra da firewall passa a incluir o serviço de DNS do Windows, que responde aos pedidos .local (o pedido de administrador volta a aparecer uma vez).
- A janela do web server e a página web mostram um código QR com o endereço IP: aponta a câmara do telemóvel e abre mesmo quando o .local não funciona nesse dispositivo. Alguns Android e algumas redes Wi-Fi (isolamento de clientes, multicast bloqueado) não resolvem nomes .local.

## English

**New web interface**
- The web server page was rewritten and now works like the app's thumbnail view. Inputs show as thumbnails with their number, kind, duration, PiP and output colour. Tap to select, double tap to play, and the ⋯ button (or a long press) opens the item's menu, the same as in the app.
- The top bar shows the app's own buttons: Import, View, Group, Audio Options, PiP Settings, Triggers, Open, Save, language, theme and the rest. Menus open in the browser, submenus included.
- Windows opened in the app (PiP Settings, Triggers, Audio Options, recording, NDI, LEDWALL, countdown, slideshow…) show in the browser with the same fields, lists, tabs and buttons. A change in the browser changes the app's window.
- Each output has its card: live picture, transport, progress bar, volume, VU, On, NDI, Camera, REC, DMX and PiPs on air. The ⚙ button opens all of the output's settings.
- Import from a phone or another PC: the 📤 button (or dragging files onto the page) sends the files to «Videos\Multi-Monitor Player\Uploads» and imports them. Where an Import menu entry would open a file window on the computer, the browser opens the device's own file picker.
- On a phone the page adapts: the app's buttons go into the ☰ menu, with Inputs / Outputs tabs.
- Works in both interfaces (classic and Qt6). The old page is still at /simple.

**Access through mmp.local**
- The .local name now points first to the network card of the main connection. Before, a virtual card (VirtualBox, Hyper-V, VPN) listed first made mmp.local point to an address phones cannot reach.
- On Windows the name is announced on every network card, each with its own address.
- The firewall rule now also covers Windows' DNS service, which answers .local queries (the administrator prompt appears once more).
- The web server window and the web page show a QR code with the IP address: point the phone's camera at it and it opens even where .local does not work on that device. Some Android phones and some Wi-Fi networks (client isolation, blocked multicast) do not resolve .local names.
