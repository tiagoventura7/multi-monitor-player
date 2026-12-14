# Beta V0.31 (build v5.38.229)

## Português
Testado com uma instalação nova (primeiro arranque) no Windows com GTX 1060.

**Primeiro arranque**
- Um só pedido de administrador do Windows: a câmara virtual e a regra da firewall para a videochamada passaram para o mesmo script. Antes eram dois pedidos seguidos, com 5 s de intervalo.
- A janela principal abre maximizada (no macOS, a 90 % do ecrã) e passa a lembrar o tamanho, a posição e se estava maximizada. Antes abria sempre pequena, com botões da área da esquerda cortados.

**Tradução**
- Mais ~70 textos passaram para português: Atalhos, Automações (Triggers), Definições de PiP, Transformação da saída, Predefinições (vista de Presets), Navegador, Ecrã inteiro / Em janela…
- O ficheiro do espetáculo deixa de se chamar «playlist» / «preset» nas mensagens: «Guardar espetáculo», «O espetáculo … foi guardado com sucesso», «Exportar espetáculo e média».
- Os outputs novos recebem o nome no idioma da app («Saída 2»).
- Botão «Transmitir» (antes «Transmissão em direto», que ficava cortado).
- A mensagem «Guardar» já não mostra o ícone do botão no título («1 Guardar»).

**Desempenho**
- Um output parado com NDI ligada consultava o mpv ~50 vezes por segundo só para enviar preto. Agora consulta 10 vezes por segundo.

Confirmado nesta ronda (V0.30): a barra de recursos funciona, incluindo a GPU da NVIDIA; a captura de ecrã funciona; guardar e reabrir um espetáculo com 3 tipos de conteúdo funciona; com 4 outputs e NDI, a memória baixou de 3,4 GB para 2,9 GB e as threads de 367 para 334.

## English
Tested with a fresh installation (first start) on Windows with a GTX 1060.

**First start**
- One Windows administrator prompt only: the virtual camera and the firewall rule for the video-call now go in the same script. Before, there were two prompts in a row, 5 s apart.
- The main window opens maximised (on macOS, at 90 % of the screen) and now remembers its size, place and whether it was maximised. Before, it always opened small, with buttons of the left area cut off.

**Translation**
- About 70 more texts now in Portuguese.
- New outputs are named in the app's language.
- The «Save» message no longer shows the button's icon in its title.

**Performance**
- A stopped output with NDI on polled mpv ~50 times a second just to send black. Now it polls 10 times a second.

Confirmed in this round (V0.30): the resource bar works, NVIDIA GPU included; screen capture works; saving and reopening a show with 3 kinds of content works; with 4 outputs and NDI, memory went down from 3.4 GB to 2.9 GB and threads from 367 to 334.
